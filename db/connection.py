from pymongo import MongoClient

mongoUri = ""
db_name = "aiChatBot"

#Connect to MongoDB
client = MongoClient(mongoUri)
db = client[db_name]


#Collections
users_collection = db["users"]
topics_collection = db["topics"]
messages_collection = db["messages"]