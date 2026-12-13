"""Requires disposable PostgreSQL database, never run on real data."""
from api.main import migrate,app,DB
from fastapi.testclient import TestClient
assert DB.startswith('postgresql://')
migrate();migrate();c=TestClient(app)
assert c.get('/health').status_code==200
assert c.post('/inscripciones',json={'estudiante':'PG-SYNTH','aprobadas':[]}).json()['motivo']=='prerrequisito'
assert c.post('/inscripciones',json={'estudiante':'PG-SYNTH','aprobadas':['PROG-I']}).json()['ok']
assert c.post('/inscripciones',json={'estudiante':'PG-SYNTH','aprobadas':['PROG-I']}).json()['motivo']=='duplicada'
print('PostgreSQL smoke OK')
