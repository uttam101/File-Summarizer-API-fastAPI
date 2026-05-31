File Summarizer API
===================

FastAPI service that accepts text or PDF uploads and returns a structured summary.

Setup
-----

1) Create and activate a virtual environment (optional)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies

```bash
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

3) Configure environment variables

```bash
cp .env.example .env
```

Set `GENAI_API_KEY` in `.env`.

4) Run the API

```bash
uvicorn main:app --reload
```

Endpoints
---------

- `GET /`
  - Purpose: Health check / hello world.
  - Response: `{"message":"Hello World"}`

- `POST /hello`
  - Purpose: Simple POST hello world.
  - Body (JSON): `{"name":"Jhon"}` (name optional)
  - Response: `{"message":"Hello Jhon"}`

- `POST /summarize`
  - Purpose: Upload a file and receive a structured summary.
  - Body (form-data): key `file` with a `.txt` or `.pdf` file.
  - Response (JSON):
    - `title`: string
    - `keyPoints`: array of strings
    - `oneLiner`: string
    - `wordCount`: integer

Postman examples
----------------

1) `GET /`
- Method: GET
- URL: `http://127.0.0.1:8000/`
- Expected response:
  ```json
  {"message":"Hello World"}
  ```

2) `POST /hello`
- Method: POST
- URL: `http://127.0.0.1:8000/hello`
- Body: raw JSON
  ```json
  {"name":"Jhon"}
  ```
- Expected response:
  ```json
  {"message":"Hello Jhon"}
  ```

3) `POST /summarize`
- Method: POST
- URL: `http://127.0.0.1:8000/summarize`
- Body: form-data
  - Key: `file` (type File)
  - Value: choose a `.txt` or `.pdf` file
- Expected response (shape):
  ```json
  {
    "title": "...",
    "keyPoints": ["..."],
    "oneLiner": "...",
    "wordCount": 123
  }
  ```

Notes
-----
- The API enforces a simple rate limit: max 3 requests per minute per client IP.
- Only the most recent content window is summarized when input is very large.
