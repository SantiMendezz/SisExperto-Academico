"""
agente.py — Agente Académico LSI Plan 2009 - FaCENA UNNE.
Procesa comandos del alumno y delega la inferencia al MotorInferencia.
"""
from src.pos_data import formatear_lista_materias, formatear_historial


COMANDOS_DISPONIBLES = {
    "/materias_disponibles": "Lista las materias que podés cursar según tu historial.",
    "/que_puedo_rendir":     "Lista las materias en las que podés rendir examen final.",
    "/estado_apu":           "Muestra tu progreso hacia el título de Analista Programador Universitario (APU).",
    "/estado_grado":         "Muestra tu progreso hacia el título de Licenciado en Sistemas de Información (LSI).",
    "/ver_historial":        "Muestra tu historial académico actual en pantalla.",
    "/validar_historial":    "Valida la consistencia de tu historial y detecta posibles errores.",
    "/ayuda":                "Muestra este listado de comandos.",
}


class AgenteAcademico:
    def __init__(self, motor):
        self.motor = motor

    # ------------------------------------------------------------------
    # Punto de entrada principal
    # ------------------------------------------------------------------
    def responder(self, comando: str, historial_alumno: dict) -> str:
        handlers = {
            "/materias_disponibles": self._cmd_materias_disponibles,
            "/que_puedo_rendir":     self._cmd_que_puedo_rendir,
            "/estado_apu":           self._cmd_estado_apu,
            "/estado_grado":         self._cmd_estado_grado,
            "/ver_historial":        self._cmd_ver_historial,
            "/validar_historial":    self._cmd_validar_historial,
            "/ayuda":                self._cmd_ayuda,
        }

        handler = handlers.get(comando.strip().lower())
        if handler:
            return handler(historial_alumno)

        return (
            "⚠️  Comando no reconocido.\n"
            "Escribí /ayuda para ver los comandos disponibles."
        )

    # ------------------------------------------------------------------
    # Handlers de cada comando
    # ------------------------------------------------------------------
    def _cmd_materias_disponibles(self, historial):
        res = self.motor.evaluar_cursada(historial)
        if not res:
            return "ℹ️  No tenés nuevas materias disponibles para cursar con tu historial actual."
        bloque = formatear_lista_materias(res, icono="→")
        return f"✅ Materias habilitadas para CURSAR:\n{bloque}"

    def _cmd_que_puedo_rendir(self, historial):
        res = self.motor.evaluar_examen_final(historial)
        if not res:
            return "ℹ️  No cumplís los requisitos para rendir examen final en ninguna materia actualmente."
        bloque = formatear_lista_materias(res, icono="→")
        return f"📝 Materias habilitadas para rendir EXAMEN FINAL:\n{bloque}"

    def _cmd_estado_apu(self, historial):
        res = self.motor.auditoria_titulo_intermedio(historial)
        aprobadas = res["total_aprobadas"]
        total = res["total_requerido"]
        ingles = "✅ Acreditado" if res["ingles_ok"] else "❌ Pendiente"

        if res["egresado"]:
            return (
                "🎓 ¡Cumplís todos los requisitos para el título de\n"
                "   Analista Programador Universitario (APU)!\n\n"
                f"   Materias aprobadas: {aprobadas}/{total}\n"
                f"   Inglés Técnico Informático: {ingles}"
            )

        faltantes_txt = formatear_lista_materias(res["faltantes"], icono="✗")
        return (
            f"📊 Progreso hacia APU — Analista Programador Universitario\n"
            f"   Materias aprobadas: {aprobadas}/{total}\n"
            f"   Inglés Técnico Informático: {ingles}\n\n"
            f"   Materias pendientes:\n{faltantes_txt}"
        )

    def _cmd_estado_grado(self, historial):
        res = self.motor.auditoria_titulo_grado(historial)
        aprobadas = res["total_aprobadas"]
        total = res["total_requerido"]
        pfc = "✅ Aprobado" if res["pfc_aprobado"] else "❌ Pendiente"

        if res["egresado"]:
            return (
                "🎓 ¡Cumplís todos los requisitos para el título de\n"
                "   Licenciado en Sistemas de Información (LSI)!\n\n"
                f"   Materias aprobadas: {aprobadas}/{total}\n"
                f"   Proyecto Final de Carrera: {pfc}"
            )

        faltantes_txt = formatear_lista_materias(res["faltantes"], icono="✗")
        return (
            f"📊 Progreso hacia LSI — Licenciado en Sistemas de Información\n"
            f"   Materias aprobadas: {aprobadas}/{total}\n"
            f"   Proyecto Final de Carrera (501): {pfc}\n\n"
            f"   Materias pendientes:\n{faltantes_txt}"
        )

    def _cmd_ver_historial(self, historial):
        if not historial:
            return "ℹ️  Tu historial está vacío. No hay materias registradas."
        plan = self.motor.plan
        bloque = formatear_historial(historial, plan)
        return f"📂 Tu historial académico:\n{bloque}"

    def _cmd_validar_historial(self, historial):
        inconsistencias = self.motor.validar_consistencia(historial)
        if not inconsistencias:
            return "✅ El historial no presenta inconsistencias detectables."
        lineas = [f"⚠️  Se encontraron {len(inconsistencias)} inconsistencia(s):\n"]
        for i, item in enumerate(inconsistencias, 1):
            lineas.append(f"  {i}. {item['materia']}")
            lineas.append(f"     ↳ {item['problema']}")
        return "\n".join(lineas)

    def _cmd_ayuda(self, _historial):
        lineas = ["📖 Comandos disponibles:\n"]
        for cmd, desc in COMANDOS_DISPONIBLES.items():
            lineas.append(f"  {cmd:<25} {desc}")
        return "\n".join(lineas)
