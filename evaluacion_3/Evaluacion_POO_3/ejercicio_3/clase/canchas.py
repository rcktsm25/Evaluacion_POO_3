from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List
from evento import Evento, now_evento
import uuid

@dataclass
class MantencionIntervalo:
    inicio: datetime
    fin: datetime

class CalendarioCancha:
    def __init__(self):
        self.mantencion: List[MantencionIntervalo] = []

    def agregar(self, inicio: datetime, fin: datetime):
        if inicio >= fin:
            raise ValueError("inicio debe ser < fin")
        for m in self.mantencion:
            if (inicio < m.fin) and (m.inicio < fin):
                raise ValueError("solapamiento con mantencion existente")
        self.mantencion.append(MantencionIntervalo(inicio, fin))

    def intersecta(self, inicio: datetime, fin: datetime) -> bool:
        for m in self.mantencion:
            if (inicio < m.fin) and (m.inicio < fin):
                return True
        return False

class Cancha:
    def __init__(self, id_cancha: str, nombre: str):
        self.id_cancha = id_cancha
        self.nombre = nombre
        self.calendario = CalendarioCancha()
        self._historial_eventos: List[Evento] = []

    @property
    def historial_eventos(self):
        return list(self._historial_eventos)

    def bloquear_mantencion(self,inicio,fin):
        self.calendario.agregar(inicio,fin)
        self._historial_eventos.append(now_evento("mantencion_agregada", f"{inicio} - {fin}"))

@dataclass
class DesgloseTramo:
    desde: datetime
    hasta: datetime
    tipo_tarifa: str
    minutos: int
    valor_hora: float
    subtotal: float

class Reserva:
    def __init__(self, cancha: Cancha, cliente: str, inicio: datetime, fin: datetime, id_reserva: str=None):
        if not cliente.strip(): raise ValueError("cliente no puede ser vacío")
        if inicio >= fin: raise ValueError("inicio < fin requerido")
        self.id_reserva = id_reserva or str(uuid.uuid4())
        self.cancha = cancha
        self.cliente = cliente
        self.inicio = inicio
        self.fin = fin
        self.estado = "creada"
        self._importe = None
        self._desglose = []
        self._historial_eventos: List[Evento] = []

    @property
    def importe(self): return self._importe
    @property
    def desglose_tarifa(self): return list(self._desglose)
    @property
    def historial_eventos(self): return list(self._historial_eventos)

    def cotizar(self, tarifa):
        total, desglose = tarifa.calcular_importe(self.inicio, self.fin)
        self._importe = round(total + 1e-9,2)
        self._desglose = desglose
        self._historial_eventos.append(now_evento("cotizada", f"importe={self._importe}"))
    def confirmar(self, motivo, agenda_reservas):
        if self.estado != "creada" and self.estado != "cotizada":
            raise ValueError("estado inválido para confirmar")
        # verificar mantencion
        if self.cancha.calendario.intersecta(self.inicio, self.fin):
            raise ValueError("intersecta con mantención")
        # verificar solape con otras reservas no canceladas
        if agenda_reservas.existe_solape(self.cancha.id_cancha, self.inicio, self.fin, ignorar_id=self.id_reserva):
            raise ValueError("solapamiento con otra reserva")
        self.estado = "confirmada"
        self._historial_eventos.append(now_evento("confirmada", motivo))
    def cancelar(self, motivo, politica_cancelacion, horas_previas):
        if self.estado not in ("creada","confirmada","cotizada"):
            raise ValueError("estado inválido para cancelar")
        importe = self._importe or 0.0
        penalizacion, motivo_pen = politica_cancelacion.penalizacion(horas_previas, importe)
        self.estado = "cancelada"
        detalle = f"{motivo}; penalizacion={penalizacion} motivo_pen={motivo_pen}"
        self._historial_eventos.append(now_evento("cancelada", detalle))
        return penalizacion
    def marcar_no_show(self, motivo, politica_cancelacion=None):
        if self.estado != "confirmada":
            raise ValueError("solo se puede marcar no_show si estaba confirmada")
        self.estado = "no_show"
        monto = 0.0
        if politica_cancelacion:
            monto,_ = politica_cancelacion.penalizacion(0, self._importe or 0.0)
        self._historial_eventos.append(now_evento("no_show", f"{motivo}; penalizacion={monto}"))
        return monto

class AgendaReservas:
    def __init__(self):
        self._reservas: List[Reserva] = []
    def agregar(self, reserva: Reserva):
        if any(r.id_reserva == reserva.id_reserva for r in self._reservas):
            raise ValueError("id_reserva duplicado")
        # comprobar solape y mantencion
        if reserva.cancha.calendario.intersecta(reserva.inicio,reserva.fin):
            raise ValueError("reserva intersecta mantencion")
        if self.existe_solape(reserva.cancha.id_cancha, reserva.inicio, reserva.fin):
            raise ValueError("solapamiento con otra reserva")
        self._reservas.append(reserva)
    def existe_solape(self, id_cancha, inicio, fin, ignorar_id=None):
        for r in self._reservas:
            if r.id_reserva == ignorar_id: continue
            if r.cancha.id_cancha != id_cancha: continue
            if r.estado == "cancelada": continue
            if (inicio < r.fin) and (r.inicio < fin):
                return True
        return False
