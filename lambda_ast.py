"""Parser de lambda-terminos parentizados: arma el AST y lo imprime.

Gramatica:
    term := VAR
          | LAMBDA VAR DOT term
          | '(' term ')'            -> agrupamiento
          | '(' term term ')'       -> aplicacion
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from typing import List, Union


class LambdaSyntaxError(Exception):
    pass


# --- tokenizador ---

@dataclass
class Token:
    kind: str
    value: str
    pos: int


_TOKEN_SPEC = [
    ("WHITESPACE", r"[ \t\r\n]+"),
    ("LPAREN",     r"\("),
    ("RPAREN",     r"\)"),
    ("LAMBDA",     r"[λ\\]"),   # \ como alias de λ
    ("DOT",        r"\."),
    ("VAR",        r"[A-Za-z][A-Za-z0-9_]*"),
]

_TOKEN_REGEX = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_SPEC)
)


def tokenize(source: str) -> List[Token]:
    tokens: List[Token] = []
    pos = 0
    n = len(source)

    while pos < n:
        match = _TOKEN_REGEX.match(source, pos)
        if match is None:
            raise LambdaSyntaxError(
                f"Caracter inesperado {source[pos]!r} en la posicion {pos}."
            )
        kind = match.lastgroup
        assert kind is not None
        if kind != "WHITESPACE":
            tokens.append(Token(kind, match.group(), pos))
        pos = match.end()

    tokens.append(Token("EOF", "", n))
    return tokens


# --- nodos del AST ---

@dataclass
class Var:
    name: str


@dataclass
class App:
    left: "Term"
    right: "Term"


@dataclass
class Abs:
    var: str
    body: "Term"


Term = Union[Var, App, Abs]


# --- parser recursivo descendente ---

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.i = 0

    def peek(self) -> Token:
        return self.tokens[self.i]

    def advance(self) -> Token:
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def expect(self, kind: str) -> Token:
        tok = self.peek()
        if tok.kind != kind:
            raise LambdaSyntaxError(
                f"Se esperaba {kind!r} pero se encontro "
                f"{tok.kind!r} ({tok.value!r}) en la posicion {tok.pos}."
            )
        return self.advance()

    def parse_term(self) -> Term:
        tok = self.peek()

        if tok.kind == "VAR":
            self.advance()
            return Var(tok.value)

        if tok.kind == "LAMBDA":
            self.advance()
            var_tok = self.expect("VAR")
            self.expect("DOT")
            body = self.parse_term()
            return Abs(var_tok.value, body)

        if tok.kind == "LPAREN":
            self.advance()
            return self.parse_paren_group()

        raise LambdaSyntaxError(
            f"Token inesperado {tok.kind!r} ({tok.value!r}) en la "
            f"posicion {tok.pos}; se esperaba una variable, 'λ' o '('."
        )

    def parse_paren_group(self) -> Term:
        # Ya se consumio el '('. Parseamos un termino y miramos que sigue:
        # si es ')' era solo un parentesis de agrupamiento (no genera nodo);
        # si no, tiene que venir un segundo termino -> es una aplicacion.
        first = self.parse_term()

        if self.peek().kind == "RPAREN":
            self.advance()
            return first

        second = self.parse_term()
        self.expect("RPAREN")
        return App(first, second)


def parse(source: str) -> Term:
    tokens = tokenize(source)
    parser = Parser(tokens)
    term = parser.parse_term()

    if parser.peek().kind != "EOF":
        extra = parser.peek()
        raise LambdaSyntaxError(
            f"Token sobrante {extra.kind!r} ({extra.value!r}) en la "
            f"posicion {extra.pos}; se esperaba el final de la entrada."
        )

    return term


# --- impresion del arbol ---

def node_label(node: Term) -> str:
    if isinstance(node, Var):
        return f"Var({node.name})"
    if isinstance(node, App):
        return "App"
    if isinstance(node, Abs):
        return f"λ{node.var}"
    raise TypeError(f"Tipo de nodo desconocido: {type(node)}")


def print_tree(node: Term, depth: int = 0) -> None:
    print("  " * depth + node_label(node))

    if isinstance(node, App):
        print_tree(node.left, depth + 1)
        print_tree(node.right, depth + 1)
    elif isinstance(node, Abs):
        print_tree(node.body, depth + 1)


EJEMPLOS = [
    "x",
    "(x y)",
    "(λx. x)",
    "(λx. (λy. (x y)))",
    "((λx. x) (λy. y))",
]


def main() -> None:
    arg_parser = argparse.ArgumentParser(
        description="Parsea un lambda-termino parentizado y muestra su AST."
    )
    arg_parser.add_argument(
        "term", nargs="?", default=None,
        help="Lambda termino a parsear (si se omite, se pide por input())."
    )
    args = arg_parser.parse_args()

    if args.term is not None:
        source = args.term
    else:
        print("Elegi un ejemplo o escribi tu propio termino:")
        for i, ejemplo in enumerate(EJEMPLOS, start=1):
            print(f"  {i}) {ejemplo}")
        print(f"  {len(EJEMPLOS) + 1}) Escribir mi propio termino")
        entrada = input("> ").strip()

        if entrada == str(len(EJEMPLOS) + 1):
            source = input("Lambda termino: ")
        elif entrada.isdigit() and 1 <= int(entrada) <= len(EJEMPLOS):
            source = EJEMPLOS[int(entrada) - 1]
        else:
            source = entrada

    try:
        tree = parse(source)
    except LambdaSyntaxError as exc:
        print(f"Error de sintaxis: {exc}", file=sys.stderr)
        sys.exit(1)

    print("\nArbol de sintaxis (AST):")
    print_tree(tree)


if __name__ == "__main__":
    main()
