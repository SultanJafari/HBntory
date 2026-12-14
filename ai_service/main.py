from pathlib import Path
from fastapi import FastAPI, Body, HTTPException
from fastapi.staticfiles import StaticFiles
from google.genai import errors
import logging

from dotenv import load_dotenv
load_dotenv()

from agent import answer_question

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai_service")

CLIENT_DIR = Path(__file__).resolve().parent.parent / "client_web"

app = FastAPI(title="HBntory AI Query Service")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/ask")
async def ask(question: str = Body(embed=True, min_length=1)):
    if not question.strip():
        raise HTTPException(status_code=422, detail="question is required.")
    try:
        answer = await answer_question(question)
    except errors.ServerError as e:
        logger.warning("Gemini is unavailable right now (%s)", e.code)
        answer = "The assistant is busy right now. Please try again in a minute."
    except Exception:
        logger.exception("Could not answer the question")
        answer = "Product information is temporarily unavailable. Please try again later."
    return {"answer": answer}

app.mount("/", StaticFiles(directory=CLIENT_DIR, html=True), name="client")