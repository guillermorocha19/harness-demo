import pytest

from carrito import Carrito


def test_total_suma_subtotales():
    c = Carrito()
    c.anadir("pan", 1.20, 2)
    c.anadir("leche", 0.95)
    assert c.total() == 3.35


def test_anadir_mismo_producto_acumula_cantidad():
    c = Carrito()
    c.anadir("pan", 1.20)
    c.anadir("pan", 1.20, 2)
    assert len(c.lineas) == 1
    assert c.lineas[0].cantidad == 3


def test_precio_negativo_falla():
    with pytest.raises(ValueError):
        Carrito().anadir("pan", -1)


def test_quitar_producto():
    c = Carrito()
    c.anadir("pan", 1.20)
    c.quitar("pan")
    assert c.total() == 0
