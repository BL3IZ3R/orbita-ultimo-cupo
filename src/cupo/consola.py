"""Consola interactiva y reproductor de CSV. Sin servicios externos.

Uso:
  python -m cupo.consola                 # modo interactivo
  python -m cupo.consola eventos.csv     # reproduce un CSV
"""
import sys
from .nucleo import Asistente, Evento


def reproducir(lineas, asistente=None):
    a = asistente or Asistente()
    for ln in lineas:
        ln = ln.strip()
        if not ln or ln.upper().startswith("ID,"):
            continue
        r = a.procesar(Evento.desde_linea(ln))
        print(f"{r.id} {r.alias or '(vacío)'} {r.accion} -> {r.resultado}" + (" [REENVÍO]" if r.reenvio else ""))
    return a


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    a = Asistente()
    if argv:
        with open(argv[0], encoding="utf-8") as f:
            reproducir(f, a)
        print(a.texto_historial())
        return
    print("Comandos: ID,ALIAS,ACCION | estado ALIAS | historial | reiniciar | salir")
    while True:
        try:
            entrada = input("> ").strip()
        except EOFError:
            break
        if entrada == "salir":
            break
        if entrada == "reiniciar":
            a.reiniciar(); print("Estado inicial restaurado."); continue
        if entrada == "historial":
            print(a.texto_historial()); continue
        if entrada.startswith("estado "):
            print(a.estado(entrada[7:].strip().upper())); continue
        try:
            r = a.procesar(Evento.desde_linea(entrada))
            print(f"{r.resultado}" + (" [REENVÍO]" if r.reenvio else ""))
        except ValueError as e:
            print(f"Entrada no válida: {e}")


if __name__ == "__main__":
    main()
