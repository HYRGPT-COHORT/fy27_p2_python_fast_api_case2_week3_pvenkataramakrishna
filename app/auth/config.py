import os

from pwdlib import PasswordHash

JWT_SECRET_KEY=os.environ.get("JWT_SECRET_KEY", "my-secret-key")
JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256") 
ACCESS_TOKEN_EXPIRY_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRY_MINUTES","15"))
PASSWORD_HASHER =PasswordHash.recommended()