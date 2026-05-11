"""
main.py — Interfaz de línea de comandos del Agente Académico LSI.
FaCENA - UNNE | Plan de Estudio 2009

Uso:
    python main.py                        # historial vacío
    python main.py --perfil primer_anio   # historial de ejemplo
"""
import json
import argparse
import sys
import os

# Forzar UTF-8 en la salida estándar (necesario en Windows)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))

from src.reglas import MotorInferencia
from src.agente import AgenteAcademico
from src.pos_data import HISTORIALES

PLAN_PATH = os.path.join(os.path.dirname(__file__), "data", "plan_lsi.json")

BANNER = """
+--------------------------------------------------------------+
|      AGENTE ACADEMICO - Licenciatura en Sistemas de          |
|          Informacion  |  Plan 2009  |  FaCENA - UNNE         |
+--------------------------------------------------------------+
  Escribi /ayuda para ver los comandos disponibles.
  Escribi 'salir' para terminar la sesion.
"""

ESTADOS_VALIDOS = {"APROBADA", "REGULAR", "LIBRE"}


def cargar_plan(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ingresar_historial_interactivo(plan: dict) -> dict:
    """Permite al alumno ingresar su historial materia por materia."""
    print("\n📋 Ingreso de historial académico")
    print("   Para cada materia indicá: A (Aprobada) / R (Regular) / L (Libre) / Enter para omitir\n")
    historial = {}

    materias_ordenadas = sorted(
        plan["materias"].items(),
        key=lambda x: (x[1].get("anio", 0), x[0])
    )

    anio_actual = None
    for cod, data in materias_ordenadas:
        if data.get("anio") != anio_actual:
            anio_actual = data.get("anio")
            print(f"\n  ── {anio_actual}° Año ──")

        while True:
            raw = input(f"  ({cod}) {data['nombre']}: ").strip().upper()
            if raw == "":
                break
            if raw in ("A", "APROBADA"):
                historial[cod] = "APROBADA"
                break
            elif raw in ("R", "REGULAR"):
                historial[cod] = "REGULAR"
                break
            elif raw in ("L", "LIBRE"):
                historial[cod] = "LIBRE"
                break
            else:
                print("    ⚠️  Ingresá A, R, L o Enter para omitir.")

    # Inglés Técnico Informático (prueba de suficiencia)
    while True:
        raw = input("\n  Inglés Técnico Informático (prueba de suficiencia) A/R/Enter: ").strip().upper()
        if raw == "":
            break
        if raw in ("A", "APROBADA"):
            historial["INGLES"] = "APROBADA"
            break
        elif raw in ("R", "REGULAR"):
            historial["INGLES"] = "REGULAR"
            break
        else:
            print("    ⚠️  Ingresá A, R o Enter para omitir.")

    return historial


def loop_principal(agente: AgenteAcademico, historial: dict):
    """Ciclo principal de interacción con el agente."""
    while True:
        try:
            entrada = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Hasta luego. ¡Éxitos en tus estudios!")
            break

        if not entrada:
            continue

        if entrada.lower() in ("salir", "exit", "quit"):
            print("👋 Hasta luego. ¡Éxitos en tus estudios!")
            break

        respuesta = agente.responder(entrada, historial)
        print(f"\n{respuesta}")


def main():
    parser = argparse.ArgumentParser(
        description="Agente Académico LSI - FaCENA UNNE"
    )
    parser.add_argument(
        "--perfil",
        choices=list(HISTORIALES.keys()),
        default=None,
        help="Cargar un historial de ejemplo predefinido.",
    )
    parser.add_argument(
        "--interactivo",
        action="store_true",
        help="Ingresar el historial materia por materia.",
    )
    args = parser.parse_args()

    plan = cargar_plan(PLAN_PATH)
    motor = MotorInferencia(plan)
    agente = AgenteAcademico(motor)

    print(BANNER)
    print(f"  Plan: {plan.get('plan')} | Institución: {plan.get('institucion')}")
    print(f"  Materias cargadas: {len(plan['materias'])}\n")

    # Determinar historial
    if args.perfil:
        historial = dict(HISTORIALES[args.perfil])
        print(f"  ✔ Perfil de ejemplo cargado: '{args.perfil}' ({len(historial)} materias registradas)")
    elif args.interactivo:
        historial = ingresar_historial_interactivo(plan)
        print(f"\n  ✔ Historial cargado: {len(historial)} materias registradas.")
    else:
        historial = {}
        print("  ℹ️  Sin historial inicial. Usá --perfil o --interactivo para cargar datos.")
        print("  ℹ️  O consultá /ayuda para ver los comandos.\n")

    loop_principal(agente, historial)


if __name__ == "__main__":
    main()
