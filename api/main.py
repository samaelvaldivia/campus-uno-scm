import os, sqlite3, json, logging, time
from collections import Counter
from threading import Lock
from contextlib import contextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from campus import evaluar_inscripcion
ROOT=Path(__file__).resolve().parents[1]
VERSION=(ROOT/'VERSION').read_text().strip()
ENV=os.environ.get('APP_ENV','dev')
FLAG=os.environ.get('ENROLLMENT_ENABLED','true')
DB=os.environ.get('DATABASE_URL','sqlite:///runtime/campus.sqlite3')
if ENV in ('stage','prod') and os.environ.get('LOCAL_DEMO')=='1':
    raise RuntimeError('LOCAL_DEMO prohibido en stage/prod; use dev para laboratorio')
if ENV in ('stage','prod') and not os.environ.get('DATABASE_URL'):
    raise RuntimeError('DATABASE_URL requerida')
if ENV in ('stage','prod') and not DB.startswith('postgresql://'):
    raise RuntimeError('PostgreSQL requerido fuera del ensayo')
if ENV not in ('dev','stage','prod') or FLAG not in ('true','false') or not DB.startswith(('sqlite:///','postgresql://')):
    raise RuntimeError('Contrato de configuración inválido')
if ENV=='prod' and DB.startswith('sqlite:///') and os.environ.get('LOCAL_DEMO')!='1':
    raise RuntimeError('Producción requiere PostgreSQL; SQLite solo en ensayo explícito')
logging.basicConfig(level=logging.INFO,format='%(message)s')
log=logging.getLogger('campus')
def _connect():
    if DB.startswith('sqlite:///'):
        p=Path(DB[10:]); p.parent.mkdir(parents=True,exist_ok=True)
        return sqlite3.connect(p)
    import psycopg
    return psycopg.connect(DB)
@contextmanager
def connect():
    c=_connect()
    try:
        with c:
            yield c
    finally:
        c.close()
def sql(query): return query if DB.startswith('sqlite:///') else query.replace('?', '%s')
def migrate():
    with connect() as c:
        if DB.startswith('postgresql://'): c.execute('SELECT pg_advisory_xact_lock(703102)')
        else: c.execute('BEGIN IMMEDIATE')
        c.execute('CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY)')
        for path in sorted((ROOT/'db').glob('*.sql')):
            if c.execute(sql('SELECT version FROM schema_migrations WHERE version=?'),(path.name,)).fetchone(): continue
            for statement in path.read_text().split(';'):
                if statement.strip():c.execute(statement)
            c.execute(sql('INSERT INTO schema_migrations(version) VALUES (?)'),(path.name,))
app=FastAPI(title='Campus UNO',version=VERSION)
counts=Counter(); metrics_lock=Lock()
@app.middleware('http')
async def observe(request, call_next):
    start=time.monotonic(); status=500
    try:
        response=await call_next(request); status=response.status_code; return response
    finally:
        if request.url.path not in ('/health','/metrics'):
            with metrics_lock:
                counts['requests']+=1; counts['errors']+=int(status>=500)
        log.info(json.dumps({'version':VERSION,'env':ENV,'event':'http','method':request.method,'status':status,'duration_ms':round((time.monotonic()-start)*1000,2)}))
@app.get('/metrics')
def metrics():
    with metrics_lock:
        n=counts['requests']; errors=counts['errors']
    return {'version':VERSION,'env':ENV,'requests':n,'errors_5xx':errors,'error_rate':errors/n if n else 0}
class Inscripcion(BaseModel):
    estudiante: str=Field(max_length=80)
    aprobadas: list[str]=Field(default_factory=list,max_length=50)
@app.get('/')
def home(): return FileResponse(ROOT/'web/index.html')
@app.get('/health')
def health():
    with connect() as c: c.execute('SELECT 1').fetchone()
    return {'status':'ok','version':VERSION,'env':ENV,'flag':FLAG}
@app.get('/inscripciones')
def listado():
    with connect() as c:return [{'estudiante':r[0],'materia':r[1]} for r in c.execute('SELECT estudiante,materia FROM inscripciones ORDER BY estudiante').fetchall()]
@app.post('/inscripciones')
def inscribir(datos:Inscripcion):
    if FLAG=='false':
        log.info(json.dumps({'version':VERSION,'env':ENV,'event':'maintenance','status':503}));raise HTTPException(503,'Inscripción temporalmente deshabilitada')
    with connect() as c:
        if DB.startswith('sqlite:///'): c.execute('BEGIN IMMEDIATE')
        else: c.execute('LOCK TABLE inscripciones IN SHARE ROW EXCLUSIVE MODE')
        estudiante=datos.estudiante.strip()
        inscritos=[r[0].strip() for r in c.execute(sql('SELECT estudiante FROM inscripciones WHERE materia=?'),('PROG-II',)).fetchall()]
        result=evaluar_inscripcion(estudiante,{'codigo':'PROG-II','cupo':30,'prerrequisitos':['PROG-I']},datos.aprobadas,inscritos)
        if result['ok']:c.execute(sql('INSERT INTO inscripciones(estudiante,materia) VALUES (?,?)'),(estudiante,'PROG-II'))
    log.info(json.dumps({'version':VERSION,'env':ENV,'event':'inscripcion','motivo':result['motivo'],'status':200}))
    return result
