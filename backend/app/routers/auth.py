from fastapi import APIRouter, HTTPException, Depends, status
import bcrypt
from app.schemas.auth import UserCreate, UserLogin, Token, UserResponse
from app.models.user import UserInDB
from app.utils.jwt_utils import create_access_token, create_refresh_token
from app.database import get_db, get_redis
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

def verify_password(plain_password, hashed_password):
    if isinstance(hashed_password, str):
        hashed_password = hashed_password.encode('utf-8')
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password)

def get_password_hash(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate):
    try:
        print("Received password:", user.password)
        print("Password length:", len(user.password))
        
        if len(user.password.encode("utf-8")) > 72:
            raise HTTPException(
                status_code=400,
                detail="Password must be under 72 bytes"
            )
            
        db = get_db()
        existing_user = await db.users.find_one({"email": user.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        hashed_password = get_password_hash(user.password)
        user_model = UserInDB(email=user.email, hashed_password=hashed_password)
        
        result = await db.users.insert_one(user_model.model_dump(by_alias=True, exclude={"id"}))
        
        return UserResponse(
            id=str(result.inserted_id),
            email=user.email,
            is_active=True
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during registration")

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin):
    db = get_db()
    user = await db.users.find_one({"email": user_credentials.email})
    
    if not user or not verify_password(user_credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": str(user["_id"])})
    refresh_token = create_refresh_token(data={"sub": str(user["_id"])})
    
    # Optional: Store refresh token hash in Redis for revoking
    # redis = get_redis()
    # await redis.setex(f"refresh_token:{user['_id']}", ... )
    
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user["_id"]),
        email=current_user["email"],
        is_active=current_user["is_active"]
    )
