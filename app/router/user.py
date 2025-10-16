from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.utils.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[UserRead])
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()


@router.post("/", response_model=UserRead)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    # check for pre-existing email
    existing = await db.execute(select(User).where(User.email == user.email))
    if existing.scalar():
        raise HTTPException(status_code=400, detail="Email already registered")

    # hash password
    pw_hash = hash_password(user.password)

    new_user = User(name=user.name, email=user.email, password=pw_hash)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user
