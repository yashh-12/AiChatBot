from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from utils.genrativeAi import get_ai_response
from models.message import MessageCreate
from utils.authMiddleware import get_current_user
from db.connection import messages_collection, topics_collection
from datetime import datetime

router = APIRouter(prefix="/messages", tags=["Messages"])

@router.post("/")
async def send_message(message: MessageCreate, current_user: dict = Depends(get_current_user)):
    if not ObjectId.is_valid(message.topicId):
        raise HTTPException(status_code=400, detail="Invalid topic ID")

    topic = topics_collection.find_one({"_id": ObjectId(message.topicId), "userId": str(current_user["_id"])})
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found or not authorized")

    message_dict = {
        "topicId": message.topicId,
        "userId": str(current_user["_id"]),
        "role": "user",
        "content": message.content,
        "createdAt": datetime.utcnow()
    }
    result = messages_collection.insert_one(message_dict)

    previous_messages_cursor = messages_collection.find({"topicId": message.topicId}).sort("createdAt", 1)
    previous_messages = list(previous_messages_cursor)

    conversation_history = []
    for msg in previous_messages:
        conversation_history.append({
            "role": msg["role"],  
            "content": msg["content"]
        })

    ai_response = await get_ai_response(message.content, conversation_history)

    bot_message = {
        "topicId": message.topicId,
        "userId": str(current_user["_id"]),
        "role": "bot",
        "content": ai_response,
        "createdAt": datetime.utcnow()
    }
    messages_collection.insert_one(bot_message)
    
    return {
        "id": str(result.inserted_id),
        "message": message.content,
        "response": ai_response,
        "role": "user"
    }

@router.get("/{topic_id}")
def get_messages(topic_id: str, current_user: dict = Depends(get_current_user)):
    if not ObjectId.is_valid(topic_id):
        raise HTTPException(status_code=400, detail="Invalid topic ID")

    topic = topics_collection.find_one({"_id": ObjectId(topic_id), "userId": str(current_user["_id"])})
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found or not authorized")

    messages_cursor = messages_collection.find({"topicId": topic_id}).sort("createdAt", 1)
    messages = []
    for msg in messages_cursor:
        messages.append({
            "id": str(msg["_id"]),
            "role": msg["role"],
            "content": msg["content"],
            "createdAt": msg["createdAt"]
        })

    return {"topic": topic["name"], "messages": messages}
