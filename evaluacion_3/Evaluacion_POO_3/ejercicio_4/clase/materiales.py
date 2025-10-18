from abc import ABC, abstractmethod

class Material(ABC):
    @abstractmethod
    def puntos(self, kg: float) -> float:
        pass
    @abstractmethod
    def max_kg_por_bolsa(self) -> float:
        pass

class Plastico(Material):
    def puntos(self, kg: float) -> float:
        return 10 * kg  # ejemplo: 10 puntos/kg
    def max_kg_por_bolsa(self) -> float:
        return 8.0

class Vidrio(Material):
    def puntos(self, kg: float) -> float:
        return 5 * kg
    def max_kg_por_bolsa(self) -> float:
        return 5.0

class PapelCarton(Material):
    def puntos(self, kg: float) -> float:
        # considerar pequeña merma, por ejemplo 0.9 factor
        return 7 * kg * 0.95
    def max_kg_por_bolsa(self) -> float:
        return 10.0
