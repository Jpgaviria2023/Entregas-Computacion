import pytest

from lambda_ast import Var, App, Abs, parse, LambdaSyntaxError


def test_variable_simple():
    assert parse("x") == Var("x")


def test_aplicacion_simple():
    assert parse("(x y)") == App(Var("x"), Var("y"))


def test_abstraccion_simple():
    assert parse("(λx. x)") == Abs("x", Var("x"))


def test_abstraccion_anidada():
    tree = parse("(λx. (λy. (x y)))")
    assert tree == Abs("x", Abs("y", App(Var("x"), Var("y"))))


def test_aplicacion_de_abstracciones():
    tree = parse("((λx. x) (λy. y))")
    assert tree == App(Abs("x", Var("x")), Abs("y", Var("y")))


def test_parentesis_opcionales_en_cuerpo():
    # los parentesis extra alrededor del cuerpo no deben generar nodo
    assert parse("λx.(x)") == Abs("x", Var("x"))


def test_entrada_invalida_parentesis_sin_cerrar():
    with pytest.raises(LambdaSyntaxError):
        parse("(x y")


def test_entrada_invalida_parentesis_sin_abrir():
    with pytest.raises(LambdaSyntaxError):
        parse("x y)")


def test_alias_backslash_para_lambda():
    assert parse(r"(\x. x)") == Abs("x", Var("x"))


def test_variables_multicaracter():
    assert parse("(foo x1)") == App(Var("foo"), Var("x1"))


def test_caracter_desconocido():
    with pytest.raises(LambdaSyntaxError):
        parse("(x #)")


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
