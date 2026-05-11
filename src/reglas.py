"""
reglas.py — Sistema Experto Académico LSI Plan 2009 - FaCENA UNNE
=================================================================
Implementa los componentes clásicos de un Sistema Experto basado en reglas
con Encadenamiento hacia Adelante (Forward Chaining / Modus Ponens).

Arquitectura del SE:
  - Base de Conocimiento (BC): plan de estudio con correlativas (reglas IF-THEN)
  - Memoria de Trabajo (MT): historial académico del alumno (hechos/evidencias)
  - Motor de Inferencia (MI): aplica las reglas sobre la MT para derivar conclusiones

Referencia: Castillo et al. (1996); Mariño (2019); Russell & Norvig (2008)
"""


# ===========================================================================
# MEMORIA DE TRABAJO
# Representa los hechos conocidos del caso bajo consulta.
# En este dominio: el historial académico del alumno (materia → estado).
# ===========================================================================
class MemoriaDeTrabajo:
    """
    Almacena los hechos (evidencias) del caso actual.
    Objeto-Atributo-Valor: (codigo_materia, 'estado', 'APROBADA'|'REGULAR'|'LIBRE')
    """
    def __init__(self, historial: dict):
        self._hechos = dict(historial)

    def obtener_estado(self, codigo: str) -> str | None:
        return self._hechos.get(codigo)

    def agregar_hecho(self, codigo: str, estado: str):
        self._hechos[codigo] = estado

    def es_aprobada(self, codigo: str) -> bool:
        return self._hechos.get(codigo) == "APROBADA"

    def es_regular(self, codigo: str) -> bool:
        return self._hechos.get(codigo) in ("REGULAR", "APROBADA")

    def items(self):
        return self._hechos.items()

    def __contains__(self, codigo):
        return codigo in self._hechos


# ===========================================================================
# BASE DE CONOCIMIENTO
# Contiene las reglas IF-THEN del dominio (correlativas del plan de estudio).
# Es de naturaleza estática: no cambia durante la consulta.
# ===========================================================================
class BaseDeConocimiento:
    """
    Carga y expone las reglas del dominio académico desde el plan de estudio.

    Cada materia codifica reglas implícitas del tipo:
      SI <correlativas_aprobadas> Y <correlativas_regulares>
      ENTONCES alumno_puede_cursar(<materia>)

      SI materia_regular Y <correlativas_aprobadas>
      ENTONCES alumno_puede_rendir(<materia>)
    """
    def __init__(self, plan: dict):
        self.materias = plan["materias"]
        self.config   = plan.get("configuracion", {})

    def reglas_cursada(self) -> dict:
        """Devuelve las reglas IF-THEN para habilitar cursada."""
        return {
            cod: {
                "nombre": d["nombre"],
                "anio":   d.get("anio"),
                "ciclo":  d.get("ciclo", 1),
                "cond_aprobadas": d["correlativas_cursar"]["aprobadas"],
                "cond_regulares": d["correlativas_cursar"]["regulares"],
            }
            for cod, d in self.materias.items()
        }

    def reglas_examen(self) -> dict:
        """Devuelve las reglas IF-THEN para habilitar examen final."""
        return {
            cod: {
                "nombre": d["nombre"],
                "anio":   d.get("anio"),
                "ciclo":  d.get("ciclo", 1),
                "cond_aprobadas": d["correlativas_rendir"]["aprobadas"],
                "es_proyecto_final": d.get("es_proyecto_final", False),
            }
            for cod, d in self.materias.items()
        }

    def materias_ciclo_apu(self) -> list:
        anios = self.config.get("titulo_intermedio", {}).get("anios_ciclo", [1, 2, 3])
        return [
            cod for cod, d in self.materias.items()
            if d.get("anio", 0) in anios and not d.get("es_proyecto_final")
        ]

    def requiere_ingles_apu(self) -> bool:
        return self.config.get("titulo_intermedio", {}).get("requiere_ingles", True)

    def codigo_proyecto_final(self) -> str:
        return self.config.get("titulo_grado", {}).get("codigo_proyecto_final", "501")

    def materias_grado(self) -> list:
        return [cod for cod, d in self.materias.items() if not d.get("es_proyecto_final")]


