# Lambda AST — Árbol de sintaxis de λ-términos

## Cómo usarlo

```bash
python3 lambda_ast.py
```

Al correr ese comando te van a aparecer estas seis opciones:

```
Elegi un ejemplo o escribi tu propio termino:
  1) x
  2) (x y)
  3) (λx. x)
  4) (λx. (λy. (x y)))
  5) ((λx. x) (λy. y))
  6) Escribir mi propio termino
>
```

Escribí el número del ejemplo que quieras ver, o el `6` si querés
ingresar tu propio λ-término. El programa muestra el árbol de sintaxis
correspondiente.
