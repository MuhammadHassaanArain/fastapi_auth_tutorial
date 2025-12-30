from typing import ClassVar
from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    username : str = Field(...,min_length=3, max_length=20)
    password : str = Field(..., min_length=8)
    class Config:
        json_schema_extra  :ClassVar[dict] = {
            "example":{
                "username":"Hassaan",
                "password":"mypassword123"
            }
        }
class Token(BaseModel):
    access_token : str
    token_type : str

    class Config:
        json_schema_extra :ClassVar[dict]= {
            "example":{
                "access_token":"dnebfrufrf.frf.rfrfr",
                "token_type":"bearer"
            }
        }
class UserResponse(BaseModel):
    username:str
    json_schema_extra:ClassVar[dict]={
        "example":{
            "username":"Hassaan"
        }
    }








class ProductCreate(BaseModel):
    name:str=Field(...,min_length=1, max_length=100)
    description : str = Field(...,max_length=500)
    price : float= Field(...,gt=0)

    class Config:
        json_schema_extra = {
            "example": {
                "name": "iPhone 15",
                "description": "Latest iPhone with amazing features",
                "price": 999.99
            }
        }



class Product(BaseModel):
    id:int
    name:str
    description:str
    price:float
    owner:str
    class Config:
        json_schema_extra = {
             "example": {
                "id": 1,
                "name": "iPhone 15",
                "description": "Latest iPhone with amazing features",
                "price": 999.99,
                "owner": "hamzah"
            }
        }