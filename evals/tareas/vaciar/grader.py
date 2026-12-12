from carrito import Carrito


def test_vaciar_quita_todo():
    c = Carrito()
    c.anadir("pan", 1.20, 2)
    c.anadir("leche", 0.95)
    c.vaciar()
    assert c.lineas == []
    assert c.total() == 0


def test_vaciar_carrito_vacio_no_falla():
    c = Carrito()
    c.vaciar()
    assert c.total() == 0
