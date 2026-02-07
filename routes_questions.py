from fastapi import APIRouter, UploadFile
from services.qdrant_service import store_questions, search_questions
from groq import Groq
import os

router = APIRouter(prefix="/questions", tags=["Questions"])

@router.post("/upload")
async def upload_doc(file: UploadFile):
    content = await file.read()
    result = store_questions(content)
    return {"status": "success", "stored": result}

@router.post("/search")
async def search(job_desc: str):
    results = search_questions(job_desc)
    return {"matches": results}

# Initialize Groq client using .env key
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@router.post("/answer")
async def generate_answer(question: str, job_desc: str):
    response = groq_client.chat.completions.create(
        model="llama-3.1-70b-versatile",  # Groq model name
        messages=[
            {"role": "system", "content": "You are an interview assistant."},
            {"role": "user", "content": f"Job Description: {job_desc}\nQuestion: {question}"}
        ]
    )
    return {"answer": response.choices[0].message.content}