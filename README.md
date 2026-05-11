# Agente Académico LSI — FaCENA UNNE

Agente inteligente basado en reglas para la gestión académica de la carrera
**Licenciatura en Sistemas de Información (LSI)** — Plan de Estudio 2009.

---

## Requisitos

- Python 3.8 o superior
- Sin dependencias externas

---

## Uso

```bash
# Sin historial inicial
python main.py

# Con un perfil de ejemplo precargado
python main.py --perfil <nombre_perfil>

# Ingreso manual materia por materia
python main.py --interactivo
```

---

## Comandos del agente

Una vez iniciado el programa, los comandos disponibles son:

| Comando | Descripción |
|---|---|
| `/materias_disponibles` | Lista las materias habilitadas para cursar según el historial. |
| `/que_puedo_rendir` | Lista las materias en las que se puede rendir examen final. |
| `/estado_apu` | Muestra el progreso hacia el título intermedio (APU). |
| `/estado_grado` | Muestra el progreso hacia el título de grado (LSI). |
| `/ver_historial` | Muestra el historial académico actual agrupado por año. |
| `/validar_historial` | Detecta inconsistencias en el historial (correlativas rotas). |
| `/ayuda` | Muestra el listado de comandos. |
| `salir` | Termina la sesión. |

---

## Perfiles de ejemplo precargados

Se usan con `--perfil <nombre>`. Cada perfil simula el historial de un alumno en distinto punto de la carrera.

### `nuevo` — Sin materias registradas
Historial vacío. Útil para ver qué materias están disponibles desde cero.

> Disponible para cursar: todas las materias de 1er año sin correlativas (101, 102, 105).

---

### `primer_anio` — Finalizando 1er año

| Cód. | Materia | Estado |
|---|---|---|
| 101 | Algoritmos y Estructuras de Datos I | APROBADA |
| 102 | Álgebra | APROBADA |
| 103 | Algoritmos y Estructuras de Datos II | REGULAR |
| 104 | Lógica y Matemática Computacional | REGULAR |
| 105 | Sistemas y Organizaciones | APROBADA |

> Puede cursar: materias de 2do año (201, 202, 203, 206).  
> Puede rendir final: 103 y 104.

---

### `segundo_anio` — Finalizando 2do año

| Cód. | Materia | Estado |
|---|---|---|
| 101 | Algoritmos y Estructuras de Datos I | APROBADA |
| 102 | Álgebra | APROBADA |
| 103 | Algoritmos y Estructuras de Datos II | APROBADA |
| 104 | Lógica y Matemática Computacional | APROBADA |
| 105 | Sistemas y Organizaciones | APROBADA |
| 201 | Paradigmas y Lenguajes de Programación | APROBADA |
| 202 | Arquitectura y Organización de Computadoras | APROBADA |
| 203 | Cálculo Diferencial e Integral | REGULAR |
| 204 | Programación Orientada a Objetos | APROBADA |
| 205 | Sistemas Operativos | REGULAR |
| 206 | Administración y Gestión de Organizaciones | APROBADA |

> Puede cursar: materias de 3er año (301, 302, 303, 304, 305, 306).  
> Puede rendir final: 203 y 205.

---

### `apu_completo` — Primer Ciclo completo (listo para APU)

Todas las materias de 1°, 2° y 3° año aprobadas + Inglés Técnico acreditado.

| Cód. | Materia | Estado |
|---|---|---|
| 101 | Algoritmos y Estructuras de Datos I | APROBADA |
| 102 | Álgebra | APROBADA |
| 103 | Algoritmos y Estructuras de Datos II | APROBADA |
| 104 | Lógica y Matemática Computacional | APROBADA |
| 105 | Sistemas y Organizaciones | APROBADA |
| 201 | Paradigmas y Lenguajes de Programación | APROBADA |
| 202 | Arquitectura y Organización de Computadoras | APROBADA |
| 203 | Cálculo Diferencial e Integral | APROBADA |
| 204 | Programación Orientada a Objetos | APROBADA |
| 205 | Sistemas Operativos | APROBADA |
| 206 | Administración y Gestión de Organizaciones | APROBADA |
| 301 | Taller de Programación I | APROBADA |
| 302 | Base de Datos I | APROBADA |
| 303 | Ingeniería de Software I | APROBADA |
| 304 | Redes y Comunicaciones | APROBADA |
| 305 | Matemática Discreta | APROBADA |
| 306 | Investigación Operativa | APROBADA |
| — | Inglés Técnico Informático | APROBADA |

> Título APU: ✔ Requisitos cumplidos.  
> Puede cursar: materias de 4to año y algunas de 5to (401, 402, 403, 405, 505).

---

## Plan de Estudio 2009 — Materias completas

### Primer Ciclo — Analista Programador Universitario (APU)
> 17 materias + prueba de suficiencia de Inglés Técnico Informático

#### 1er Año

