import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from app.core.security import read_token
from app.db.session import get_db
from app.models.tables import User

bearer = OAuth2PasswordBearer(tokenUrl="/api/v1/login")

def require(*roles):
    def check(token: str = Depends(bearer), db=Depends(get_db)):
        try:
            email = read_token(token)
        except jwt.InvalidTokenError:
            raise HTTPException(401, "Invalid or expired token")
        user = db.scalar(select(User).where(User.email == email))
        if not user:
            raise HTTPException(401, "Unknown user")
        if user.role not in roles:
            raise HTTPException(403, "Not allowed for your role")
        return user
    return check
