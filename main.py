from fastapi import FastAPI, HTTPException, Depends, Request,status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from model import UserCreate, Token, UserResponse                      
from auth import hash_password, verify_password,create_access_token, verify_token

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from model import ProductCreate, Product



app = FastAPI(
    title="E-Commerce API",
    description="A secure API - we'll add authentication soon!",
    version="1.0.0"
)



limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
fake_user_db = {}
fake_products_db = {}
product_id_counter = 1

@app.get("/")
def read_root():
    """Welcome endpoint - our first API route!"""
    return {
        "message": "Welcome to E-Commerce API",
        "docs": "/docs",
        "endpoints": {
            "signup": "/signup",
            "login": "/login",
            "me": "/users/me"
        }
    }

@app.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(user:UserCreate):
    if user.username in fake_user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    hashed_password = hash_password(password=user.password)
    fake_user_db[user.username] = {
        "username":user.username,
        "hashed_password":hashed_password
    }
    return UserResponse(username=user.username)

@app.post("/login", response_model=Token)
def login(form_data:OAuth2PasswordRequestForm= Depends()):
    user = fake_user_db.get(form_data.username)
    if not user:
      raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub":user["username"]})
    return Token(access_token=access_token, token_type="bearer")

def get_current_user(token:str=Depends(oauth2_scheme))-> dict:
    username = verify_token(token)
    if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    user = fake_user_db.get(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@app.get("/users/me", response_model=UserResponse)
def read_user_me(current_user:dict= Depends(get_current_user)):
    return UserResponse(username=current_user["username"])

@app.get("/protected")
def protected_route(current_user:dict=Depends(get_current_user)):
    return {
        "message": f"Hello {current_user['username']}, you are authenticated!",
        "status": "protected route accessed successfully"
    }

@app.post("/products", response_model= Product, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def create_product(request:Request, product:ProductCreate, current_user:dict = Depends(get_current_user)):
    global product_id_counter
    new_product = {
        "id" : product_id_counter,
        "name":product.name,
        "description":product.description,
        "price":product.price,
        "owner":current_user["username"]
    }
    fake_products_db[product_id_counter] = new_product
    product_id_counter += 1

    return Product(**new_product)


@app.get("/products", response_model=list[Product])
def get_products():
    return [Product(**product) for product in fake_products_db.values()]


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id:int):
    product = fake_products_db.get(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return Product(**product)