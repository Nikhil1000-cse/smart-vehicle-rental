from fastapi import APIRouter, HTTPException, status, Depends
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.user_schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    Token
)
from fastapi.security import OAuth2PasswordRequestForm
from app.services.auth_services import (
    register_user,
    login_user,
    update_owner_profile,
)
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Form,
    UploadFile,
    File,
)



router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/register",
    response_model=UserResponse,
    status_code= status.HTTP_201_CREATED
)

async def register(user: UserCreate):

    new_user = await register_user(user)

    if new_user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already Registered"
        )
    
    return new_user

@router.post(
    "/login",
    response_model=Token
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    token = await login_user(form_data)

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return token


@router.get(
    "/me",
    response_model=UserResponse
)
async def current_user(
    user=Depends(get_current_user)
):

    return user

@router.put("/profile")
async def owner_profile(
    full_name: str = Form(...),
    phone: str = Form(""),
    city: str = Form(...),
    about: str = Form(""),

    profile_image: UploadFile | None = File(None),
    cover_image: UploadFile | None = File(None),

    current_user=Depends(get_current_user),
):

    # ==========================================================
    # ONLY OWNER CAN UPDATE OWNER PROFILE
    # ==========================================================

    if current_user["role"] != "owner":

        raise HTTPException(
            status_code=403,
            detail="Only vehicle owners can update this profile."
        )

    # ==========================================================
    # UPDATE PROFILE
    # ==========================================================

    try:

        user = await update_owner_profile(
            user_id=current_user["id"],
            full_name=full_name,
            phone=phone,
            profile_image=profile_image,
            cover_image=cover_image,
            city=city,
            about=about,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    # ==========================================================
    # USER NOT FOUND
    # ==========================================================

    if not user:

        raise HTTPException(
            status_code=404,
            detail="Owner profile not found."
        )

    return {
        "success": True,
        "message": "Profile updated successfully.",
        "data": user,
    }