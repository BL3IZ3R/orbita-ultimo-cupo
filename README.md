<div align="center">

# 🪑 El último cupo

**Asistente de reservas que decide quién obtiene la última silla, y puede demostrarlo.**

Órbita / Lab · SENA ADSO ficha 3602985 · Laboratorio de ingeniería, Caso 01

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Pruebas](https://img.shields.io/badge/pruebas-12%20de%2012-2ea44f) ![Dependencias](https://img.shields.io/badge/dependencias-0-lightgrey)

</div>

---

## 📌 El problema

Un taller de IA tiene **24 sillas** y **23 reservas confirmadas**. Dos personas (A17 y B08) piden la última silla casi al mismo tiempo y el bot anterior le confirmó a las dos. Este proyecto reconstruye el incidente y entrega un asistente que **explica cada decisión** y deja un **historial para reconstruir lo ocurrido**.

**Política aplicada (Operaciones):** solo cuenta la reserva explícita, se atiende por orden de recepción y, si se llena, se abre una fila de espera. Consultar no aparta cupo.

## ⚖️ Qué decide el asistente

| Evento | Resultado |
|---|---|
| `E01,A17,CONSULTAR` | Muestra 1 cupo disponible y **no lo aparta** |
| `E02,B08,RESERVAR` | **CONFIRMADO** (llegó primero) |
| `E03,A17,RESERVAR` | **EN ESPERA**, posición 1 |
| `E02,B08,RESERVAR` (reenvío) | Misma respuesta de antes, **sin repetir efectos** |

## 🚀 Cómo ejecutarlo

Solo necesitas **Python 3.10+**, sin servicios externos.

```bash
git clone https://github.com/BL3IZ3R/orbita-ultimo-cupo.git
cd orbita-ultimo-cupo/src

# Reproducir el incidente del registro
python -m cupo ../pruebas/eventos_incidente.csv

# Modo interactivo
python -m cupo
```

Comandos del modo interactivo: `ID,ALIAS,ACCION` (CONSULTAR, RESERVAR, CANCELAR) · `estado ALIAS` · `historial` · `reiniciar` (vuelve al estado inicial) · `salir`.

**Ejemplo de salida**

```text
E01 A17 CONSULTAR -> DISPONIBLES: 1; A17: SIN RESERVA
E02 B08 RESERVAR -> CONFIRMADO
E03 A17 RESERVAR -> EN ESPERA (posición 1)
E02 B08 RESERVAR -> CONFIRMADO [REENVÍO]
```

**Pruebas** (requiere `pip install pytest`):

```bash
python -m pytest pruebas -v
```

## 🧩 Reglas del negocio

- **Consultar** muestra la disponibilidad y el estado del alias, sin apartar cupo.
- **Reservar** exige un alias no vacío. Con cupo confirma; sin cupo agrega al final de la fila, sin repetir alias.
- **Cancelar** (cambio de Operaciones): si hay fila, el cupo pasa de inmediato al primero en espera y queda registrado; si no, queda libre. Quien no está confirmado no puede cancelar y conserva su estado.
- **Reenvíos:** un evento con el mismo ID y contenido devuelve su respuesta original sin efectos. Un ID nuevo del mismo alias devuelve su estado actual sin duplicarlo.
- **Historial:** cada evento queda con ID, alias, acción, resultado y saldo, y los reenvíos se distinguen.

**Invariantes que nunca se rompen:** el saldo no es negativo, y un alias no está a la vez confirmado y en espera ni repetido.

## 🗺️ Modelos

**Proceso de reserva y cancelación (BPMN)**

![BPMN](docs/proceso.png)

**Diagrama de clases (UML)**

![UML](docs/clases.png)

## 🗂️ Estructura

```text
src/cupo/        nucleo.py (regla única), consola.py (consola y CSV)
docs/            bitacora.md, proceso.png, clases.png
pruebas/         test_asistente.py, historial.txt (P1 a P6), eventos_incidente.csv
```

La **interpretación** del mensaje (`Evento.desde_linea`) está separada de la **regla** (`Asistente.procesar`), y toda entrada pasa por la misma regla. La decisión es determinista: no depende de ninguna respuesta generativa.

## 📖 Bitácora

El diagnóstico, los requisitos (RF01 a RF05, RNF01 y RNF02), la trazabilidad y los resultados de las pruebas están en [`docs/bitacora.md`](docs/bitacora.md). La evidencia de las pruebas P1 a P6 está en [`pruebas/historial.txt`](pruebas/historial.txt).

## ⚠️ Limitaciones

Sin persistencia al recargar, un solo proceso local, las 23 reservas previas se asumen consolidadas y no tiene interfaz web.

## 🤝 Apoyo de IA y componentes reutilizados

Usé Claude (Anthropic) como apoyo para el código, las pruebas y los borradores de los documentos; los revisé y los ejecuté yo. Solo reutilicé la biblioteca estándar de Python y pytest.

---

<div align="center">Ejercicio académico de recuperación y valoración de saberes · Caso ficticio</div>
