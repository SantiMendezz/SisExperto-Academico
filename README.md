# Sistema Experto Académico — LSI Plan 2009 · FaCENA UNNE

> Proyecto desarrollado para la asignatura **Inteligencia Artificial** · 2026  
> Dra. Sonia I. Mariño · FaCENA - UNNE

---

## ¿Qué es este proyecto?

Es un **Sistema Experto (SE) basado en reglas** que asesora a alumnos de la *Licenciatura en Sistemas de Información* (Plan 2009, FaCENA-UNNE) sobre su situación académica.

Dado el historial de un alumno (materias aprobadas y regulares), el SE aplica las reglas del plan de estudio mediante **encadenamiento hacia adelante** (*forward chaining*) para determinar:

- Qué materias puede **cursar**.
- En qué materias puede **rendir examen final**.
- Cuánto le falta para el título intermedio **APU** o el título de grado **LSI**.
- Si su historial tiene **inconsistencias** respecto a las correlativas.

---

## Arquitectura del Sistema Experto

El SE implementa los tres componentes clásicos descritos en la bibliografía de la cátedra (Castillo et al., 1996; Mariño, 2019):

```
┌─────────────────────────────────────────────────┐
│              SISTEMA EXPERTO ACADÉMICO          │
│                                                 │
│  ┌──────────────────────┐                       │
│  │  BASE DE CONOCIMIENTO│  plan_lsi.json        │
│  │  (reglas IF-THEN)    │  30 materias          │
│  │                      │  correlativas         │
│  └──────────┬───────────┘                       │
│             │ reglas                            │
│  ┌──────────▼───────────┐                       │
│  │  MOTOR DE INFERENCIA │  reglas.py            │
│  │  (Forward Chaining)  │  Modus Ponens         │
│  │  Emparejar→Selec.    │  5 reglas de dominio  │
│  │  →Ejecutar           │                       │
│  └──────────┬───────────┘                       │
│             │ conclusiones                      │
│  ┌──────────▼───────────┐                       │
│  │  MEMORIA DE TRABAJO  │  historial del alumno │
│  │  (hechos/evidencias) │  materia → estado     │
│  └──────────────────────┘                       │
│                                                 │
│  ┌──────────────────────┐                       │
│  │  AGENTE / INTERFAZ   │  agente.py + main.py  │
│  │  (Subsistema de      │  comandos de texto    │
│  │   Explicación)       │                       │
│  └──────────────────────┘                       │
└─────────────────────────────────────────────────┘
```

### Componentes y archivos

| Componente del SE | Archivo | Descripción |
|---|---|---|
| Base de Conocimiento | `data/plan_lsi.json` | Plan de estudio: 30 materias con sus correlativas (reglas IF-THEN del dominio) |
| Memoria de Trabajo | `src/reglas.py` → `MemoriaDeTrabajo` | Hechos del caso: historial académico del alumno (materia → APROBADA/REGULAR/LIBRE) |
| Motor de Inferencia | `src/reglas.py` → `MotorInferencia` | Aplica encadenamiento hacia adelante sobre la MT usando las reglas de la BC |
| Base de Conocimiento (carga) | `src/reglas.py` → `BaseDeConocimiento` | Carga y expone las reglas desde el JSON |
| Subsistema de Explicación | `src/agente.py` → `AgenteAcademico` | Presenta las conclusiones del motor al usuario |
| Interfaz de Usuario | `src/main.py` | CLI interactiva con comandos |
| Datos de ejemplo | `src/pos_data.py` | Historiales de prueba y utilidades de formato |

---

## Reglas del dominio (Base de Conocimiento)

Las reglas siguen la forma **SI premisa ENTONCES conclusión** (Modus Ponens):

```
Regla 1 — Cursada:
  SI aprobadas(correlativas_cursar.aprobadas)
     ∧ regulares(correlativas_cursar.regulares)
  ENTONCES alumno_puede_cursar(materia)

Regla 2 — Examen Final:
  SI estado(materia) = REGULAR
     ∧ aprobadas(correlativas_rendir.aprobadas)
  ENTONCES alumno_puede_rendir_final(materia)

Regla 3 — APU:
  SI aprobadas(todas_materias_años_1_a_3)
     ∧ ingles_tecnico = APROBADA
  ENTONCES alumno_habilitado_titulo_APU

Regla 4 — LSI:
  SI aprobadas(todas_29_materias)
     ∧ proyecto_final = APROBADO
  ENTONCES alumno_habilitado_titulo_LSI

Regla 5 — Coherencia:
  SI estado(materia) = APROBADA
     ∧ ¬aprobada(alguna_correlativa_requerida)
  ENTONCES inconsistencia_detectada(materia)
```

