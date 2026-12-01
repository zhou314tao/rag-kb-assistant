from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI()



class AskRequest(BaseModel):
    question: str



@app.get("/health")
def healtn():
    return {"status": "healthy"}



@app.post("/ask")
def ask(req: AskRequest):
    return {"question": req.question, "answer": "这是占位答案"}