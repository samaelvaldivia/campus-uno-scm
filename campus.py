"""Campus UNO: regla de inscripción a una materia.

Contrato público (ver docs/requisitos.md, REQ-010):

    evaluar_inscripcion(estudiante_id, materia, aprobadas, inscritos) -> dict

    estudiante_id  str          identificador del estudiante, p. ej. "EST-001"
    materia        dict         {"codigo": str, "cupo": int, "prerrequisitos": list[str]}
    aprobadas      list[str]    códigos de materias aprobadas por el estudiante
    inscritos      list[str]    identificadores ya inscritos en la materia

    Devuelve {"ok": True, "motivo": "aceptada"} o {"ok": False, "motivo": <motivo>}.

La función es pura: no modifica sus argumentos ni guarda datos.
"""


def evaluar_inscripcion(estudiante_id, materia, aprobadas, inscritos):
    if not estudiante_id or not estudiante_id.strip():
        return {"ok": False, "motivo": "estudiante_vacio"}
    if estudiante_id in inscritos:
        return {"ok": False, "motivo": "duplicada"}
    if len(inscritos) >= materia["cupo"]:
        return {"ok": False, "motivo": "sin_cupo"}
    # REQ-014 (CR-007): todos los prerrequisitos deben estar entre las aprobadas.
    if not set(materia["prerrequisitos"]) <= set(aprobadas):
        return {"ok": False, "motivo": "prerrequisito"}
    return {"ok": True, "motivo": "aceptada"}

# Alias de compatibilidad con el prototipo previo.
evaluar = evaluar_inscripcion
