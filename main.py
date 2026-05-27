# 1 Build a FastAPI "hello world". One GET route, one POST route. Test with Postman.
# 2 Accept a text file upload. Read its content. Print it.
# 3 Send content to OpenAI. Get back a plain summary. Return as JSON.
# 4 Handle large files — split into chunks, summarize each chunk, merge summaries.
# 5 Make output structured: {title, keyPoints: [], oneLiner, wordCount} using JSON mode.
# 6–7 Add a simple rate limit (max 3 requests/min). Handle errors cleanly. Push to GitHub.

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class params(BaseModel):
    num1: int
    num2: int

@app.get("/")
def greet():
    return {"Hello": "World"}


@app.post("/sum")
def sum(values: params):
    sum = values.num1 + values.num2
    return {"sum is ":sum}