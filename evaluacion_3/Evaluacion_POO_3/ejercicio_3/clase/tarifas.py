from datetime import datetime, time, timedelta
from models import DesgloseTramo
from typing import List
import math

# Helpers
def es_fin_de_semana(dt: datetime):
    return dt.weekday() >= 5  # 5=sab,6=dom

class Tarifa:
    def calcular_importe(self, inicio: datetime, fin: datetime):
        raise NotImplementedError

class TarifaBase(Tarifa):
    # valores por hora (ejemplo): diurna 1000, nocturna 1200, fin_de_semana 1500
    def __init__(self, valor_diurna: float, valor_nocturna: float, valor_fin_semana: float):
        self.valor_diurna = valor_diurna
        self.valor_nocturna = valor_nocturna
        self.valor_fin_semana = valor_fin_semana

    def calcular_importe(self, inicio: datetime, fin: datetime):
        if inicio >= fin:
            raise ValueError("intervalo inválido")
        # segmentamos por minutos, iterando minuto a minuto (sencillo y seguro)
        total = 0.0
        desglose = []
        current = inicio
        segmento_start = current
        minutos = 0
        tipo_actual = self._tipo_tramo(current)
        while current < fin:
            next_min = current + timedelta(minutes=1)
            if next_min > fin:
                next_min = fin
            tipo = self._tipo_tramo(current)
            if tipo != tipo_actual:
                # cerrar tramo
                subtotal = (minutos/60.0) * self._valor_por_tipo(tipo_actual)
                desglose.append(DesgloseTramo(segmento_start, current, tipo_actual, minutos, self._valor_por_tipo(tipo_actual), round(subtotal,2)))
                total += subtotal
                segmento_start = current
                minutos = 0
                tipo_actual = tipo
            minutos += int((next_min - current).total_seconds()/60)
            current = next_min
        # cerrar último
        if minutos>0:
            subtotal = (minutos/60.0) * self._valor_por_tipo(tipo_actual)
            desglose.append(DesgloseTramo(segmento_start, fin, tipo_actual, minutos, self._valor_por_tipo(tipo_actual), round(subtotal,2)))
            total += subtotal
        total = round(total + 1e-9,2)
        return total, desglose

    def _tipo_tramo(self, dt: datetime):
        if es_fin_de_semana(dt):
            return "fin_de_semana"
        h = dt.time()
        # diurna 08:00–19:59
        if time(8,0) <= h <= time(19,59):
            return "diurna"
        else:
            return "nocturna"
    def _valor_por_tipo(self, tipo):
        if tipo == "fin_de_semana":
            return self.valor_fin_semana
        if tipo == "diurna":
            return self.valor_diurna
        return self.valor_nocturna
