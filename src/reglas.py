"""
reglas.py — Motor de Inferencia con Encadenamiento hacia Adelante.
Implementa las reglas del dominio académico LSI Plan 2009 - FaCENA UNNE.
"""


class MotorInferencia:
    def __init__(self, knowledge_base):
        """Carga la Base de Conocimiento (Plan de Estudio)."""
        self.plan = knowledge_base["materias"]
        self.config = knowledge_base.get("configuracion", {})

    # ------------------------------------------------------------------
    # Regla 1: Evaluación de CURSADA (Encadenamiento hacia adelante)
    # ------------------------------------------------------------------
    def evaluar_cursada(self, historial):
        """
        Determina qué materias puede CURSAR el alumno.
        Precondición: correlativas_cursar (aprobadas + regulares) satisfechas.
        """
        disponibles = []
        for cod, data in self.plan.items():
            estado_actual = historial.get(cod)
            if estado_actual in ("APROBADA", "REGULAR"):
                continue

            req = data["correlativas_cursar"]
            cumple_aprobadas = all(
                historial.get(m) == "APROBADA" for m in req["aprobadas"]
            )
            cumple_regulares = all(
                historial.get(m) in ("REGULAR", "APROBADA") for m in req["regulares"]
            )

            if cumple_aprobadas and cumple_regulares:
                disponibles.append({
                    "codigo": cod,
                    "nombre": data["nombre"],
                    "anio": data.get("anio"),
                    "ciclo": data.get("ciclo", 1),
                })

        return sorted(disponibles, key=lambda m: (m["anio"], m["codigo"]))

    # ------------------------------------------------------------------
    # Regla 2: Evaluación de EXAMEN FINAL
    # ------------------------------------------------------------------
    def evaluar_examen_final(self, historial):
        """
        Determina qué materias puede RENDIR (Examen Final).
        Precondición: materia REGULAR + correlativas_rendir APROBADAS.
        """
        rendibles = []
        for cod, data in self.plan.items():
            if historial.get(cod) != "REGULAR":
                continue

            req = data["correlativas_rendir"]

            # Regla especial: Proyecto Final requiere TODAS las anteriores
            if "TODAS_LAS_ANTERIORES" in req["aprobadas"]:
                todas = all(
                    historial.get(m) == "APROBADA"
                    for m in self.plan
                    if m != "501" and not self.plan[m].get("es_proyecto_final")
                )
                if todas:
                    rendibles.append({
                        "codigo": cod,
                        "nombre": data["nombre"],
                        "anio": data.get("anio"),
                        "ciclo": data.get("ciclo", 2),
                    })
                continue

            if all(historial.get(m) == "APROBADA" for m in req["aprobadas"]):
                rendibles.append({
                    "codigo": cod,
                    "nombre": data["nombre"],
                    "anio": data.get("anio"),
                    "ciclo": data.get("ciclo", 1),
                })

        return sorted(rendibles, key=lambda m: (m["anio"], m["codigo"]))

    # ------------------------------------------------------------------
    # Regla 3: Auditoría Título Intermedio (APU)
    # ------------------------------------------------------------------
    def auditoria_titulo_intermedio(self, historial):
        """
        Verifica el progreso hacia Analista Programador Universitario.
        Requiere: 17 materias de años 1-3 + Inglés Técnico Informático.
        """
        anios_apu = self.config.get("titulo_intermedio", {}).get("anios_ciclo", [1, 2, 3])
        requiere_ingles = self.config.get("titulo_intermedio", {}).get("requiere_ingles", True)

        materias_apu = [
            cod for cod, d in self.plan.items()
            if d.get("anio", 0) in anios_apu and not d.get("es_proyecto_final")
        ]
        aprobadas = [c for c in materias_apu if historial.get(c) == "APROBADA"]
        faltantes = [
            {"codigo": c, "nombre": self.plan[c]["nombre"], "anio": self.plan[c].get("anio")}
            for c in materias_apu if c not in aprobadas
        ]

        ingles_ok = not requiere_ingles or historial.get("INGLES") == "APROBADA"

        return {
            "total_requerido": len(materias_apu),
            "total_aprobadas": len(aprobadas),
            "faltantes": sorted(faltantes, key=lambda m: (m["anio"], m["codigo"])),
            "ingles_ok": ingles_ok,
            "egresado": len(faltantes) == 0 and ingles_ok,
        }

    # ------------------------------------------------------------------
    # Regla 4: Auditoría Título de Grado (LSI)
    # ------------------------------------------------------------------
    def auditoria_titulo_grado(self, historial):
        """
        Verifica el progreso hacia Licenciado en Sistemas de Información.
        Requiere: 29 materias (excluyendo Proyecto Final) + defensa del PFC.
        """
        cod_pfc = self.config.get("titulo_grado", {}).get("codigo_proyecto_final", "501")
        materias_grado = [
            cod for cod, d in self.plan.items()
            if not d.get("es_proyecto_final")
        ]
        aprobadas = [c for c in materias_grado if historial.get(c) == "APROBADA"]
        faltantes = [
            {"codigo": c, "nombre": self.plan[c]["nombre"], "anio": self.plan[c].get("anio")}
            for c in materias_grado if c not in aprobadas
        ]
        pfc_aprobado = historial.get(cod_pfc) == "APROBADA"

        return {
            "total_requerido": len(materias_grado),
            "total_aprobadas": len(aprobadas),
            "faltantes": sorted(faltantes, key=lambda m: (m["anio"], m["codigo"])),
            "pfc_aprobado": pfc_aprobado,
            "egresado": len(faltantes) == 0 and pfc_aprobado,
        }

    # ------------------------------------------------------------------
    # Regla 5: Validación de Consistencia del Historial
    # ------------------------------------------------------------------
    def validar_consistencia(self, historial):
        """
        Detecta inconsistencias en el historial académico del alumno.
        Ejemplo: tener aprobada una materia sin sus correlativas satisfechas.
        """
        inconsistencias = []

        for cod, estado in historial.items():
            if cod not in self.plan or estado not in ("APROBADA", "REGULAR"):
                continue

            data = self.plan[cod]
            req_rendir = data["correlativas_rendir"]["aprobadas"]

            if "TODAS_LAS_ANTERIORES" in req_rendir:
                continue

            # Si está APROBADA, sus correlativas de rendir deben estar APROBADAS
            if estado == "APROBADA":
                for prereq in req_rendir:
                    if prereq not in historial or historial[prereq] != "APROBADA":
                        inconsistencias.append({
                            "materia": f"({cod}) {data['nombre']}",
                            "problema": f"Está APROBADA pero la correlativa ({prereq}) "
                                        f"{self.plan.get(prereq, {}).get('nombre', prereq)} "
                                        f"no está aprobada.",
                        })

            # Si está REGULAR, sus correlativas de cursada deben estar satisfechas
            if estado == "REGULAR":
                req_cursar = data["correlativas_cursar"]
                for prereq in req_cursar["aprobadas"]:
                    if historial.get(prereq) != "APROBADA":
                        inconsistencias.append({
                            "materia": f"({cod}) {data['nombre']}",
                            "problema": f"Está REGULAR pero la correlativa ({prereq}) "
                                        f"{self.plan.get(prereq, {}).get('nombre', prereq)} "
                                        f"no está aprobada.",
                        })

        return inconsistencias
