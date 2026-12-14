# El último cupo · ADSO 3602985

## 1. Reconstruye el incidente

### Hecho observado, hipótesis y dato que pedirías para comprobarla

Lo que veo en el registro: A17 consultó a las 18:00:00.100, B08 pidió reservar en E02 (.250), A17 pidió reservar en E03 (.251), E02 llegó repetido a las .260, y el bot le dijo «¡Confirmado!» a B08 (.400) y también a A17 (.410) cuando solo quedaba una silla.
Lo que supongo, sin poder comprobarlo: que el bot no revisaba el cupo justo antes de confirmar, que pudo tomar la consulta E01 como si fuera una reserva, o que el reenvío de E02 pudo gastar otro cupo.
Para comprobarlo pediría el contador de cupos del bot en cada evento, su log interno de decisiones y saber si E02 y su reenvío se procesaron como dos eventos distintos. El registro solo no me dice cuál fue la causa.
El choque está entre Comercial (guardar el cupo 5 minutos a quien consulta) y Operaciones (solo cuenta la reserva explícita, se atiende por orden de llegada y si se llena se abre fila). Para esta versión sigo la de Operaciones, que es la aprobada.

### ¿Quién merece el último cupo y por qué? Cita los eventos.

Le corresponde a B08. Su reserva (E02, .250) llegó un instante antes que la de A17 (E03, .251). A17 queda de primero en la fila de espera. La consulta E01 no aparta cupo, así que no le da ventaja. Y el reenvío de E02 no cambia nada: se devuelve la misma respuesta de antes.

## 2. Convierte la discusión en requisitos

### Método, dos iteraciones y justificación

Elegí Scrum liviano con dos iteraciones cortas. En la primera (85 min) hago el núcleo, el historial y la consola, y dejo como evidencia el commit de la v1 y las pruebas P1 a P4. En la segunda (30 min) agrego la cancelación y la promoción, con las pruebas P5 y P6. Lo escogí porque el alcance es pequeño y el cambio de Operaciones llega tarde; con entregas cortas es más fácil absorberlo.

### Dos preguntas, fuentes de respuesta y supuestos

Pregunta 1: si llega un ID repetido pero con otro contenido, ¿se rechaza? Por el contrato, cada ID es una solicitud única, así que lo rechazo; lo dejo como supuesto S1 hasta que el cliente lo confirme. Pregunta 2: si alguien en espera consulta, ¿pierde su puesto? No, porque consultar no cambia el estado de nadie (también sale del contrato).

### RF01–RF04 · Escribe un criterio Dado / Cuando / Entonces y un ID de prueba por requisito

RF01: dado que queda un cupo, cuando alguien consulta, entonces ve la disponibilidad sin apartar nada; y reservar con alias vacío se rechaza. Pruebas P1 y P4.
RF02: dado que queda un cupo, cuando B08 y luego A17 reservan, entonces B08 queda confirmado y A17 en espera, posición 1. Prueba P2.
RF03: dado un evento ya procesado, cuando llega igual (mismo ID y contenido), entonces devuelve la respuesta original sin repetir efectos; y si llega con ID nuevo del mismo alias, devuelve su estado sin duplicarlo. Pruebas P2 y P3.
RF04: dado cualquier evento, cuando se procesa, entonces el historial muestra ID, alias, acción, resultado y saldo, y marca los reenvíos. Prueba P2.

### RNF01–RNF02 · Define métrica, umbral y método de comprobación

RNF01 (reconstruir decisiones): el 100 % de los eventos debe quedar en el historial con todos sus datos; lo compruebo revisando el historial en la prueba test_RNF01. RNF02 (rapidez): cada evento debe responder en menos de 50 ms; lo mido con 1000 eventos en test_RNF02 y dio cerca de 0,005 ms.

## 3. Dibuja la decisión antes de programar

### RF → decisión BPMN → clase y operación → prueba

Tomo RF03 como ejemplo: en el BPMN está en la compuerta «¿ID ya procesado? / ¿Mismo contenido?», en el UML lo implementa la operación procesar() de la clase Asistente (con el diccionario vistos), y lo verifica la prueba P2. El responsable de confirmar es Asistente. Con E02 y E03: E02 se lleva la única silla (el saldo pasa de 1 a 0); en E03 la compuerta «¿Cupo > 0?» da No y A17 va a la espera. Lo que evita dos confirmaciones es que hay una sola regla, que va en orden y mira el saldo antes de confirmar.

### Escribe dos condiciones que nunca deben romperse, incluso ante reenvíos.

1) El saldo nunca puede quedar negativo: jamás hay más confirmados que sillas, ni aunque lleguen mensajes repetidos. 2) Un alias no puede estar a la vez confirmado y en espera, ni repetido en la fila.

## 4. Haz que el asistente rinda cuentas

### Describe el componente que decide y cómo impide una confirmación inventada por el asistente.

