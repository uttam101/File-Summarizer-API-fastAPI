# 1 Build a FastAPI "hello world". One GET route, one POST route. Test with Postman.
# 2 Accept a text file upload. Read its content. Print it.
# 3 Send content to OpenAI. Get back a plain summary. Return as JSON.
# 4 Handle large files — split into chunks, summarize each chunk, merge summaries.
# 5 Make output structured: {title, keyPoints: [], oneLiner, wordCount} using JSON mode.
# 6–7 Add a simple rate limit (max 3 requests/min). Handle errors cleanly. Push to GitHub.

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from pydantic import BaseModel
from PyPDF2 import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types
import os
import json
import time

load_dotenv()
GEMINI_API_KEY = os.getenv("GENAI_API_KEY")

MODEL_NAME = "gemini-3.5-flash"
MAX_CHARS_PER_CHUNK = 4000
RATE_LIMIT = 3
RATE_WINDOW_SECONDS = 60

app = FastAPI()
rate_limit_store = {}

class HelloRequest(BaseModel):
    name: str | None = None

def build_client():
    if not GEMINI_API_KEY:
        raise RuntimeError("GENAI_API_KEY is not set")
    return genai.Client(api_key=GEMINI_API_KEY)

client = build_client()

def enforce_rate_limit(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    timestamps = rate_limit_store.get(client_ip, [])
    timestamps = [t for t in timestamps if now - t < RATE_WINDOW_SECONDS]
    if len(timestamps) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Max 3 requests per minute.")
    timestamps.append(now)
    rate_limit_store[client_ip] = timestamps

def chunk_text(text, max_chars):
    for start in range(0, len(text), max_chars):
        yield text[start:start + max_chars]

def call_llm_plain(text):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are an assistant. Summarize the content clearly and concisely."
            )
        )
    )
    return response.text or ""

def call_llm_structured(text):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=(
                "Return JSON with keys: title (string), keyPoints (array of strings), "
                "oneLiner (string). Do not include extra keys."
            ),
            response_mime_type="application/json",
        ),
    )
    raw = response.text or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"title": "", "keyPoints": [], "oneLiner": raw}

def summarize_text(text):
    if len(text) <= MAX_CHARS_PER_CHUNK:
        return call_llm_structured(text)

    chunk_summaries = []
    for chunk in chunk_text(text, MAX_CHARS_PER_CHUNK):
        chunk_summaries.append(call_llm_plain(chunk))

    merged = "\n".join(chunk_summaries)
    return call_llm_structured(merged)

def build_response(structured, word_count):
    return {
        "title": structured.get("title", ""),
        "keyPoints": structured.get("keyPoints", []),
        "oneLiner": structured.get("oneLiner", ""),
        "wordCount": word_count,
    }

@app.get("/")
async def greet():
    return {"message": "Hello World"}

@app.post("/hello")
async def hello(values: HelloRequest):
    name = values.name or "World"
    return {"message": f"Hello {name}"}

@app.post("/summarize")
async def summarize_file(request: Request, file: UploadFile = File(...)):
    enforce_rate_limit(request)

    if file.content_type == "text/plain":
        content_bytes = await file.read()
        content = content_bytes.decode("utf-8", errors="ignore")
        print(content)
    elif file.content_type == "application/pdf":
        reader = PdfReader(file.file)
        content = ""
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            print(f"---page {i + 1}---")
            print(text)
            content += text
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    if not content.strip():
        raise HTTPException(status_code=400, detail="File content is empty")

    try:
        structured = summarize_text(content)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {exc}")

    word_count = len(content.split())
    return build_response(structured, word_count)