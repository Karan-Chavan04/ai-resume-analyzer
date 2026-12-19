# AI Resume Analyzer API

A backend-focused Resume Analyzer built with **FastAPI**, **Pydantic**, **SQLite**, and the **Google GenAI SDK (`gemini-3.5-flash-lite`)**. It accepts resume text and a target role, returns grounded structured feedback without fabricating skills or metrics, and persists every analysis in a local SQLite database.

## Features
- **Structured AI Evaluation (`POST /analyze`)**: Uses Pydantic schemas (`ResumeRequest`, `ResumeResponse`, `BulletRewrite`) to validate inputs and enforce structured JSON output from Gemini.
- **Persistent Storage (`db.py`)**: Stores every completed analysis in SQLite using parameterized queries.
- **Read Endpoints**:
  - `GET /analyses` — Lists recent saved analyses (`id`, `target_role`, `created_at`).
  - `GET /analyses/{analysis_id}` — Fetches a full saved analysis by ID (returns `404` if not found).
- **Error Handling**: Handles upstream Gemini API errors (`503` / `429` / `502`) and invalid structured outputs cleanly instead of crashing with unhandled `500` errors.

## Tech Stack
- Python 3.13
- FastAPI & Uvicorn
- Pydantic
- SQLite (`sqlite3`)
- Google GenAI SDK (`google-genai`)
- `python-dotenv`

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Karan-Chavan04/ai-resume-analyzer.git
   cd ai-resume-analyzer
   ```

2. Create and activate a virtual environment
    ```
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```

3. Install dependencies
    ```
    pip install -r requirements.txt
    ```

4. Set your API key
    Create a .env file in the project root:
    ```
    GEMINI_API_KEY=your_api_key_here
    ```

5. Run the server
    ```
    uvicorn main:app --reload     

    Open http://127.0.0.1:8000/docs to test the endpoints interactively.
    ```

## Directory Tree
```
ai-resume-analyzer/
├── main.py            # FastAPI routes, Pydantic models, and Gemini integration
├── db.py              # SQLite initialization and CRUD helpers
├── requirements.txt   # Python dependencies
├── .gitignore         # Excludes .env, venv/, __pycache__/, and local .db file
└── README.md 
```