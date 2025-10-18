from dataclasses import dataclass
from datetime import time, datetime, date, timedelta
from typing import List, Optional
from collections import defaultdict
from evento import Evento, now_evento

@dataclass
class Colaborador:
    id_colaborador: str
    nombre: str
    horas_semana_max: int
    preferencia: str  # 'manana'|'tarde'|'indistinto'
    no_disponible: List[tuple]  # list of (dia:date, hora_inicio:time, hora_fin:time)
    _historial_eventos: List[Evento] = None

    def __post_init__(self):
        if self._historial_eventos is None:
            self._historial_eventos = []

    @property
    def historial_eventos(self):
        return list(self._historial_eventos)

@dataclass
class Franja:
    dia: date
    hora_inicio: time
    hora_fin: time

    @property
    def duracion_horas(self) -> float:
        dt_start = datetime.combine(self.dia, self.hora_inicio)
        dt_end = datetime.combine(self.dia, self.hora_fin)
        delta = dt_end - dt_start
        return delta.total_seconds() / 3600.0

@dataclass
class TurnoAsignado:
    franja: Franja
    responsable: Colaborador
    marcado_forzado: bool = False
    _historial_eventos: List[Evento] = None

    def __post_init__(self):
        if self._historial_eventos is None:
            self._historial_eventos = []

    @property
    def duracion_horas(self):
        return self.franja.duracion_horas

    @property
    def historial_eventos(self):
        return list(self._historial_eventos)

class PoliticaTurno:
    def asignar(self, semana_inicio, colaboradores: List[Colaborador], franjas: List[Franja]):
        raise NotImplementedError
