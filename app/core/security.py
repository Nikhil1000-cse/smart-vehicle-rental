from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from jose import JWTError, jwt, ExpiredSignatureError
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(
        plain_password: str,
        hashed_password: str
) -> bool:
    
    return pwd_context.verify(
        plain_password,
        hashed_password
    )

def create_access_token(data: dict):
    to_encode = data.copy()\
    
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def verify_access_token(token: str):

    print("=" * 60)
    print("TOKEN RECEIVED:")
    print(token)
    print("=" * 60)

    # Read claims WITHOUT verification
    claims = jwt.get_unverified_claims(token)

    print("UNVERIFIED CLAIMS:")
    print(claims)

    print("CURRENT UTC:", datetime.now(timezone.utc))
    print("CURRENT TIMESTAMP:", datetime.now(timezone.utc).timestamp())
    print("EXP:", claims.get("exp"))
    print("=" * 60)

    claims = jwt.get_unverified_claims(token)

    print("=" * 60)
    print("EXP:", claims["exp"])
    print("NOW:", datetime.now(timezone.utc).timestamp())
    print("Difference:", claims["exp"] - datetime.now(timezone.utc).timestamp())
    print("=" * 60)

    try:

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        print("TOKEN DECODED:")
        print(payload)

        return payload

    except ExpiredSignatureError as e:

        print("TOKEN EXPIRED")
        print(e)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expired token"
        )

    except JWTError as e:

        print("JWT ERROR")
        print(type(e))
        print(e)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )