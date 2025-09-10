from fastapi import FastAPI
from routes import auth , topic , message
from db.connection import db, users_collection, topics_collection, messages_collection

app = FastAPI()

app.include_router(auth.router)
app.include_router(topic.router)
app.include_router(message.router)


@app.get("/")
def read_root():
    return {"message" : "Chatbot api is running"}


@app.get("/pingdb")
def ping_db():
    try:
        db.command("ping")
        return {"message" : "Database is running"}
    except:
        return {"message" : "Database is not running"}