### Estrategia de inferencia: Encadenamiento hacia Adelante

El Motor de Inferencia recorre **todas las reglas** de la BC y, para cada una, verifica si los antecedentes se satisfacen en la Memoria de Trabajo. Si la premisa es verdadera, la regla se **dispara** y su conclusión se agrega al conjunto de resultados. Este proceso sigue el ciclo clásico:

```
Emparejar reglas → Conjunto de Conflicto → Seleccionar → Ejecutar
```

---

## Estructura del proyecto

```
IA-ACADEMICA/
├── data/
│   └── plan_lsi.json        ← Base de Conocimiento (reglas del dominio)
├── src/
│   ├── reglas.py            ← MemoriaDeTrabajo + BaseDeConocimiento + MotorInferencia
│   ├── agente.py            ← AgenteAcademico (Subsistema de Explicación)
│   └── pos_data.py          ← Historiales de ejemplo y utilidades de formato
├── main.py                  ← Punto de entrada (interfaz CLI)
└── README.md
```

---

## Instalación y uso

**Requisitos:** Python 3.10 o superior (no se requieren dependencias externas).

```bash
# Clonar el repositorio
git clone https://github.com/SantiMendezz/SisExperto-Academico
cd SisExperto-Academico

# Ejecutar con historial vacío
python main.py

# Ejecutar con un perfil de ejemplo
python main.py --perfil primer_anio
python main.py --perfil segundo_anio
python main.py --perfil apu_completo

# Ingresar el historial manualmente (materia por materia)
python main.py --interactivo
```

### Comandos disponibles en la CLI

| Comando | Qué hace |
|---|---|
| `/materias_disponibles` | Aplica Regla 1: materias habilitadas para cursar |
| `/que_puedo_rendir` | Aplica Regla 2: materias habilitadas para examen final |
| `/estado_apu` | Aplica Regla 3: progreso hacia el título de APU |
| `/estado_grado` | Aplica Regla 4: progreso hacia el título de LSI |
| `/validar_historial` | Aplica Regla 5: detecta inconsistencias en el historial |
| `/ver_historial` | Muestra los hechos actuales de la Memoria de Trabajo |
| `/ayuda` | Lista todos los comandos |
| `salir` | Finaliza la sesión |

---

## Ejemplo de sesión

```
> /materias_disponibles

✅ Materias habilitadas para CURSAR:

  [2do Año — Primer Ciclo (APU)]
    → Paradigmas y Lenguajes de Programación  (Cód. 201)
    → Arquitectura y Organización de Computadoras  (Cód. 202)

   [Motor de Inferencia: 2 regla(s) disparada(s)]

> /validar_historial

✅ La Memoria de Trabajo no presenta inconsistencias con la Base de Conocimiento.
```

---

## Base teórica

Este proyecto implementa los conceptos del **Tema 3 — Inteligencia Artificial Simbólica** de la asignatura:

- **SE basado en reglas**: la BC almacena reglas `SI-ENTONCES`; la MT contiene los hechos del caso actual (Giarratano y Riley, 1998).
- **Modus Ponens / Forward Chaining**: el motor analiza de premisa a conclusión; si la premisa es verdadera, la conclusión se incorpora como nuevo hecho (Castillo et al., 1996).
- **Memoria de Trabajo**: objeto-atributo-valor `(materia, estado, APROBADA)` que guía la ejecución de las reglas.
- **Subsistema de Explicación**: el agente expone las reglas disparadas junto con las conclusiones, permitiendo al usuario entender el razonamiento del SE.
- **Control de coherencia**: la Regla 5 detecta hechos contradictorios entre sí o con las reglas de la BC (Castillo et al., 1996).

### Referencias

- Castillo, E.; Gutiérrez, J. M.; Hadi, A. S. (1996). *Sistemas expertos y modelos de redes probabilísticas*. Academia de Ingeniería.
- Mariño, S. I. (2019). *Modelo de gestión de conocimiento como apoyo a la toma de decisiones basado en una tecnología inteligente*. UNNE.
- Russell, S.; Norvig, P. (2008). *Inteligencia Artificial: Un Enfoque Moderno* (2ª ed.). Pearson Education.

---

## Autores

Proyecto desarrollado para la asignatura Inteligencia Artificial · FaCENA UNNE · 2026.
