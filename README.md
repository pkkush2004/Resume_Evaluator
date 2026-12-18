# Resume Evaluator

Ranks resumes against a job description using an LLM (Groq) and Pydantic validation.

## What it does

- Reads resumes (PDF/DOCX) from the `resumes/` folder
- Extracts structured data from the job description and each resume
- Gives each candidate a match score, matching skills and missing skills
- Prints the top 2 and lowest 2 candidates

## Tech stack

Python, Groq API, Pydantic, pypdf, python-docx

## Setup

1. Install packages: `uv pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your `GROQ_API_KEY`
3. Put resumes in the `resumes/` folder
4. Run: `python resume_evaluator.py`

## Notes

- Resume text is sent to the Groq API for analysis.
- The score is an AI judgement, so use it for shortlisting, not for final hiring decisions.
- Frontend (Streamlit) coming soon.
