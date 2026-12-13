import copy
import unittest

from campus import evaluar_inscripcion


def materia(cupo=30, prerrequisitos=()):
    return {"codigo": "PROG-II", "cupo": cupo, "prerrequisitos": list(prerrequisitos)}


ACEPTADA = {"ok": True, "motivo": "aceptada"}
PRERREQUISITO = {"ok": False, "motivo": "prerrequisito"}


class PruebasInscripcion(unittest.TestCase):
    def test_TC011_identificador_vacio(self):
        self.assertEqual(
            evaluar_inscripcion("", materia(), [], []),
            {"ok": False, "motivo": "estudiante_vacio"},
        )

    def test_TC012_estudiante_ya_inscrito(self):
        self.assertEqual(
            evaluar_inscripcion("EST-001", materia(), [], ["EST-001"]),
            {"ok": False, "motivo": "duplicada"},
        )

    def test_TC013_cupo_completo(self):
        self.assertEqual(
            evaluar_inscripcion("EST-001", materia(cupo=2), [], ["EST-002", "EST-003"]),
            {"ok": False, "motivo": "sin_cupo"},
        )

    def test_TC014_falta_prerrequisito(self):
        # REQ-014 / CR-007: EST-001, PROG-II exige PROG-I, ninguna aprobada, cupo disponible.
        self.assertEqual(
            evaluar_inscripcion("EST-001", materia(prerrequisitos=["PROG-I"]), [], []),
            PRERREQUISITO,
        )

    def test_TC015_sin_prerrequisitos_y_con_cupo(self):
        self.assertEqual(evaluar_inscripcion("EST-001", materia(), [], []), ACEPTADA)

    def test_TC016_todos_los_prerrequisitos_aprobados(self):
        self.assertEqual(
            evaluar_inscripcion(
                "EST-001", materia(prerrequisitos=["PROG-I", "MAT-I"]), ["MAT-I", "PROG-I", "FIS-I"], []
            ),
            ACEPTADA,
        )

    def test_TC017_prerrequisitos_aprobados_en_parte(self):
        self.assertEqual(
            evaluar_inscripcion("EST-001", materia(prerrequisitos=["PROG-I", "MAT-I"]), ["PROG-I"], []),
            PRERREQUISITO,
        )

    def test_TC018_no_modifica_las_entradas(self):
        argumentos = ("EST-001", materia(prerrequisitos=["PROG-I", "MAT-I"]), ["PROG-I"], ["EST-002"])
        copia_previa = copy.deepcopy(argumentos)  # copia independiente, no otra referencia
        evaluar_inscripcion(*argumentos)
        self.assertEqual(argumentos, copia_previa)


if __name__ == "__main__":
    unittest.main()
