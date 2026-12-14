# orbita-ultimo-cupo
Asistente de reservas del taller de IA de Órbita (reto SENA ADSO 3602985). Decide quién obtiene el último cupo, con historial que permite reconstruir cada decisión.

**Requisitos:** Python 3.10+ (sin servicios externos). Pruebas: `pip install pytest`.
**Inicio (consola):** `cd src && python -m cupo` — comandos: `ID,ALIAS,ACCION` (CONSULTAR, RESERVAR, CANCELAR), `estado ALIAS`, `historial`, `reiniciar`, `salir`.
**Reproducir el incidente:** `cd src && python -m cupo ../pruebas/eventos_incidente.csv`
**Reinicio:** comando `reiniciar`. **Pruebas:** `python -m pytest pruebas -v`

Ejemplo: `E02,B08,RESERVAR` → CONFIRMADO; `E03,A17,RESERVAR` → EN ESPERA (posición 1).

**Limitaciones:** sin persistencia al recargar, un solo proceso, 23 reservas previas asumidas, sin interfaz web.
**Apoyo de IA:** Claude (Anthropic) apoyó código, pruebas y borradores; la decisión de negocio es determinista, no generativa.
**Componentes reutilizados:** biblioteca estándar de Python y pytest.
**Estructura:** `src/` código · `docs/` bitacora.md, proceso.png, clases.png · `pruebas/` historial.txt y pruebas.