Quien decide es Asistente.procesar(), la única puerta de entrada. Primero Evento.desde_linea interpreta el mensaje y luego procesar() aplica la regla. Evita la doble confirmación porque antes de confirmar calcula el saldo (capacidad menos reservas previas menos confirmados) y atiende en orden de llegada. Un reenvío se reconoce por ID y contenido, y se responde lo mismo que la primera vez, sin tocar nada.

### Resultado observado tras E01, E02, E03 y el reenvío de E02

E01 A17 CONSULTAR → DISPONIBLES: 1; A17: SIN RESERVA. E02 B08 RESERVAR → CONFIRMADO (saldo 0). E03 A17 RESERVAR → EN ESPERA (posición 1). E02 B08 RESERVAR → CONFIRMADO [REENVÍO], sin efectos. Está guardado en pruebas/historial.txt (P2).

## 5. Atiende una solicitud de última hora

Una persona confirmada puede cancelar. Si hay fila, asigna inmediatamente el cupo al primer alias en espera y registra la promoción. Si no hay fila, deja el cupo libre. Un alias sin confirmación no puede cancelar y conserva su estado. Un reenvío de la cancelación no puede promover a otra persona. Conserva la respuesta histórica de cada evento y permite consultar el estado actual con un ID nuevo.

### RF05 · Nuevo criterio de aceptación y prueba

RF05: dado un alias confirmado, cuando cancela, entonces el cupo pasa de inmediato al primero de la fila y se registra la promoción; si no hay fila, el cupo queda libre. Quien no está confirmado no puede cancelar y conserva su estado. Si la cancelación llega repetida, no promueve a nadie más. La respuesta histórica de cada evento no cambia y el estado actual se consulta con un ID nuevo. Pruebas: P5, P6 y test_RF05b.

### ¿Qué parte del modelo cambió? ¿Qué regla previa debe seguir funcionando?

Cambió el BPMN (nueva rama CANCELAR), la clase Asistente (el método _cancelar y un ajuste en procesar) y el historial, que ahora registra la promoción. Lo que tiene que seguir funcionando: el orden de llegada, no duplicar alias, que los reenvíos no hagan nada y que consultar no aparte cupo.

## 6. Intenta romper tu solución

- P1 A17 consulta y luego B08 reserva.
- P2 Reproduce los cuatro eventos del incidente.
- P3 B08 reserva dos veces con IDs distintos.
- P4 Intenta reservar con alias vacío y después con A17.
- P5 B08, A17 y C09 reservan en ese orden. B08 cancela. Reenvía la misma cancelación y consulta los tres estados con IDs nuevos.
- P6 B08 reserva y cancela sin fila. C09 intenta cancelar sin reserva. Consulta disponibilidad.

### P1 a P6 · ID, requisito, esperado, observado, veredicto y ruta de evidencia

P1 (RF01): esperaba que la consulta no apartara cupo y que B08 quedara confirmado; salió igual, pasa. P2 (RF02/RF03): B08 CONFIRMADO, A17 EN ESPERA pos. 1 y el reenvío de E02 sin efectos; pasa. P3 (RF03): el segundo ID de B08 devuelve YA REGISTRADO sin duplicar; pasa. P4 (RF01): alias vacío RECHAZADO y luego A17 CONFIRMADO; pasa. P5 (RF05): B08, A17 y C09 reservan, B08 cancela y A17 sube; el reenvío no promueve a nadie y las consultas dan B08 SIN RESERVA, A17 CONFIRMADO y C09 EN ESPERA pos. 1; pasa. P6 (RF05): B08 cancela y el cupo queda libre, C09 no puede cancelar sin reserva y quedan 1 disponible; pasa. Ninguna falló, así que no hubo ajustes. La transcripción está en pruebas/historial.txt.

### Mediciones de RNF01 y RNF02 · Resultado frente al umbral

RNF01: todos los eventos quedaron en el historial con ID, alias, acción, resultado y saldo, o sea 100 %; cumple. RNF02: el umbral era menos de 50 ms y medí cerca de 0,005 ms por evento con 1000 eventos; cumple. Las 12 pruebas de pytest pasan.

## 7. Entrega una versión que otra persona pueda ejecutar

### Herramientas y componentes reutilizados, aporte propio y verificación realizada

Usé Python con la biblioteca estándar (sin servicios externos) y pytest para las pruebas. Para armar el código, las pruebas y los borradores de los documentos me apoyé en Claude (IA de Anthropic); yo los revisé, los corrí y me preparo para explicarlos. La decisión de negocio es una regla fija, no depende de una respuesta generativa. Lo único reutilizado es la biblioteca estándar de Python y pytest.

Repositorio (público): https://github.com/BL3IZ3R/orbita-ultimo-cupo
Último commit: 1a766392cbb7b994c5c08be4fb0f1a0ab6fba674

### Limitación conocida y siguiente mejora

Limitación: no guarda nada al recargar, corre en un solo proceso y las 23 reservas previas se asumen ya consolidadas. Siguiente mejora: una interfaz web (FastAPI) y almacenamiento persistente.
