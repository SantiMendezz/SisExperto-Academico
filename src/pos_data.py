"""
pos_data.py — Datos de ejemplo y utilidades de presentación.
Proporciona historiales de alumnos de prueba y funciones de formateo
de resultados para el Agente Académico LSI FaCENA-UNNE.
"""

# ---------------------------------------------------------------------------
# Historiales de ejemplo para pruebas
# ---------------------------------------------------------------------------

HISTORIAL_ALUMNO_NUEVO = {}

HISTORIAL_ALUMNO_PRIMER_ANIO = {
    "101": "APROBADA",
    "102": "APROBADA",
    "103": "REGULAR",
    "104": "REGULAR",
    "105": "APROBADA",
}

HISTORIAL_ALUMNO_SEGUNDO_ANIO = {
    "101": "APROBADA",
    "102": "APROBADA",
    "103": "APROBADA",
    "104": "APROBADA",
    "105": "APROBADA",
    "201": "APROBADA",
    "202": "APROBADA",
    "203": "REGULAR",
    "204": "APROBADA",
    "205": "REGULAR",
    "206": "APROBADA",
}

HISTORIAL_ALUMNO_APU = {
    "101": "APROBADA",
    "102": "APROBADA",
    "103": "APROBADA",
    "104": "APROBADA",
    "105": "APROBADA",
    "201": "APROBADA",
    "202": "APROBADA",
    "203": "APROBADA",
    "204": "APROBADA",
    "205": "APROBADA",
    "206": "APROBADA",
    "301": "APROBADA",
    "302": "APROBADA",
    "303": "APROBADA",
    "304": "APROBADA",
    "305": "APROBADA",
    "306": "APROBADA",
    "INGLES": "APROBADA",
}

HISTORIALES = {
    "nuevo":       HISTORIAL_ALUMNO_NUEVO,
    "primer_anio": HISTORIAL_ALUMNO_PRIMER_ANIO,
    "segundo_anio": HISTORIAL_ALUMNO_SEGUNDO_ANIO,
    "apu_completo": HISTORIAL_ALUMNO_APU,
}

# ---------------------------------------------------------------------------
# Utilidades de presentación
# ---------------------------------------------------------------------------

ETIQUETAS_ANIO = {
    1: "1er Año",
    2: "2do Año",
    3: "3er Año",
    4: "4to Año",
    5: "5to Año",
}

ETIQUETAS_CICLO = {
    1: "Primer Ciclo (APU)",
    2: "Segundo Ciclo (LSI)",
}

ESTADO_ICONOS = {
    "APROBADA": "✅",
    "REGULAR":  "📋",
    "LIBRE":    "❌",
}


def agrupar_por_anio(materias: list) -> dict:
    """Agrupa una lista de materias dict por campo 'anio'."""
    grupos = {}
    for m in materias:
        anio = m.get("anio", 0)
        grupos.setdefault(anio, []).append(m)
    return dict(sorted(grupos.items()))


def formatear_lista_materias(materias: list, icono: str = "•") -> str:
    """Devuelve una lista de materias agrupada por año y ciclo."""
    if not materias:
        return ""

    grupos = agrupar_por_anio(materias)
    lineas = []

    for anio, items in grupos.items():
        ciclo = items[0].get("ciclo", 1)
        encabezado_anio = ETIQUETAS_ANIO.get(anio, f"{anio}° Año")
        encabezado_ciclo = ETIQUETAS_CICLO.get(ciclo, "")
        lineas.append(f"\n  [{encabezado_anio} — {encabezado_ciclo}]")
        for m in items:
            lineas.append(f"    {icono} {m['nombre']}  (Cód. {m['codigo']})")

    return "\n".join(lineas)


def formatear_historial(historial: dict, plan: dict) -> str:
    """Muestra el estado completo del alumno agrupado por año."""
    if not historial:
        return "  (Sin materias registradas)"

    por_anio = {}
    for cod, estado in historial.items():
        if cod == "INGLES":
            por_anio.setdefault("INGLES", []).append((cod, "Inglés Técnico Informático", estado))
            continue
        if cod in plan:
            anio = plan[cod].get("anio", 0)
            nombre = plan[cod]["nombre"]
            por_anio.setdefault(anio, []).append((cod, nombre, estado))

    lineas = []
    for clave in sorted(por_anio.keys(), key=lambda x: (1, x) if isinstance(x, int) else (2, x)):
        if clave == "INGLES":
            lineas.append("\n  [Prueba de Suficiencia]")
        else:
            ciclo = plan.get(list({c for c, _, _ in por_anio[clave]})[0], {}).get("ciclo", 1)
            lineas.append(f"\n  [{ETIQUETAS_ANIO.get(clave, str(clave))} — {ETIQUETAS_CICLO.get(ciclo, '')}]")
        for cod, nombre, estado in por_anio[clave]:
            icono = ESTADO_ICONOS.get(estado, "❓")
            lineas.append(f"    {icono} ({cod}) {nombre}: {estado}")

    return "\n".join(lineas)
