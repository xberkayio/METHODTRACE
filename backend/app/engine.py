from dataclasses import dataclass
import sympy as sp
from .parsing import x

t = sp.Symbol("u", real=True)


def L(e):
  return "$" + sp.latex(e) + "$"


@dataclass
class Candidate:
  method: str
  score: int
  evidence: list
  explanation: str
  steps: list
  result: sp.Expr


def table(f, v):
  if not f.has(v):
    return f * v
  if f.is_polynomial(v):
    return sum(c * v ** (m[0] + 1) / (m[0] + 1) for m, c in sp.Poly(f, v).terms())
  if f.is_Add:
    parts = [table(a, v) for a in f.args]
    return None if None in parts else sum(parts)
  c, g = f.as_independent(v, as_Add=False)
  if c != 1:
    r = table(g, v)
    return None if r is None else c * r
  base, p = g.as_base_exp()
  if base.is_polynomial(v) and sp.degree(base, v) == 1 and not p.has(v):
    a = base.diff(v)
    return sp.log(base) / a if p == -1 else base ** (p + 1) / (a * (p + 1))
  if isinstance(g, (sp.exp, sp.sin, sp.cos)):
    w = g.args[0]
    if w.is_polynomial(v) and sp.degree(w, v) == 1:
      F = {sp.exp: sp.exp(w), sp.sin: -sp.cos(w), sp.cos: sp.sin(w)}[type(g)]
      return F / w.diff(v)
  return None


def direct(f):
  F = table(f, x)
  if F is None:
    return None
  return Candidate(
    "Direct Integration",
    95,
    ["Every term is a constant multiple of a standard form."],
    "Standard rules and linearity are enough.",
    [f"Apply standard rules term by term to {L(f)}.", f"Antiderivative: {L(F)} + C"],
    F,
  )


def substitution(f):
  inners = set()
  for node in sp.preorder_traversal(f):
    if isinstance(node, sp.Function):
      inners.update([node, node.args[0]])
    if node.is_Pow:
      inners.update([node.base, node.exp])
  for u in sorted(inners, key=sp.default_sort_key):
    if u == x or not u.has(x):
      continue
    du = u.diff(x)
    g = sp.cancel(f / du).subs(u, t)
    if g.has(x):
      continue
    G = table(g, t)
    if G is None:
      continue
    F = G.subs(t, u)
    return Candidate(
      "U-Substitution",
      90,
      [
        f"Inner function: {L(u)}",
        f"Its derivative: {L(du)}",
        f"f(x) / u' rewrites entirely in u: {L(g)}",
      ],
      "The derivative of an inner function is present as a factor.",
      [
        f"Let u = {L(u)}",
        f"du = ({L(du)}) dx",
        f"Substitute: ∫ {L(g)} du",
        f"Integrate: {L(G)} + C",
        f"Back-substitute: {L(F)} + C",
      ],
      F,
    )


def by_parts(f):
  c, g = f.as_independent(x, as_Add=False)
  factors = sp.Mul.make_args(g)
  logs = [a for a in factors if a == sp.log(x)]
  special = logs or [a for a in factors if isinstance(a, (sp.exp, sp.sin, sp.cos))]
  if len(special) != 1:
    return None
  s = special[0]
  poly = c * g / s
  if not poly.is_polynomial(x) or (not logs and not poly.has(x)):
    return None
  steps = []
  if logs:
    u, V = s, table(poly, x)
    rest = sp.expand(V * u.diff(x))
    R = table(rest, x)
    F = u * V - R
    steps = [
      f"u = {L(u)}, dv = ({L(poly)}) dx",
      f"du = {u.diff(x)} dx, v = {L(V)}",
      f"∫ f dx = u*v - ∫ ({L(rest)}) dx",
      f"Result: {L(F)} + C",
    ]
  else:
    F, sign, u, dv = 0, 1, poly, s
    while u != 0:
      V = table(dv, x)
      if V is None:
        return None
      du = u.diff(x)
      steps.append(
        f"u = {L(u)}, dv = ({L(dv)}) dx → du = ({L(du)}) dx, v = {L(V)}; "
        f"add {L(sign * u * V)}, then {'subtract' if sign > 0 else 'add'} ∫ ({L(V)})({L(du)}) dx"
      )
      F += sign * u * V
      sign, u, dv = -sign, du, V
    steps.append(f"Remaining integral is zero. Result: {L(F)} + C")
  return Candidate(
    "Integration by Parts",
    80,
    [
      f"Product of polynomial {L(poly)} and {L(s)}.",
      "Differentiating the chosen u simplifies the remaining integral.",
    ],
    "∫u dv = uv − ∫v du reduces the product.",
    steps,
    F,
  )


def partial_fractions(f):
  if not f.is_rational_function(x):
    return None
  den = sp.denom(sp.together(f))
  if not den.has(x) or sp.degree(den, x) < 2:
    return None
  parts = sp.apart(f, x)
  F = table(parts, x)
  if F is None or parts == f:
    return None
  return Candidate(
    "Partial Fractions",
    85,
    ["Rational function.", f"Denominator factors as {L(sp.factor(den))}."],
    "It splits into terms with linear denominators.",
    [
      f"Factor the denominator: {L(sp.factor(den))}",
      f"Decompose: {L(parts)}",
      f"Integrate each term: {L(F)} + C (read log(w) as ln|w|)",
    ],
    F,
  )


def trigonometric(f):
  for a in f.atoms(sp.sin, sp.cos):
    w = a.args[0]
    half = sp.cos(2 * w) / 2
    rules = {
      sp.sin(w) ** 2: sp.S.Half - half,
      sp.cos(w) ** 2: sp.S.Half + half,
      sp.sin(w) * sp.cos(w): sp.sin(2 * w) / 2,
    }
    c, g = f.as_independent(x, as_Add=False)
    if g in rules:
      new = c * rules[g]
      F = table(new, x)
      if F is not None:
        return Candidate(
          "Trigonometric Methods",
          75,
          [f"{L(g)} matches a double-angle identity."],
          "The identity turns it into a standard form.",
          [f"Rewrite: {L(f)} = {L(new)}", f"Integrate: {L(F)} + C"],
          F,
        )


EVALUATORS = [direct, substitution, partial_fractions, by_parts, trigonometric]
