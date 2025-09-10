from fastapi import Request, HTTPException
from bson import ObjectId
from jose import jwt, JWTError
from db.connection import users_collection

SECRET_KEY=""
ALGORITHM=""

def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = users_collection.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    stored_token = user.get("token")
    if stored_token != token:
        raise HTTPException(status_code=401, detail="Token is invalid or expired")

    return user
