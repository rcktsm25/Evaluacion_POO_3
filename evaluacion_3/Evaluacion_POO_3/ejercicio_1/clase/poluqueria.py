from abc import ABC, abstractmethod

class Servicio(ABC):
    @abstractmethod
    def duracion_min(self) -> int:
        """Devuelve duración mínima en minutos (>0)"""
        raise NotImplementedError

class CorteCabello(Servicio):
    def duracion_min(self) -> int:
        return 30

class Coloracion(Servicio):
    def duracion_min(self) -> int:
        return 90



from typing import List
from .cita import Cita
from .evento import now_evento
from datetime import datetime

class Agenda:
    def __init__(self):
        self._citas: List[Cita] = []
        self._historial_eventos = []

    @property
    def citas(self):
        return list(self._citas)

    @property
    def historial_eventos(self):
        return list(self._historial_eventos)

    def agregar(self, cita: Cita):
        # unicidad id
        if any(c.id_cita == cita.id_cita for c in self._citas):
            raise ValueError("id_cita ya existe en la Agenda")
        # validar solape (solo con NO canceladas)
        if cita.duracion_min is not None:
            if self.existe_solape(cita.profesional, cita.inicio, cita.fin):
                raise ValueError("solapamiento detectado al agregar")
        self._citas.append(cita)
        ev = now_evento("agregar_cita", f"Se agregó cita {cita.id_cita}")
        self._historial_eventos.append(ev)

    def existe_solape(self, profesional: str, inicio: datetime, fin: datetime, ignorar_id: str=None) -> bool:
        for c in self._citas:
            if c.id_cita == ignorar_id:
                continue
            if c.profesional != profesional:
                continue
            if c.estado == "cancelada":
                continue
            if c.fin is None:
                continue
            # intersección: A_inicio < B_fin and B_inicio < A_fin
            if (inicio < c.fin) and (c.inicio < fin):
                return True
        return False
