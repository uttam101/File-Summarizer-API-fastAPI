# 1 Build a FastAPI "hello world". One GET route, one POST route. Test with Postman.
# 2 Accept a text file upload. Read its content. Print it.
# 3 Send content to OpenAI. Get back a plain summary. Return as JSON.
# 4 Handle large files — split into chunks, summarize each chunk, merge summaries.
# 5 Make output structured: {title, keyPoints: [], oneLiner, wordCount} using JSON mode.
# 6–7 Add a simple rate limit (max 3 requests/min). Handle errors cleanly. Push to GitHub.

from fastapi import FastAPI , Form , UploadFile , File
from pydantic import BaseModel
from PyPDF2 import PdfReader
app = FastAPI()

class params(BaseModel):
    num1: int
    num2: int

@app.get("/")
async def greet():
    return {"Hello": "World"}


@app.post("/sum")
async def sum(values: params):
    sum = values.num1 + values.num2
    return {"sum is ":sum}

@app.post("/submit")
async def formSubmit(username: str = Form(...), password: str = Form(...), allow: bool|None= Form(None)):
    if allow == True:
        if username=="uttam" and password == "123":
            return {"message":"success"}
    
    return "failed"


@app.post("/file")
async def handleFiles(files: UploadFile = File(...)):

    if files.content_type == "text/plain":
        content = await files.read()
        return {"content": content.decode("utf-8")}

    elif files.content_type == "application/pdf":
        reader = PdfReader(files.file)
        content = ""
        for i , page in enumerate(reader.pages):
            text = page.extract_text()
            print(f"---page {i + 1}---")
            print(text)
            content += text

        return {"content":content}

    else:
        return {"error":"unsupported file type"}