"""Крок 3: веб-сервіс (FastAPI), який викликає classify_lead."""
import os

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from classifier import classify_lead

load_dotenv()

app = FastAPI(title="Lead Classifier API")
app.mount("/static", StaticFiles(directory="static"), name="static")


def check_secret(x_api_key: str = Header(default="")):
    """Простий захист: n8n має надсилати заголовок X-API-Key."""
    if x_api_key != os.environ["SERVICE_SECRET"]:
        raise HTTPException(status_code=401, detail="Невірний або відсутній X-API-Key")


class LeadIn(BaseModel):
    message: str = Field(min_length=3, description="Текст заявки клієнта")


class LeadOut(BaseModel):
    classification: str
    reason: str


@app.get("/", include_in_schema=False)
def index():
    """Проста веб-сторінка для ручної перевірки класифікатора."""
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/classify", response_model=LeadOut, dependencies=[Depends(check_secret)])
def classify(lead: LeadIn):
    try:
        return classify_lead(lead.message)
    except ValueError as e:
        # модель відповіла у неочікуваному форматі
        raise HTTPException(status_code=502, detail=str(e))
