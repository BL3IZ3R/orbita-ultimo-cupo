# Bitácora de ingeniería — El último cupo (ADSO 3602985)

## Fase 1 · Diagnóstico
**Hechos observados (registro):** (1) E01 A17 consulta a las 18:00:00.100. (2) B08 reserva en E02 (.250) y A17 en E03 (.251). (3) E02 se reenvía a las .260. (4) El bot envió «¡Confirmado!» a B08 (.400) y a A17 (.410), con 1 sola silla libre.
**Hipótesis (no demostradas):** H1: el bot no verificaba el cupo de forma atómica antes de confirmar a A17. H2: el bot trató la consulta E01 como una reserva. H3: el reenvío de E02 pudo consumir un cupo. **Datos para comprobarlas:** contador de cupos del bot por evento, su log interno de decisiones y si E02 y su reenvío se procesaron como eventos distintos. El registro no demuestra la causa.
**Conflicto:** Comercial (guardar cupo 5 min al consultar) vs. Operaciones (solo cuenta la reserva explícita, orden de recepción, fila si se llena). Se aplica Operaciones (política aprobada).
**¿Quién merece el último cupo?** B08: su reserva E02 (.250) llegó antes que E03 de A17 (.251). A17 queda en espera, posición 1. E01 fue solo consulta y no aparta cupo. El reenvío de E02 conserva la respuesta original sin efectos.
**Repositorio:** `BL3IZ3R/orbita-ultimo-cupo` (privado).

## Fase 2 · Método, iteraciones, preguntas y requisitos
**Método:** Scrum ligero / Kanban con dos iteraciones cortas. It.1 (85 min, estudiante, evidencia: commit v1 + pruebas P1–P4): núcleo, historial y consola. It.2 (30 min, estudiante, evidencia: commit v1.1 + P5–P6): cancelación y promoción. Justificación: el alcance es pequeño y el cambio de Operaciones llega tarde; entregas cortas permiten absorberlo.
**Preguntas al cliente:** (1) ¿Un ID repetido con distinto contenido se rechaza? → Se deduce del contrato: cada ID es una única solicitud; se rechaza. Supuesto S1 pendiente de confirmar. (2) ¿Un alias en espera que consulta pierde su lugar? → No; consultar no cambia estado (contrato).
| ID | Criterio (Dado / Cuando / Entonces) | Prueba |
|---|---|---|
| RF01 | Dado 1 cupo, cuando se consulta, entonces muestra disponibilidad sin apartar; reservar con alias vacío se rechaza | P1, P4 |
| RF02 | Dado 1 cupo, cuando B08 y luego A17 reservan, entonces B08 confirma y A17 queda en espera (pos. 1) sin repetir alias | P2 |
| RF03 | Dado un evento ya procesado, cuando llega igual (mismo ID y contenido), entonces devuelve la respuesta original sin efectos; con ID nuevo del mismo alias devuelve su estado sin duplicar | P2, P3 |
| RF04 | Dado cualquier evento, cuando se procesa, entonces el historial muestra ID, alias, acción, resultado, saldo y marca los reenvíos | P2 |
| RNF01 | Reconstruibilidad: 100 % de eventos con registro completo; verificación: revisión del historial en pruebas | test_RNF01 |
| RNF02 | Respuesta < 50 ms por evento (medido: ≈0,005 ms en 1000 eventos); verificación: prueba automatizada | test_RNF02 |
| RF05 | Dado un confirmado, cuando cancela, entonces se promueve al primero en espera (registrado) o el cupo queda libre; un no confirmado no cancela y conserva estado; el reenvío no promueve | P5, P6 |

## Fase 3 · Modelos (docs/proceso.png, docs/clases.png)
**Trazabilidad:** RF03 → compuerta «¿ID ya procesado? / ¿Mismo contenido?» → `Asistente.procesar()` + diccionario `vistos` → test P2. **Responsable de confirmar:** la clase `Asistente`. **Verificación con E02/E03:** E02 consume el único cupo (saldo 1→0); en E03 la compuerta «¿Cupo > 0?» es No, y A17 va a espera. Lo que impide dos confirmaciones: una sola regla secuencial que comprueba el saldo antes de confirmar. **Invariantes:** (1) saldo ≥ 0, es decir, nunca hay más confirmados que sillas. (2) Un alias no está a la vez confirmado y en espera, ni repetido.

## Fase 4 · Prototipo v1
Consola en Python (stdlib, un solo proceso). La interpretación (`Evento.desde_linea`) está separada de la regla (`Asistente.procesar`); toda entrada pasa por ella. Salida de los 4 eventos: `pruebas/historial.txt` (P2). Los datos de 23 reservas previas se asumen consolidados.

## Fase 5 · Cambio de Operaciones
**Impacto:** nueva acción CANCELAR y promoción de la lista de espera. **Cambió:** BPMN (rama CANCELAR), clase `Asistente` (`_cancelar`) y `procesar`. **Debe seguir funcionando:** orden de llegada, no duplicar alias, reenvíos sin efectos y consulta sin apartar. **RF05 prueba:** P5, P6 y test_RF05b.

## Fase 6 · Pruebas
Todas pasan (12/12; ver `pruebas/historial.txt` y `python -m pytest pruebas`). Esperado = observado en P1–P6; ningún fallo que ajustar. Medición RNF01: 100 % de eventos registrados; RNF02: ≈0,005 ms/evento.

## Fase 7 · Entrega
Apoyo de IA: Claude generó código, pruebas y borradores de documentos, revisados por el estudiante. Sin librerías externas (solo pytest para pruebas).
