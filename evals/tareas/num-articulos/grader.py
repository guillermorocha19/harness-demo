from carrito import Carrito


def test_suma_cantidades_no_lineas():
    c = Carrito()
    c.anadir("pan", 1.20, 2)
    c.anadir("leche", 0.95, 3)
    assert c.num_articulos() == 5


def test_carrito_vacio_tiene_cero():
    assert Carrito().num_articulos() == 0
