from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text


from .config import settings
from .database import get_session, Base, engine
from .models import Partner, PartnerAttribution
from .auth import verify_password, create_token, hash_password
from .schemas import LoginRequest, Token
from .routers import admin as admin_router
from .routers import stats as stats_router


app = FastAPI(title=settings.PROJECT_NAME, openapi_url=f"{settings.API_PREFIX}/openapi.json")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE SCHEMA IF NOT EXISTS analytics"))
        await conn.run_sync(
            Base.metadata.create_all,
            tables=[Partner.__table__, PartnerAttribution.__table__],
        )
    async_session = get_session()
    async for session in async_session:
        q = await session.execute(
            select(Partner).where(Partner.is_admin.is_(True))
        )
        if not q.scalar_one_or_none():
            admin = Partner(
                name="Admin",
                email="admin@example.com",
                password_hash=hash_password("admin"),
                is_admin=True,
            )
            session.add(admin)
            await session.commit()
        break

@app.post(f"{settings.API_PREFIX}/auth/login", response_model=Token)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_session)):
    q = await session.execute(select(Partner).where(Partner.email == payload.email))
    partner = q.scalar_one_or_none()
    if not partner or not verify_password(payload.password, partner.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(partner.id, partner.is_admin)
    return {"access_token": token}


app.include_router(admin_router.router, prefix=settings.API_PREFIX)
app.include_router(stats_router.router, prefix=settings.API_PREFIX)