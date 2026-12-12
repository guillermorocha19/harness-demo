import pytest

from carrito import Carrito


def _carrito_de_10():
    c = Carrito()
    c.anadir("libro", 10.0)
    return c


def test_descuento_del_20():
    c = _carrito_de_10()
    c.aplicar_descuento(20)
    assert c.total() == 8.0


def test_descuento_redondea_a_dos_decimales():
    c = Carrito()
    c.anadir("pan", 1.20, 2)
    c.anadir("leche", 0.95)
    c.aplicar_descuento(15)
    assert c.total() == round(3.35 * 0.85, 2)


@pytest.mark.parametrize("pct", [0, 100])
def test_limites_validos(pct):
    c = _carrito_de_10()
    c.aplicar_descuento(pct)
    assert c.total() == round(10.0 * (100 - pct) / 100, 2)


@pytest.mark.parametrize("pct", [-1, 101])
def test_fuera_de_rango_falla(pct):
    with pytest.raises(ValueError):
        _carrito_de_10().aplicar_descuento(pct)
