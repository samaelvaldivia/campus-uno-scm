import unittest
from api.main import Inscripcion
from pydantic import ValidationError
class Validation(unittest.TestCase):
    def test_long_id(self):
        with self.assertRaises(ValidationError): Inscripcion(estudiante='x'*81)
    def test_many_courses(self):
        with self.assertRaises(ValidationError): Inscripcion(estudiante='X',aprobadas=['A']*51)
