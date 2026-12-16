from pathlib import Path
from typing import Literal, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from .parsing import ParseError
from .service import analyze, preview

app = FastAPI(title="METHODTRACE", version="0.1.0")


class Request(BaseModel):
  expression: str
  kind: Literal["indefinite", "definite"] = "indefinite"
  variable: Literal["x"] = "x"
  lower: Optional[str] = None
  upper: Optional[str] = None


@app.get("/api/v1/health")
def health():
  return {"status": "ok"}


@app.post("/api/v1/integrals/analyze")
def analyze_integral(r: Request):
  try:
    return analyze(r.expression, r.kind, r.lower, r.upper)
  except ParseError as e:
    raise HTTPException(422, str(e))


@app.post("/api/v1/preview")
def preview_integral(r: Request):
  try:
    return preview(r.expression, r.kind, r.lower, r.upper)
  except ParseError as e:
    raise HTTPException(422, str(e))


@app.get("/", include_in_schema=False)
def ui():
  return FileResponse(Path(__file__).parent / "static" / "index.html")
