from fastapi import APIRouter, Depends, HTTPException, status,Response, Request
from models.user import UserCreate, UserLogin
from utils.authMiddleware import get_current_user
from db.connection import db, users_collection
from bson import ObjectId
import bcrypt
from jose import jwt, JWTError
from datetime import datetime, timedelta

router = APIRouter(prefix="/auth",tags=["Auth"])



def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/signup")
def signup(user: UserCreate,response: Response ):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = bcrypt.hashpw(user.password.encode("utf-8"), bcrypt.gensalt())

    user_dict = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password.decode("utf-8")
    }
    result = users_collection.insert_one(user_dict)
    user_id = str(result.inserted_id)

    token = create_access_token({"id": user_id})

    users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"token": token}}
    )

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60*60,  
        secure=False,   
        samesite="lax"
    )

    return {"id": user_id, "email": user.email, "message": "User created successfully"}

@router.post("/login")
def login(user: UserLogin, response: Response):

    db_user = users_collection.find_one({"email": user.email})
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    if not bcrypt.checkpw(user.password.encode("utf-8"), db_user["password"].encode("utf-8")):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token({"id": str(db_user["_id"])})

    users_collection.update_one(
        {"_id": db_user["_id"]},
        {"$set": {"token": token}}
    )

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60*60, 
        secure=False,   
        samesite="lax"
    )

    return {
        "id": str(db_user["_id"]),
        "email": db_user["email"],
        "message": "Login successful"
    }


@router.get("/me")
def get_user_details(current_user: dict = Depends(get_current_user)):
    user_data = {
        "id": str(current_user["_id"]),
        "name": current_user["name"],
        "email": current_user["email"],
        "token": current_user.get("token")
    }
    return {"user": user_data}


@router.post("/logout")
def logout(current_user: dict = Depends(get_current_user), response: Response = Response()):
    users_collection.update_one(
        {"_id": ObjectId(current_user["_id"])},
        {"$unset": {"token": ""}}
    )

    response.delete_cookie(key="access_token")

    return {"message": "Logout successful"}
