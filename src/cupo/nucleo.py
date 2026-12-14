"""Regla de negocio única del asistente.

Todas las entradas (consola, CSV, pruebas) pasan por Asistente.procesar().
La decisión es determinista: no depende de ninguna respuesta generativa.
"""
from dataclasses import dataclass, field

CAPACIDAD = 24
RESERVAS_PREVIAS = 23  # dato consolidado; se simula el único cupo restante


@dataclass(frozen=True)
class Evento:
    id: str
    alias: str
    accion: str  # CONSULTAR | RESERVAR | CANCELAR

    @staticmethod
    def desde_linea(linea: str) -> "Evento":
        """Interpreta «ID,ALIAS,ACCION». Es la capa de interpretación,
        separada de la actualización de reservas."""
        partes = [p.strip() for p in linea.split(",")]
        if len(partes) != 3:
            raise ValueError("Formato esperado: ID,ALIAS,ACCION")
        return Evento(partes[0], partes[1].upper(), partes[2].upper())


@dataclass
class Registro:
    id: str
    alias: str
    accion: str
    resultado: str
    saldo: int
    reenvio: bool = False


@dataclass
class Asistente:
    capacidad: int = CAPACIDAD
    previas: int = RESERVAS_PREVIAS
    confirmados: list = field(default_factory=list)  # alias nuevos confirmados
    espera: list = field(default_factory=list)       # alias en orden de llegada
    vistos: dict = field(default_factory=dict)       # id -> (evento, registro original)
    historial: list = field(default_factory=list)
    _promocion: object = None

    def reiniciar(self) -> None:
        self.confirmados.clear()
        self.espera.clear()
        self.vistos.clear()
        self.historial.clear()
        self._promocion = None

    @property
    def saldo(self) -> int:
        return self.capacidad - self.previas - len(self.confirmados)

    def estado(self, alias: str) -> str:
        if alias in self.confirmados:
            return "CONFIRMADO"
        if alias in self.espera:
            return f"EN ESPERA (posición {self.espera.index(alias) + 1})"
        return "SIN RESERVA"

    # ---- única puerta de entrada de la regla -------------------------
    def procesar(self, ev: Evento) -> Registro:
        previo = self.vistos.get(ev.id)
        if previo is not None:
            ev0, reg0 = previo
            if ev0 == ev:  # reenvío exacto: misma respuesta, sin efectos
                reg = Registro(ev.id, ev.alias, ev.accion, reg0.resultado,
                               self.saldo, reenvio=True)
                self.historial.append(reg)
                return reg
            reg = Registro(ev.id, ev.alias, ev.accion,
                           "RECHAZADO: ID ya usado con otro contenido",
                           self.saldo)
            self.historial.append(reg)
            return reg

        if ev.accion == "CONSULTAR":
            resultado = self._consultar(ev.alias)
        elif ev.accion == "RESERVAR":
            resultado = self._reservar(ev.alias)
        elif ev.accion == "CANCELAR":
            resultado = self._cancelar(ev)
        else:
            resultado = f"RECHAZADO: acción desconocida «{ev.accion}»"

        reg = Registro(ev.id, ev.alias, ev.accion, resultado, self.saldo)
        if not resultado.startswith("RECHAZADO"):
            self.vistos[ev.id] = (ev, reg)
        self.historial.append(reg)
        if self._promocion is not None:  # la promoción va después de la cancelación
            self.historial.append(self._promocion)
            self._promocion = None
        return reg

    def _consultar(self, alias: str) -> str:
        # Consultar nunca aparta cupo.
        base = f"DISPONIBLES: {self.saldo}"
        return base if not alias else f"{base}; {alias}: {self.estado(alias)}"

    def _reservar(self, alias: str) -> str:
        if not alias:
            return "RECHAZADO: alias vacío"
        if alias in self.confirmados or alias in self.espera:
            return f"YA REGISTRADO: {self.estado(alias)}"
        if self.saldo > 0:
            self.confirmados.append(alias)
            return "CONFIRMADO"
        self.espera.append(alias)
        return f"EN ESPERA (posición {len(self.espera)})"

    def _cancelar(self, ev: Evento) -> str:
        alias = ev.alias
        if not alias:
            return "RECHAZADO: alias vacío"
        if alias not in self.confirmados:
            # Sin confirmación no se puede cancelar; conserva su estado
            # (incluida la posición en espera).
            return f"NO CANCELADO: {self.estado(alias)}"
        self.confirmados.remove(alias)
        if not self.espera:
            return "CANCELADO: cupo libre"
        promovido = self.espera.pop(0)
        self.confirmados.append(promovido)
        # La promoción queda como registro propio y trazable.
        self._promocion = Registro(f"{ev.id}+P", promovido, "PROMOCION",
                                   f"CONFIRMADO por cancelación de {alias}",
                                   self.saldo)
        return f"CANCELADO: cupo asignado a {promovido}"

    def texto_historial(self) -> str:
        filas = ["ID   | ALIAS | ACCION    | RESULTADO | SALDO"]
        for r in self.historial:
            marca = " [REENVÍO]" if r.reenvio else ""
            filas.append(f"{r.id} | {r.alias or '(vacío)'} | {r.accion} | "
                         f"{r.resultado}{marca} | {r.saldo}")
        return "\n".join(filas)