# ===========================================================================
# MOTOR DE INFERENCIA
# Aplica las reglas de la BC sobre la MT usando Encadenamiento hacia Adelante.
# Ciclo: Emparejar → Seleccionar → Ejecutar (disparar regla).
# ===========================================================================
class MotorInferencia:
    """
    Motor de Inferencia con Encadenamiento hacia Adelante (Forward Chaining).

    Estrategia: Modus Ponens
      SI premisa es verdadera ENTONCES conclusión es verdadera.

    Proceso por regla:
      1. Emparejar: verificar si los antecedentes (correlativas) se satisfacen en la MT.
      2. Seleccionar: la regla queda activada (conjunto de conflicto).
      3. Ejecutar: se agrega la conclusión al conjunto de resultados.
    """
    def __init__(self, base_conocimiento: BaseDeConocimiento):
        self.bc = base_conocimiento

    # ------------------------------------------------------------------
    # Regla 1 — Encadenamiento hacia adelante: CURSADA
    # Dispara cuando: aprobadas(req) ∧ regulares(req) → puede_cursar(materia)
    # ------------------------------------------------------------------
    def evaluar_cursada(self, mt: MemoriaDeTrabajo) -> list:
        """
        Recorre todas las reglas de cursada y dispara las que se satisfacen.
        Retorna la lista de materias habilitadas (conclusiones derivadas).
        """
        conclusiones = []

        for cod, regla in self.bc.reglas_cursada().items():
            # No evaluar materias ya cursadas o aprobadas
            if mt.obtener_estado(cod) in ("APROBADA", "REGULAR"):
                continue

            # EMPAREJAR antecedentes de la regla con hechos de la MT
            premisa_aprobadas = all(mt.es_aprobada(m) for m in regla["cond_aprobadas"])
            premisa_regulares = all(mt.es_regular(m)  for m in regla["cond_regulares"])

            # DISPARAR: si premisa es verdadera → agregar conclusión
            if premisa_aprobadas and premisa_regulares:
                conclusiones.append({
                    "codigo": cod,
                    "nombre": regla["nombre"],
                    "anio":   regla["anio"],
                    "ciclo":  regla["ciclo"],
                })

        return sorted(conclusiones, key=lambda m: (m["anio"], m["codigo"]))

    # ------------------------------------------------------------------
    # Regla 2 — Encadenamiento hacia adelante: EXAMEN FINAL
    # Dispara cuando: regular(materia) ∧ aprobadas(req) → puede_rendir(materia)
    # ------------------------------------------------------------------
    def evaluar_examen_final(self, mt: MemoriaDeTrabajo) -> list:
        """
        Recorre las reglas de examen y dispara las aplicables.
        Regla especial para Proyecto Final: todas las anteriores deben estar APROBADAS.
        """
        conclusiones = []

        for cod, regla in self.bc.reglas_examen().items():
            # Antecedente base: la materia debe estar REGULAR
            if mt.obtener_estado(cod) != "REGULAR":
                continue

            # Regla especial: Proyecto Final de Carrera
            if "TODAS_LAS_ANTERIORES" in regla["cond_aprobadas"]:
                todas_ok = all(
                    mt.es_aprobada(m)
                    for m in self.bc.materias_grado()
                    if m != cod
                )
                if todas_ok:
                    conclusiones.append({
                        "codigo": cod,
                        "nombre": regla["nombre"],
                        "anio":   regla["anio"],
                        "ciclo":  regla["ciclo"],
                    })
                continue

            # Regla general: verificar correlativas de rendir
            if all(mt.es_aprobada(m) for m in regla["cond_aprobadas"]):
                conclusiones.append({
                    "codigo": cod,
                    "nombre": regla["nombre"],
                    "anio":   regla["anio"],
                    "ciclo":  regla["ciclo"],
                })

        return sorted(conclusiones, key=lambda m: (m["anio"], m["codigo"]))

    # ------------------------------------------------------------------
    # Regla 3 — Auditoría: Título Intermedio (APU)
    # ------------------------------------------------------------------
    def auditoria_titulo_intermedio(self, mt: MemoriaDeTrabajo) -> dict:
        """
        Verifica el progreso hacia el APU.
        Requiere: todas las materias de 1°-3° año APROBADAS + Inglés Técnico.
        """
        materias_apu = self.bc.materias_ciclo_apu()
        aprobadas    = [c for c in materias_apu if mt.es_aprobada(c)]
        faltantes    = [
            {
                "codigo": c,
                "nombre": self.bc.materias[c]["nombre"],
                "anio":   self.bc.materias[c].get("anio"),
                "ciclo":  self.bc.materias[c].get("ciclo", 1),
            }
            for c in materias_apu if c not in aprobadas
        ]
        ingles_ok = not self.bc.requiere_ingles_apu() or mt.es_aprobada("INGLES")

        return {
            "total_requerido": len(materias_apu),
            "total_aprobadas": len(aprobadas),
            "faltantes":       sorted(faltantes, key=lambda m: (m["anio"], m["codigo"])),
            "ingles_ok":       ingles_ok,
            "egresado":        len(faltantes) == 0 and ingles_ok,
        }

    # ------------------------------------------------------------------
    # Regla 4 — Auditoría: Título de Grado (LSI)
    # ------------------------------------------------------------------
    def auditoria_titulo_grado(self, mt: MemoriaDeTrabajo) -> dict:
        """
        Verifica el progreso hacia el LSI.
        Requiere: 29 materias APROBADAS + defensa del Proyecto Final.
        """
        cod_pfc      = self.bc.codigo_proyecto_final()
        materias_g   = self.bc.materias_grado()
        aprobadas    = [c for c in materias_g if mt.es_aprobada(c)]
        faltantes    = [
            {
                "codigo": c,
                "nombre": self.bc.materias[c]["nombre"],
                "anio":   self.bc.materias[c].get("anio"),
                "ciclo":  self.bc.materias[c].get("ciclo", 1),
            }
            for c in materias_g if c not in aprobadas
        ]
        pfc_aprobado = mt.es_aprobada(cod_pfc)

        return {
            "total_requerido": len(materias_g),
            "total_aprobadas": len(aprobadas),
            "faltantes":       sorted(faltantes, key=lambda m: (m["anio"], m["codigo"])),
            "pfc_aprobado":    pfc_aprobado,
            "egresado":        len(faltantes) == 0 and pfc_aprobado,
        }

    # ------------------------------------------------------------------
    # Regla 5 — Control de coherencia del historial (consistencia de la MT)
    # ------------------------------------------------------------------
    def validar_consistencia(self, mt: MemoriaDeTrabajo) -> list:
        """
        Detecta inconsistencias entre la MT y las reglas de la BC.
        Ejemplo: materia APROBADA sin sus correlativas de rendir aprobadas.
        """
        inconsistencias = []
        plan = self.bc.materias

        for cod, estado in mt.items():
            if cod not in plan or estado not in ("APROBADA", "REGULAR"):
                continue

            req_rendir = plan[cod]["correlativas_rendir"]["aprobadas"]
            if "TODAS_LAS_ANTERIORES" in req_rendir:
                continue

            if estado == "APROBADA":
                for prereq in req_rendir:
                    if not mt.es_aprobada(prereq):
                        inconsistencias.append({
                            "materia":  f"({cod}) {plan[cod]['nombre']}",
                            "problema": (
                                f"Está APROBADA pero su correlativa de rendir "
                                f"({prereq}) {plan.get(prereq, {}).get('nombre', prereq)} "
                                f"no está aprobada."
                            ),
                        })

            if estado == "REGULAR":
                for prereq in plan[cod]["correlativas_cursar"]["aprobadas"]:
                    if not mt.es_aprobada(prereq):
                        inconsistencias.append({
                            "materia":  f"({cod}) {plan[cod]['nombre']}",
                            "problema": (
                                f"Está REGULAR pero su correlativa de cursada "
                                f"({prereq}) {plan.get(prereq, {}).get('nombre', prereq)} "
                                f"no está aprobada."
                            ),
                        })

        return inconsistencias
