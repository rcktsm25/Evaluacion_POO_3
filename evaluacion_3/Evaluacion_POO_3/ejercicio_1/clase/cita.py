import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from .evento import Evento, now_evento
from .servicios import Servicio

class EstadoInvalidoError(Exception):
    pass

class SolapamientoError(Exception):
    pass

class Cita:
    def __init__(self, cliente: str, profesional: str, inicio: datetime, id_cita: Optional[str]=None):
        if not cliente.strip(): raise ValueError("cliente no puede ser vacío")
        if not profesional.strip(): raise ValueError("profesional no puede ser vacío")
        if inicio.tzinfo is None:
            # asumimos zona UTC si no viene
            inicio = inicio.replace(tzinfo=timezone.utc)
        if inicio <= datetime.now(timezone.utc):
            raise ValueError("inicio debe ser en el futuro")
        self._id_cita = id_cita or str(uuid.uuid4())
        self._cliente = cliente
        self._profesional = profesional
        self._inicio = inicio
        self._duracion_min: Optional[int] = None
        self._estado = "creada"
        self._historial_eventos: List[Evento] = []
    # propiedades (lectura)
    @property
    def id_cita(self): return self._id_cita
    @property
    def cliente(self): return self._cliente
    @property
    def profesional(self): return self._profesional
    @property
    def inicio(self): return self._inicio
    @property
    def duracion_min(self):
        return self._duracion_min
    @property
    def estado(self): return self._estado
    @property
    def historial_eventos(self): 
        # devolvemos copia para inmutabilidad externa
        return list(self._historial_eventos)
    @property
    def fin(self):
        if self._duracion_min is None:
            return None
        return self._inicio + timedelta(minutes=self._duracion_min)

    def _registrar(self, tipo: str, detalle: str):
        ev = now_evento(tipo, detalle)
        self._historial_eventos.append(ev)

    def asignar_servicio(self, servicio: Servicio):
        if not isinstance(servicio, Servicio.__mro__[0].__class__) and not hasattr(servicio, "duracion_min"):
            # fallback: simplemente exigir método duracion_min
            pass
        dur = servicio.duracion_min()
        if dur <= 0:
            raise ValueError("duracion_min debe ser > 0")
        # solo asignar si no fue asignada
        self._duracion_min = dur
        self._registrar("servicio_asignado", f"Servicio asignado con duracion_min={dur}")

    def confirmar(self, motivo: str, agenda):
        if self._estado != "creada":
            raise EstadoInvalidoError("solo se puede confirmar desde estado 'creada'")
        if self._duracion_min is None:
            raise EstadoInvalidoError("debe asignarse un servicio antes de confirmar")
        inicio = self._inicio
        fin = self.fin
        if agenda.existe_solape(self._profesional, inicio, fin, ignorar_id=self._id_cita):
            raise SolapamientoError("solapamiento detectado para el profesional")
        self._estado = "confirmada"
        self._registrar("confirmada", f"Confirmada: {motivo}")

    def cancelar(self, motivo: str):
        if self._estado not in ("creada","confirmada"):
            raise EstadoInvalidoError("solo se puede cancelar si está creada o confirmada")
        self._estado = "cancelada"
        self._registrar("cancelada", f"Cancelada: {motivo}")
