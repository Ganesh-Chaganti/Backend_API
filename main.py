from fastapi import FastAPI
from routes import questions
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

app = FastAPI(title="IGNITZ QuestionForge API")

# include routes
app.include_router(questions.router)

@app.get("/")
def root():
    return {"message": "Backend API is running!"}