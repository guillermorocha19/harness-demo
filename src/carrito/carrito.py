"""Carrito de la compra mínimo: el repo de ejemplo que mantiene el agente."""

from dataclasses import dataclass, field


@dataclass
class Linea:
    producto: str
    precio: float
    cantidad: int = 1

    @property
    def subtotal(self) -> float:
        return self.precio * self.cantidad


@dataclass
class Carrito:
    lineas: list[Linea] = field(default_factory=list)

    def anadir(self, producto: str, precio: float, cantidad: int = 1) -> None:
        if precio < 0:
            raise ValueError("El precio no puede ser negativo")
        if cantidad < 1:
            raise ValueError("La cantidad debe ser al menos 1")
        for linea in self.lineas:
            if linea.producto == producto:
                linea.cantidad += cantidad
                return
        self.lineas.append(Linea(producto, precio, cantidad))

    def quitar(self, producto: str) -> None:
        self.lineas = [linea for linea in self.lineas if linea.producto != producto]

    def total(self) -> float:
        return round(sum(linea.subtotal for linea in self.lineas), 2)
