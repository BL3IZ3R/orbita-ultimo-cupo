"""Pruebas P1-P6, RF01-RF05 y RNF01-RNF02. Ejecutar: python -m pytest pruebas -v"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from cupo.nucleo import Asistente, Evento

def corre(*lineas):
    a = Asistente()
    regs = [a.procesar(Evento.desde_linea(l)) for l in lineas]
    return a, regs

def test_P1_RF01_consultar_no_aparta():
    a, r = corre("E01,A17,CONSULTAR", "E02,B08,RESERVAR")
    assert r[0].saldo == 1 and r[1].resultado == "CONFIRMADO" and a.saldo == 0
    assert a.estado("A17") == "SIN RESERVA"

def test_P2_RF02_RF03_incidente():
    a, r = corre("E01,A17,CONSULTAR", "E02,B08,RESERVAR",
                 "E03,A17,RESERVAR", "E02,B08,RESERVAR")
    assert [x.resultado for x in r][1:] == ["CONFIRMADO", "EN ESPERA (posición 1)", "CONFIRMADO"]
    assert r[3].reenvio and len(a.confirmados) == 1 and a.espera == ["A17"]

def test_P3_RF03_id_nuevo_mismo_alias_no_duplica():
    a, r = corre("E10,B08,RESERVAR", "E11,B08,RESERVAR")
    assert r[1].resultado == "YA REGISTRADO: CONFIRMADO" and a.confirmados == ["B08"]

def test_P4_RF01_alias_vacio_rechazado():
    a, r = corre("E20,,RESERVAR", "E21,A17,RESERVAR")
    assert r[0].resultado == "RECHAZADO: alias vacío"
    assert r[1].resultado == "CONFIRMADO" and a.espera == []

def test_P5_RF05_cancelar_promueve_y_reenvio_no_promueve():
    a, r = corre("E30,B08,RESERVAR", "E31,A17,RESERVAR", "E32,C09,RESERVAR",
                 "E33,B08,CANCELAR", "E33,B08,CANCELAR",
                 "E34,B08,CONSULTAR", "E35,A17,CONSULTAR", "E36,C09,CONSULTAR")
    assert r[3].resultado == "CANCELADO: cupo asignado a A17"
    assert r[4].reenvio and a.confirmados == ["A17"] and a.espera == ["C09"]
    assert "SIN RESERVA" in r[5].resultado and "CONFIRMADO" in r[6].resultado
    assert "posición 1" in r[7].resultado
    assert any(h.accion == "PROMOCION" and h.alias == "A17" for h in a.historial)
    # la respuesta histórica de E31 no cambia
    assert a.vistos["E31"][1].resultado == "EN ESPERA (posición 1)"

def test_P6_RF05_cancelar_sin_fila_y_sin_reserva():
    a, r = corre("E40,B08,RESERVAR", "E41,B08,CANCELAR",
                 "E42,C09,CANCELAR", "E43,,CONSULTAR")
    assert r[1].resultado == "CANCELADO: cupo libre"
    assert r[2].resultado == "NO CANCELADO: SIN RESERVA"
    assert r[3].resultado == "DISPONIBLES: 1"

def test_RF05b_en_espera_no_puede_cancelar_y_conserva_posicion():
    a, r = corre("E50,B08,RESERVAR", "E51,A17,RESERVAR", "E52,A17,CANCELAR")
    assert r[2].resultado == "NO CANCELADO: EN ESPERA (posición 1)" and a.espera == ["A17"]

def test_invariantes_nunca_sobreventa():
    a = Asistente()
    for i, al in enumerate(["B08", "A17", "C09", "B08", "A17"]):
        a.procesar(Evento(f"X{i}", al, "RESERVAR"))
        assert a.saldo >= 0
        assert not set(a.confirmados) & set(a.espera)
        assert len(set(a.confirmados + a.espera)) == len(a.confirmados + a.espera)

def test_id_reusado_con_otro_contenido_rechazado():
    a, r = corre("E60,B08,RESERVAR", "E60,A17,RESERVAR")
    assert r[1].resultado.startswith("RECHAZADO") and a.espera == []

def test_RNF01_trazabilidad_cada_evento_en_historial():
    a, r = corre("E70,B08,RESERVAR", "E71,A17,RESERVAR", "E70,B08,RESERVAR")
    assert len(a.historial) == 3 and all(h.id and h.resultado for h in a.historial)
    assert "[REENVÍO]" in a.texto_historial()

def test_RNF02_tiempo_de_respuesta():
    a = Asistente(); t = time.perf_counter()
    for i in range(1000):
        a.procesar(Evento(f"T{i}", f"U{i}", "CONSULTAR"))
    assert (time.perf_counter() - t) / 1000 < 0.05  # < 50 ms por evento

def test_reinicio_estado_limpio():
    a, _ = corre("E80,B08,RESERVAR"); a.reiniciar()
    assert a.saldo == 1 and a.historial == [] and a.espera == []
