from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass(frozen=True)
class Evento:
    timestamp: datetime
    tipo: str
    detalle: str

def now_evento(tipo: str, detalle: str) -> Evento:
    return Evento(timestamp=datetime.now(timezone.utc), tipo=tipo, detalle=detalle)


