import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
T=tempfile.TemporaryDirectory();os.environ['DATABASE_URL']='sqlite:///'+str(Path(T.name)/'test.sqlite3');os.environ['APP_ENV']='dev';os.environ['ENROLLMENT_ENABLED']='true'
from api.main import app,migrate
class CampusTest(unittest.TestCase):
    def test_flow(self):
        migrate();migrate();c=TestClient(app)
        self.assertEqual(c.get('/').status_code,200)
        self.assertEqual(c.get('/health').json()['status'],'ok')
        self.assertEqual(c.post('/inscripciones',json={'estudiante':'E1','aprobadas':[]}).json(),{'ok':False,'motivo':'prerrequisito'})
        self.assertTrue(c.post('/inscripciones',json={'estudiante':'E1','aprobadas':['PROG-I']}).json()['ok'])
        self.assertEqual(c.get('/inscripciones').json(),[{'estudiante':'E1','materia':'PROG-II'}])
        self.assertEqual(c.post('/inscripciones',json={'estudiante':'E1','aprobadas':['PROG-I']}).json()['motivo'],'duplicada')

    def test_legacy_identifier_duplicate(self):
        from api.main import connect, sql
        migrate()
        with connect() as conn:
            conn.execute(
                sql('INSERT INTO inscripciones(estudiante,materia) VALUES (?,?)'),
                (' E-LEGACY ', 'PROG-II')
            )
        try:
            c = TestClient(app)
            result = c.post('/inscripciones', json={
                'estudiante': 'E-LEGACY',
                'aprobadas': ['PROG-I']
            }).json()
            self.assertEqual(result, {
                'ok': False,
                'motivo': 'duplicada'
            })
        finally:
            with connect() as conn:
                conn.execute(
                    sql('DELETE FROM inscripciones WHERE estudiante IN (?,?)'),
                    (' E-LEGACY ', 'E-LEGACY')
                )
