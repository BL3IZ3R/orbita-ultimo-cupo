"""Ejecuta P1-P6 desde estado limpio y escribe pruebas/historial.txt."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from cupo.nucleo import Asistente, Evento

PRUEBAS = {
 "P1": ["E01,A17,CONSULTAR", "E02,B08,RESERVAR"],
 "P2": ["E01,A17,CONSULTAR", "E02,B08,RESERVAR", "E03,A17,RESERVAR", "E02,B08,RESERVAR"],
 "P3": ["E10,B08,RESERVAR", "E11,B08,RESERVAR"],
 "P4": ["E20,,RESERVAR", "E21,A17,RESERVAR"],
 "P5": ["E30,B08,RESERVAR", "E31,A17,RESERVAR", "E32,C09,RESERVAR", "E33,B08,CANCELAR",
        "E33,B08,CANCELAR", "E34,B08,CONSULTAR", "E35,A17,CONSULTAR", "E36,C09,CONSULTAR"],
 "P6": ["E40,B08,RESERVAR", "E41,B08,CANCELAR", "E42,C09,CANCELAR", "E43,,CONSULTAR"],
}
out = []
for nombre, lineas in PRUEBAS.items():
    a = Asistente()
    out.append(f"=== {nombre} (estado inicial: 23 reservas previas, 1 cupo libre) ===")
    for i, l in enumerate(lineas):
        a.procesar(Evento.desde_linea(l))
    out.append(a.texto_historial())
    out.append(f"Estado final: confirmados nuevos={a.confirmados} espera={a.espera} saldo={a.saldo}\n")
ruta = os.path.join(os.path.dirname(__file__), "historial.txt")
open(ruta, "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
