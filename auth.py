import os
from dotenv import load_dotenv
from jose import JWSError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def hash_password(password:str)-> str:
    return pwd_context.hash(password)

def verify_password(plain_password:str, hashed_password:str)-> str:
    return pwd_context.verify(plain_password,hashed_password)

def create_access_token(data:dict, expires_delta:timedelta=None)-> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token:str)-> str| None:
    try:
        payload= jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        username : str = payload.get("sub")
        if username is None:
            return  None
        return  username
    except JWSError as e:
        print("Token Is Invalid: ", e)
        return None