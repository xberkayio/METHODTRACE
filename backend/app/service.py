import sympy as sp
from sympy.calculus.util import continuous_domain
from .engine import EVALUATORS
from .notation import split
from .parsing import parse, x, ParseError


def verify(F, f):
  d = sp.simplify(F.diff(x) - f)
  if d == 0:
    return "VERIFIED"
  try:
    vals = [abs(complex(d.subs(x, p).evalf())) for p in (0.31, 1.7, 2.9)]
  except (TypeError, ValueError):
    return "NOT VERIFIED"
  return "PARTIALLY VERIFIED" if max(vals) < 1e-9 else "NOT VERIFIED"


def bounds(f, lower, upper):
  if lower is None or upper is None:
    raise ParseError("A definite integral needs both bounds.")
  a, b = parse(lower), parse(upper)
  if a.has(x) or b.has(x) or not (a.is_real and b.is_real):
    raise ParseError("Bounds must be real constants.")
  if not (a < b):
    raise ParseError("Lower bound must be smaller than upper bound.")
  try:
    ok = sp.Interval(a, b).is_subset(continuous_domain(f, x, sp.S.Reals))
  except NotImplementedError:
    ok = None
  if ok is not True:
    raise ParseError(
      "Singularity or undefined point in the interval, or continuity "
      "could not be proven. Improper integrals are not supported."
    )
  return a, b


def tex(e):
  return sp.latex(e.replace(sp.log, lambda w: sp.log(sp.Abs(w))))


def analyze(expression, kind="indefinite", lower=None, upper=None):
  if kind not in ("indefinite", "definite"):
    raise ParseError("kind must be 'indefinite' or 'definite'.")
  body, lo, up = split(expression)
  if lo is not None:
    kind, lower, upper = "definite", lo, up
  f = parse(body)
  limits = bounds(f, lower, upper) if kind == "definite" else None
  found = sorted(filter(None, (e(f) for e in EVALUATORS)), key=lambda c: -c.score)
  out = {
    "expression": str(f),
    "supported": bool(found),
    "methods": [],
    "warnings": [],
    "recommended": found[0].method if found else None,
    "result": None,
    "value": None,
    "verification": "NOT VERIFIED",
  }
  out["problem_latex"] = sp.latex(sp.Integral(f, (x, *limits) if limits else x))
  out["result_latex"] = out["value_latex"] = None
  for c in found:
    out["methods"].append(
      {
        "name": c.method,
        "score": c.score,
        "evidence": c.evidence,
        "explanation": c.explanation,
        "steps": c.steps,
        "result": str(c.result),
        "latex": tex(c.result),
        "verification": verify(c.result, f),
      }
    )

  names = [
    "Direct Integration",
    "U-Substitution",
    "Partial Fractions",
    "Integration by Parts",
    "Trigonometric Methods",
  ]
  hit = {c.method: c for c in found}
  out["tree"] = {
    "nodes": [{"id": "input", "label": str(f)}]
    + [
      {
        "id": n,
        "label": n,
        "applicable": n in hit,
        "evidence": hit[n].evidence if n in hit else ["Rule did not match."],
      }
      for n in names
    ],
    "edges": [{"source": "input", "target": n} for n in names],
  }
  if found:
    F = found[0].result
    out["verification"] = out["methods"][0]["verification"]
  else:
    F = sp.integrate(f, x)
    if F.has(sp.Integral):
      out["warnings"].append("Unsupported: no solution was produced.")
      return out
    out["warnings"].append("Computer algebra result only; no method-based derivation.")
    out["verification"] = verify(F, f)

  real_F = F.replace(sp.log, lambda w: sp.log(sp.Abs(w)))
  out["result"] = str(real_F) + (" + C" if not limits else "")
  out["result_latex"] = tex(F) + ("" if limits else " + C")
  if limits:
    if out["verification"] == "VERIFIED":
      a, b = limits
      out["value"] = str(sp.simplify(real_F.subs(x, b) - real_F.subs(x, a)))
      out["value_latex"] = sp.latex(sp.sympify(out["value"]))
    else:
      out["result"] = out["result_latex"] = None
      out["warnings"].append("Bounds not evaluated: antiderivative is unverified.")
  return out


def preview(expression, kind="indefinite", lower=None, upper=None):
  body, lo, up = split(expression)
  f = parse(body)
  if lo is None and kind == "definite" and lower and upper:
    lo, up = lower, upper
  limits = (x, parse(lo), parse(up)) if lo is not None else x
  return {"latex": sp.latex(sp.Integral(f, limits))}
