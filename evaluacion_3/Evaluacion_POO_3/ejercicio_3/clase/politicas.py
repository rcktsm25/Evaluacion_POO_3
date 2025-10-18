class PoliticaCancelacion:
    def penalizacion(self, horas_previas: float, importe: float):
        raise NotImplementedError

class CancelacionFlexible(PoliticaCancelacion):
    def penalizacion(self, horas_previas, importe):
        if horas_previas >= 24:
            return 0.0, ">=24h no penaliza"
        return round(0.20 * importe,2), "20% por menos de 24h"

class CancelacionEstricta(PoliticaCancelacion):
    def penalizacion(self, horas_previas, importe):
        return round(0.50 * importe,2), "50% estricto"