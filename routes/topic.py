from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from models.topic import TopicCreate
from utils.authMiddleware import get_current_user
from db.connection import topics_collection
from datetime import datetime

router = APIRouter(prefix="/topics", tags=["Topics"])


@router.post("/")
def create_topic(topic: TopicCreate, current_user: dict = Depends(get_current_user)):
    topic_dict = {
        "userId": str(current_user["_id"]),
        "name": topic.name,
        "createdAt": datetime.utcnow() 
    }
    result = topics_collection.insert_one(topic_dict)
    return {"id": str(result.inserted_id), "name": topic.name, "message": "Topic created successfully"}


@router.delete("/{topic_id}")
def delete_topic(topic_id: str, current_user: dict = Depends(get_current_user)):

    if not ObjectId.is_valid(topic_id):
        raise HTTPException(status_code=400, detail="Invalid topic ID format")

    topic = topics_collection.find_one({"_id": ObjectId(topic_id)})
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    if topic["userId"] != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Not authorized to delete this topic")

    topics_collection.delete_one({"_id": ObjectId(topic_id)})
    return {"message": "Topic deleted successfully"}

@router.get("/")
def get_all_topics(current_user: dict = Depends(get_current_user)):
    topics_cursor = topics_collection.find({"userId": str(current_user["_id"])}).sort("createdAt", -1)

    topics = []
    for topic in topics_cursor:
        topics.append({
            "id": str(topic["_id"]),
            "name": topic["name"],
            "createdAt": topic.get("createdAt")
        })

    return {"topics": topics}
