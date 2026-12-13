"""Run only against a disposable PostgreSQL test database."""
from concurrent.futures import ThreadPoolExecutor
from api.main import migrate, app, DB, connect
from fastapi.testclient import TestClient
assert DB.startswith('postgresql://')
migrate(); migrate()
with connect() as c:
    c.execute('DELETE FROM inscripciones')
    assert c.execute('SELECT count(*) FROM schema_migrations').fetchone()[0] >= 2
with TestClient(app) as c:
    assert c.get('/health').status_code == 200
    assert c.post('/inscripciones',json={'estudiante':'PG-SYNTH','aprobadas':[]}).json()['motivo']=='prerrequisito'
def enroll(i):
    with TestClient(app) as c:
        return c.post('/inscripciones',json={'estudiante':i,'aprobadas':['PROG-I']}).json()
with ThreadPoolExecutor(max_workers=8) as pool:
    same=list(pool.map(enroll,['PG-SYNTH']*8))
    assert sum(x['ok'] for x in same)==1
    many=list(pool.map(enroll,[f'PG-{i}' for i in range(40)]))
    assert sum(x['ok'] for x in many)==29
with connect() as c: assert c.execute('SELECT count(*) FROM inscripciones').fetchone()[0]==30
print('PostgreSQL: migrations idempotent, duplicate concurrency and capacity OK')
