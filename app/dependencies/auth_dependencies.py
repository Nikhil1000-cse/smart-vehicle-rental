from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.services.auth_services import get_current_user_service
from app.core.security import verify_access_token

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


async def get_current_user(
    token: str = Depends(oauth2_scheme)
):
    print("TOKEN:", token)
    payload = verify_access_token(token)
    print("PAYLOAD:", payload)

    user = await get_current_user_service(
        payload["sub"]
    )

    return user


async def get_current_admin(
    current_user=Depends(get_current_user)
):
    print("=" * 50)
    print("CURRENT USER:", current_user)
    print("ROLE:", current_user.get("role"))
    print("TYPE:", type(current_user.get("role")))
    print("=" * 50)

    if str(current_user.get("role")).strip().lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required."
        )

    return current_user