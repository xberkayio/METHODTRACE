import re
import unicodedata

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ˣⁿ", "0123456789+-()xn")
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉₋", "0123456789-")
FUNCS = ("sqrt", "sin", "cos", "tan", "exp", "log", "ln")
WORDS = FUNCS + ("pi", "x", "e", "E")
BOUND = r"(\([^()]*(?:\([^()]*\))?[^()]*\)|-?\s*[\wπ.]+)"


def _symbols(text):
  def power(m):
    inner = re.sub(r"x(\d+)", r"x^(\1)", m[0].translate(SUP))
    return f"^({inner})"

  text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ˣⁿ]+", power, text)
  text = re.sub(r"[₀-₉₋]+", lambda m: f"_({m[0].translate(SUB)})", text)
  text = unicodedata.normalize("NFKC", text)
  return text.translate(str.maketrans("−–×·⋅∙÷{}[]", "--****/()()"))


def split(text):
  s = _symbols((text or "")[:300]).strip()
  lower = upper = None
  if s.startswith("∫"):
    s = s[1:].strip()
    m = re.match(rf"_\s*{BOUND}\s*\^\s*{BOUND}", s)
    if m:
      lower, upper, s = m[1], m[2], s[m.end() :]
    s = re.sub(r"d\s*x\s*$", "", s)
  else:
    s = re.sub(r"\s+dx\s*$", "", s)
  return s.strip(), lower, upper


def _words(run):
  out = []
  while run:
    w = next((w for w in WORDS if run.startswith(w)), None)
    if w is None:
      return None
    out.append("E" if w == "e" else w)
    run = run[len(w) :]
  return out


def clean(text):
  s = _symbols(text).replace("π", " pi ")
  s = re.sub(r"√\s*(x|pi|\d+)", r"sqrt(\1)", s).replace("√", "sqrt")
  tokens = []
  for t in re.findall(r"\*\*|\d+(?:\.\d+)?|[A-Za-z]+|\S", s):
    tokens += (_words(t) or [t]) if t.isalpha() else [t]
  out, i = [], 0
  atom = re.compile(r"\d|^(x|pi|E|\))$")
  while i < len(tokens):
    t = tokens[i]
    if out and t[0].isdigit() and out[-1] in ("x", "pi", "E", ")"):
      raise ValueError(
        "Unclear number after a symbol. Write x² or x^2 for a power, 2x for a product."
      )
    if out and atom.search(out[-1]) and (atom.match(t) and t != ")" or t in FUNCS or t == "("):
      out.append("*")
    nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
    if t in FUNCS and nxt != "(":
      after = tokens[i + 2] if i + 2 < len(tokens) else ""
      if nxt not in ("x", "pi") or after not in ("", "+", "-", "*", "/", ")"):
        raise ValueError(f"Put the argument of {t} in parentheses, e.g. {t}(x).")
      out += [t, "(", nxt, ")"]
      i += 2
      continue
    out.append(t)
    i += 1
  return "".join(out)
