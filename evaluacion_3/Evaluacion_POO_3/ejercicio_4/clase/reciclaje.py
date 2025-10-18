from dataclasses import dataclass
from datetime import datetime, timezone, timedelta, date
from typing import List
import uuid
from evento import Evento, now_evento

class EstrategiaPeso:
    RECHAZO = "rechazo"
    PARTICION = "particion"  # partición automática

SYSTEM_STRATEGY = EstrategiaPeso.PARTICION  # decisión del sistema (una sola estrategia para todo)

@dataclass
class Suscriptor:
    id_suscriptor: str
    direccion: str
    saldo_puntos: int = 0
    estado: str = "habilitado"
    _historial_eventos: List[Evento] = None

    def __post_init__(self):
        if self._historial_eventos is None:
            self._historial_eventos=[]
    @property
    def historial_eventos(self): return list(self._historial_eventos)
    def acreditar_puntos(self, puntos:int, detalle:str):
        self.saldo_puntos += puntos
        self._historial_eventos.append(now_evento("puntos_acreditados", f"{puntos}: {detalle}"))

class Retiro:
    def __init__(self, suscriptor: Suscriptor, material, kg: float, fecha: datetime, id_retiro: str=None):
        if kg <= 0: raise ValueError("kg debe ser > 0")
        if suscriptor is None: raise ValueError("suscriptor requerido")
        self.id_retiro = id_retiro or str(uuid.uuid4())
        self.suscriptor = suscriptor
        self.material = material
        self.kg = kg
        self.fecha = fecha
        self.estado = "registrado"
        self._historial_eventos=[]
        self._puntos_calculados = None

    @property
    def historial_eventos(self): return list(self._historial_eventos)
    @property
    def puntos_calculados(self): return self._puntos_calculados

    def registrar_evento(self, tipo, detalle):
        self._historial_eventos.append(now_evento(tipo, detalle))

    def validar(self):
        if self.estado != "registrado":
            raise ValueError("solo se puede validar desde registrado")
        if self.suscriptor.estado != "habilitado":
            raise ValueError("suscriptor no habilitado")
        maxkg = self.material.max_kg_por_bolsa()
        if self.kg > maxkg:
            if SYSTEM_STRATEGY == EstrategiaPeso.RECHAZO:
                self.estado = "rechazado"
                self.registrar_evento("rechazado", f"excede max kg {maxkg}")
                return False
            else:
                # particionar en sub-retiros: realizamos partición automática y validamos parcial/varios
                partes = int(self.kg // maxkg)
                restante = round(self.kg - partes*maxkg,3)
                puntos_total = 0
                # crear sub-retiros conceptuales (no persistidos) y sumar puntos
                for _ in range(partes):
                    pts = self.material.puntos(maxkg)
                    puntos_total += pts
                if restante > 0:
                    puntos_total += self.material.puntos(restante)
                self._puntos_calculados = int(round(puntos_total))
                self.suscriptor.acreditar_puntos(self._puntos_calculados, f"retiro {self.id_retiro} particionado")
                self.estado = "validado"
                self.registrar_evento("validado", f"particionado; puntos={self._puntos_calculados}")
                return True
        else:
            puntos = int(round(self.material.puntos(self.kg)))
            self._puntos_calculados = puntos
            self.suscriptor.acreditar_puntos(puntos, f"retiro {self.id_retiro}")
            self.estado = "validado"
            self.registrar_evento("validado", f"puntos={puntos}")
            return True

    def rechazar(self, motivo):
        if self.estado != "registrado":
            raise ValueError("solo se puede rechazar desde registrado")
        self.estado = "rechazado"
        self.registrar_evento("rechazado", motivo)