| Cód. | Materia | Corr. Cursar | Corr. Rendir |
|---|---|---|---|
| 101 | Algoritmos y Estructuras de Datos I | — | — |
| 102 | Álgebra | — | — |
| 103 | Algoritmos y Estructuras de Datos II | Regular: 101 | Aprobada: 101 |
| 104 | Lógica y Matemática Computacional | Regular: 102 | Aprobada: 102 |
| 105 | Sistemas y Organizaciones | — | — |

#### 2do Año

| Cód. | Materia | Corr. Cursar | Corr. Rendir |
|---|---|---|---|
| 201 | Paradigmas y Lenguajes de Programación | Regular: 103 | Aprobada: 103 |
| 202 | Arquitectura y Organización de Computadoras | Regular: 104 | Aprobada: 104 |
| 203 | Cálculo Diferencial e Integral | Aprobada: 102 / Regular: 104 | Aprobada: 102, 104 |
| 204 | Programación Orientada a Objetos | Aprobada: 101 / Regular: 103, 201 | Aprobada: 101, 103, 201 |
| 205 | Sistemas Operativos | Aprobada: 101 / Regular: 103, 202 | Aprobada: 101, 103, 202 |
| 206 | Administración y Gestión de Organizaciones | Regular: 105 | Aprobada: 105 |

#### 3er Año

| Cód. | Materia | Corr. Cursar | Corr. Rendir |
|---|---|---|---|
| 301 | Taller de Programación I | Aprobada: 103 / Regular: 201, 204 | Aprobada: 103, 201, 204 |
| 302 | Base de Datos I | Aprobada: 101 / Regular: 204 | Aprobada: 101, 204 |
| 303 | Ingeniería de Software I | Aprobada: 105 / Regular: 204, 206 | Aprobada: 105, 204, 206 |
| 304 | Redes y Comunicaciones | Aprobada: 103 / Regular: 202, 205 | Aprobada: 103, 202, 205 |
| 305 | Matemática Discreta | Aprobada: 102 / Regular: 104, 203 | Aprobada: 102, 104, 203 |
| 306 | Investigación Operativa | Aprobada: 102 / Regular: 203 | Aprobada: 102, 203 |

---

### Segundo Ciclo — Licenciado en Sistemas de Información (LSI)
> 12 materias adicionales + Proyecto Final de Carrera

#### 4to Año

| Cód. | Materia | Corr. Cursar | Corr. Rendir |
|---|---|---|---|
| 401 | Ingeniería de Software II | Aprobada: 303 / Regular: 301, 206 | Aprobada: 303, 301 |
| 402 | Taller de Programación II | Aprobada: 301, 302 / Regular: 303 | Aprobada: 301, 302, 303 |
| 403 | Teoría de la Computación | Aprobada: 202, 305 | Aprobada: 202, 305 |
| 404 | Base de Datos II | Aprobada: 302 / Regular: 401 | Aprobada: 302, 401 |
| 405 | Seguridad Informática | Aprobada: 205, 304 | Aprobada: 205, 304 |
| 406 | Gestión de Proyectos de Software | Aprobada: 303, 306 / Regular: 401 | Aprobada: 303, 306, 401 |

#### 5to Año

| Cód. | Materia | Corr. Cursar | Corr. Rendir |
|---|---|---|---|
| 502 | Auditoría de Sistemas | Aprobada: 401, 405 | Aprobada: 401, 405 |
| 503 | Inteligencia Artificial | Aprobada: 305, 403 | Aprobada: 305, 403 |
| 504 | Sistemas de Soporte a la Decisión | Aprobada: 404, 406 | Aprobada: 404, 406 |
| 505 | Legislación y Ética en Informática | Aprobada: 303 | Aprobada: 303 |
| 506 | Administración de Recursos Informáticos | Aprobada: 205, 406 | Aprobada: 205, 406 |
| 507 | Seminario de Actualización Profesional | Aprobada: 401, 403 | Aprobada: 401, 403 |
| 501 | Proyecto Final de Carrera | Regular: 401, 404, 405 | Todas las materias aprobadas |

---

## Estructura del proyecto

```
chat_bot_lsi/
├── main.py              # Punto de entrada (CLI interactiva)
├── data/
│   └── plan_lsi.json    # Base de conocimiento (Plan 2009)
└── src/
    ├── agente.py        # Agente: procesa comandos y genera respuestas
    ├── reglas.py        # Motor de inferencia (encadenamiento hacia adelante)
    └── pos_data.py      # Historiales de ejemplo y utilidades de presentación
```

---

## Reglas del dominio

| Regla | Descripción |
|---|---|
| **Cursada** | Para cursar X: correlativas en estado APROBADA o REGULAR según el plan. |
| **Examen Final** | Para rendir X: la materia debe estar REGULAR y sus correlativas de examen APROBADAS. |
| **APU** | 17 materias de 1°, 2° y 3° año aprobadas + Inglés Técnico acreditado. |
| **LSI** | 29 materias aprobadas + defensa del Proyecto Final de Carrera (501). |
| **Proyecto Final** | Para rendir: todas las demás materias del plan deben estar APROBADAS. |
