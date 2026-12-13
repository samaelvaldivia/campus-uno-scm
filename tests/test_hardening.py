import unittest, subprocess, sys, os
from fastapi.testclient import TestClient
from api.main import app,migrate
class Hardening(unittest.TestCase):
    def test_metrics(self):
        migrate(); c=TestClient(app); c.get('/'); m=c.get('/metrics').json()
        self.assertGreaterEqual(m['requests'],1); self.assertIn('version',m); self.assertGreaterEqual(m['error_rate'],0)
    def test_invalid_config(self):
        for env in ({'APP_ENV':'prod','LOCAL_DEMO':'1'},{'APP_ENV':'bad'},{'ENROLLMENT_ENABLED':'maybe'},{'APP_ENV':'prod','LOCAL_DEMO':'0','DATABASE_URL':'sqlite:///x'}):
            p=subprocess.run([sys.executable,'-c','import api.main'],env={**os.environ,**env},capture_output=True)
            self.assertNotEqual(p.returncode,0)
