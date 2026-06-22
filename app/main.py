from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.templating import Jinja2Templates

from app.agent import CalculatorAgent, CalculatorError


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Archi Calculator Agent")
agent = CalculatorAgent()
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


class AgentRequest(BaseModel):
    query: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/agent/calculate")
async def calculate(payload: AgentRequest) -> dict[str, str]:
    try:
        result = agent.run(payload.query)
    except CalculatorError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result.__dict__
