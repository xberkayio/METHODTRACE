import ast
import sympy as sp
from .notation import clean

x = sp.Symbol("x", real=True)
FUNCS = {
  "sin": sp.sin,
  "cos": sp.cos,
  "tan": sp.tan,
  "exp": sp.exp,
  "log": sp.log,
  "ln": sp.log,
  "sqrt": sp.sqrt,
}
NAMES = {"x": x, "pi": sp.pi, "E": sp.E}
OPS = {
  ast.Add: lambda a, b: a + b,
  ast.Sub: lambda a, b: a - b,
  ast.Mult: lambda a, b: a * b,
  ast.Div: lambda a, b: a / b,
}


class ParseError(ValueError):
  pass


def parse(text: str) -> sp.Expr:
  if not text or len(text) > 200:
    raise ParseError("Expression must be 1-200 characters.")
  try:
    text = clean(text)
  except ValueError as err:
    raise ParseError(str(err))
  try:
    tree = ast.parse(text.replace("^", "**").strip(), mode="eval")
  except (SyntaxError, ValueError, RecursionError):
    raise ParseError("Invalid syntax. Write multiplication as '*'.")
  if sum(1 for _ in ast.walk(tree)) > 80:
    raise ParseError("Expression is too complex.")
  expr = _build(tree.body)
  if expr.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
    raise ParseError("Expression is undefined (division by zero?).")
  return expr


def _build(n):
  if isinstance(n, ast.Constant) and type(n.value) in (int, float) and abs(n.value) <= 10**6:
    return sp.Rational(str(n.value))
  if isinstance(n, ast.Name) and n.id in NAMES:
    return NAMES[n.id]
  if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
    v = _build(n.operand)
    return -v if isinstance(n.op, ast.USub) else v
  if isinstance(n, ast.BinOp):
    a, b = _build(n.left), _build(n.right)
    if type(n.op) in OPS:
      return OPS[type(n.op)](a, b)
    if isinstance(n.op, ast.Pow):
      if b.is_number and not (abs(b) <= 20):
        raise ParseError("Numeric exponent is limited to 20.")
      return a**b
  if (
    isinstance(n, ast.Call)
    and isinstance(n.func, ast.Name)
    and n.func.id in FUNCS
    and len(n.args) == 1
    and not n.keywords
  ):
    return FUNCS[n.func.id](_build(n.args[0]))
  raise ParseError("Unsupported operator, name or function.")
