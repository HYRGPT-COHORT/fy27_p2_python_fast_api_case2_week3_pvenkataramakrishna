from pydantic import BaseModel,ConfigDict,EmailStr,field_validator

USER_ROLE="customer"
ADMIN_ROLE="admin"
SUPPORT_ROLE="support"
VALID_ROLES={USER_ROLE,ADMIN_ROLE,SUPPORT_ROLE}

class UserRegister(BaseModel):
    name: str
    email : EmailStr
    role:str 
    password : str
    mobile: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Name cannot be Empty")
        return value.strip()

    @field_validator("password")
    @classmethod
    def password_min_length(cls, value: str) -> str:
        if len(value) <= 8:
            raise ValueError("Password must be at least 8 characters long")
        return value

    @field_validator("mobile")
    @classmethod
    def mobile_valid(cls , value:str) -> str:
        if not value.isdigit() or not (10 == len(value)):
            raise ValueError("Mobile must be numeric and 10-15 digits long")
        return value

class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role:str
    mobile: str

class Token(BaseModel):
   access_token :str
   token_type:str='bearer'
 
class TokenData(BaseModel):
   user_id:int | None=None

class LoginResponse(BaseModel):
    message: str
    user: UserRead