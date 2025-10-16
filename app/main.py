from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.router import user


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(user.router)
