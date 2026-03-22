from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

messages = []

class Message(BaseModel):
    content: str

@app.get("/messages")
def get_messages():
    return {"messages": messages}

@app.post("/messages")
def post_message(message: Message):
    messages.append(message.content)
    return {"message": "Message added"}

@app.get("/health")
def get_health():
    return {"status": "ok"}
