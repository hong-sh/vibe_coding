"""User authentication API endpoints."""
from datetime import timedelta

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import AdminUser, CurrentUser, DBSession
from app.core.config import get_settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.models import User
from app.schemas.schemas import Token, UserCreate, UserLogin, UserResponse

settings = get_settings()

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/login",
    response_model=Token,
    summary="User login",
)
async def login(
    login_data: UserLogin,
    db: DBSession,
) -> Token:
    """Authenticate user and return JWT token."""
    result = await db.execute(
        select(User).where(User.username == login_data.username)
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    roles = user.roles.get("roles", []) if user.roles else []
    access_token = create_access_token(
        data={"sub": user.username, "roles": roles},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    
    return Token(access_token=access_token)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
)
async def register(
    user_data: UserCreate,
    db: DBSession,
) -> UserResponse:
    """Register a new user."""
    # Check if username exists
    result = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )
    
    # Check if email exists
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Create user
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        roles={"roles": ["DEVELOPER"]},
    )
    db.add(user)
    await db.flush()
    
    roles = user.roles.get("roles", []) if user.roles else []
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        roles=roles,
        created_at=user.created_at,
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user info",
)
async def get_current_user_info(
    current_user: CurrentUser,
) -> UserResponse:
    """Get information about the currently authenticated user."""
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        is_active=current_user.is_active,
        roles=roles,
        created_at=current_user.created_at,
    )


@router.put(
    "/{user_id}/roles",
    response_model=UserResponse,
    summary="Update user roles (admin only)",
)
async def update_user_roles(
    user_id: str,
    roles: list[str],
    admin_user: AdminUser,
    db: DBSession,
) -> UserResponse:
    """Update roles for a user. Requires admin privileges."""
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    
    # Validate roles
    valid_roles = {"ADMIN", "DEVELOPER", "VIEWER"}
    for role in roles:
        if role not in valid_roles:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {role}. Valid roles: {valid_roles}",
            )
    
    user.roles = {"roles": roles}
    await db.flush()
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        roles=roles,
        created_at=user.created_at,
    )


@router.get(
    "",
    response_model=list[UserResponse],
    summary="List all users (admin only)",
)
async def list_users(
    admin_user: AdminUser,
    db: DBSession,
    limit: int = 50,
    offset: int = 0,
) -> list[UserResponse]:
    """List all users. Requires admin privileges."""
    result = await db.execute(
        select(User).limit(limit).offset(offset)
    )
    users = result.scalars().all()
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            roles=user.roles.get("roles", []) if user.roles else [],
            created_at=user.created_at,
        )
        for user in users
    ]
