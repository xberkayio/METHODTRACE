import pytest, sympy as sp
from fastapi.testclient import TestClient
from app.main import app
from app.parsing import parse, ParseError, x
from app.service import analyze, verify


@pytest.mark.parametrize(
  "text,method",
  [
    ("x*exp(x**2)", "U-Substitution"),
    ("x*cos(x)", "Integration by Parts"),
    ("1/(x**2-1)", "Partial Fractions"),
    ("sin(x)*cos(x)", "U-Substitution"),
    ("x**2*exp(x)", "Integration by Parts"),
    ("log(x)", "Integration by Parts"),
    ("sin(x)**2", "Trigonometric Methods"),
    ("3*x**2+exp(2*x)", "Direct Integration"),
  ],
)
def test_methods(text, method):
  r = analyze(text)
  assert r["recommended"] == method and r["verification"] == "VERIFIED"


def test_definite():
  assert sp.sympify(analyze("sin(x)", "definite", "0", "pi")["value"]) == 2


@pytest.mark.parametrize(
  "args",
  [
    ("__import__('os')",),
    ("x.real",),
    ("gamma(x)",),
    ("1/0",),
    ("9**9**9",),
    ("x +",),
    ("x", "definite", "0"),
    ("x", "definite", "1", "0"),
    ("1/x", "definite", "-1", "1"),
    ("log(x)", "definite", "0", "1"),
  ],
)
def test_rejected(args):
  with pytest.raises(ParseError):
    analyze(*args)


def test_wrong_answer_not_verified():
  assert verify(x**2, parse("x")) == "NOT VERIFIED"


def test_api():
  c = TestClient(app)
  url = "/api/v1/integrals/analyze"
  assert c.post(url, json={"expression": "x*cos(x)"}).status_code == 200
  assert c.post(url, json={"expression": "open(x)"}).status_code == 422


def test_ui_and_latex():
  assert "METHODTRACE" in TestClient(app).get("/").text
  r = analyze("x*cos(x)")
  assert r["result_latex"] and "$" in r["methods"][0]["steps"][0]


@pytest.mark.parametrize(
  "pretty,plain",
  [
    ("∫ x·e^(x²) dx", "x*exp(x**2)"),
    ("∫x eˣ dx", "x*exp(x)"),
    ("∫ 1/(x²−1) dx", "1/(x**2-1)"),
    ("2x cos x", "2*x*cos(x)"),
    ("∫ √x dx", "sqrt(x)"),
    ("𝑥²", "x**2"),
  ],
)
def test_notation(pretty, plain):
  assert analyze(pretty)["expression"] == str(parse(plain))


def test_notation_bounds():
  for text in ("∫₀^π sin(x) dx", "∫_0^pi sin(x) dx"):
    assert analyze(text)["value"] == "2"
  assert analyze("∫₀¹ x² dx")["value"] == "1/3"


def test_lost_superscript_is_not_guessed():
  with pytest.raises(ParseError):
    analyze("∫ x2 dx")
