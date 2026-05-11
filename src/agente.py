"""
agente.py — Agente Académico del Sistema Experto LSI Plan 2009 - FaCENA UNNE
=============================================================================
El Agente actúa como interfaz entre el usuario y el Motor de Inferencia.
Interpreta los comandos, construye la Memoria de Trabajo a partir del historial
del alumno, delega la inferencia al Motor y presenta las conclusiones obtenidas.

Rol del Agente en el SE:
  - Recibe los hechos del usuario (historial académico).
  - Instancia la Memoria de Trabajo con esos hechos.
  - Invoca al Motor de Inferencia para aplicar las reglas de la BC sobre la MT.
  - Formatea y devuelve las conclusiones al usuario (Subsistema de Explicación).
"""
from src.pos_data import formatear_lista_materias, formatear_historial
from src.reglas import MemoriaDeTrabajo


COMANDOS_DISPONIBLES = {
    "/materias_disponibles": "Lista las materias que podés cursar según tu historial.",
    "/que_puedo_rendir":     "Lista las materias en las que podés rendir examen final.",
    "/estado_apu":           "Muestra tu progreso hacia el título de APU.",
    "/estado_grado":         "Muestra tu progreso hacia el título de LSI.",
    "/ver_historial":        "Muestra tu historial académico actual.",
    "/validar_historial":    "Detecta inconsistencias en tu historial académico.",
    "/ayuda":                "Muestra este listado de comandos.",
}


class AgenteAcademico:
    """
    Agente del Sistema Experto Académico.

    Coordina los tres componentes del SE:
      1. Memoria de Trabajo  → construida a partir del historial del alumno.
      2. Motor de Inferencia → aplica reglas IF-THEN (encadenamiento hacia adelante).
      3. Subsistema de Explicación → las respuestas muestran las conclusiones derivadas.
    """

    def __init__(self, motor):
        self.motor = motor  # Motor de Inferencia

    # ------------------------------------------------------------------
    # Punto de entrada: despacha el comando al handler correspondiente
    # ------------------------------------------------------------------
    def responder(self, comando: str, historial_alumno: dict) -> str:
        # Construir la Memoria de Trabajo con los hechos del alumno
        mt = MemoriaDeTrabajo(historial_alumno)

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
            return handler(mt, historial_alumno)

        return (
            "⚠️  Comando no reconocido.\n"
            "Escribí /ayuda para ver los comandos disponibles."
        )

    # ------------------------------------------------------------------
    # Handlers — cada uno invoca al Motor de Inferencia y formatea
    # la conclusión obtenida (Subsistema de Explicación).
    # ------------------------------------------------------------------

    def _cmd_materias_disponibles(self, mt: MemoriaDeTrabajo, _h):
        """
        Motor aplica Regla 1 (Forward Chaining):
        SI correlativas satisfechas ENTONCES materia habilitada para cursar.
        """
        conclusiones = self.motor.evaluar_cursada(mt)
        if not conclusiones:
            return "ℹ️  No tenés nuevas materias disponibles para cursar con tu historial actual."
        bloque = formatear_lista_materias(conclusiones, icono="→")
        return (
            f"✅ Materias habilitadas para CURSAR:\n{bloque}\n\n"
            f"   [Motor de Inferencia: {len(conclusiones)} regla(s) disparada(s)]"
        )

    def _cmd_que_puedo_rendir(self, mt: MemoriaDeTrabajo, _h):
        """
        Motor aplica Regla 2 (Forward Chaining):
        SI materia REGULAR ∧ correlativas aprobadas ENTONCES puede rendir final.
        """
        conclusiones = self.motor.evaluar_examen_final(mt)
        if not conclusiones:
            return "ℹ️  No cumplís los requisitos para rendir examen final en ninguna materia actualmente."
        bloque = formatear_lista_materias(conclusiones, icono="→")
        return (
            f"📝 Materias habilitadas para rendir EXAMEN FINAL:\n{bloque}\n\n"
            f"   [Motor de Inferencia: {len(conclusiones)} regla(s) disparada(s)]"
        )

    def _cmd_estado_apu(self, mt: MemoriaDeTrabajo, _h):
        """Motor aplica Regla 3: auditoría de requisitos para el título de APU."""
        res      = self.motor.auditoria_titulo_intermedio(mt)
        aprobadas = res["total_aprobadas"]
        total     = res["total_requerido"]
        ingles    = "✅ Acreditado" if res["ingles_ok"] else "❌ Pendiente"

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

    def _cmd_estado_grado(self, mt: MemoriaDeTrabajo, _h):
        """Motor aplica Regla 4: auditoría de requisitos para el título de LSI."""
        res      = self.motor.auditoria_titulo_grado(mt)
        aprobadas = res["total_aprobadas"]
        total     = res["total_requerido"]
        pfc       = "✅ Aprobado" if res["pfc_aprobado"] else "❌ Pendiente"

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

    def _cmd_ver_historial(self, mt: MemoriaDeTrabajo, historial):
        """Muestra los hechos actuales cargados en la Memoria de Trabajo."""
        if not historial:
            return "ℹ️  Tu historial está vacío. No hay hechos registrados en la Memoria de Trabajo."
        bloque = formatear_historial(historial, self.motor.bc.materias)
        return f"📂 Memoria de Trabajo — Historial académico actual:\n{bloque}"

    def _cmd_validar_historial(self, mt: MemoriaDeTrabajo, _h):
        """
        Motor aplica Regla 5: control de coherencia entre la MT y la BC.
        Detecta hechos contradictorios con las reglas del dominio.
        """
        inconsistencias = self.motor.validar_consistencia(mt)
        if not inconsistencias:
            return "✅ La Memoria de Trabajo no presenta inconsistencias con la Base de Conocimiento."
        lineas = [f"⚠️  Se encontraron {len(inconsistencias)} inconsistencia(s) en la MT:\n"]
        for i, item in enumerate(inconsistencias, 1):
            lineas.append(f"  {i}. {item['materia']}")
            lineas.append(f"     ↳ {item['problema']}")
        return "\n".join(lineas)

    def _cmd_ayuda(self, _mt, _h):
        lineas = ["📖 Comandos disponibles:\n"]
        for cmd, desc in COMANDOS_DISPONIBLES.items():
            lineas.append(f"  {cmd:<25} {desc}")
        return "\n".join(lineas)
