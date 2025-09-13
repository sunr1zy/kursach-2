from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


from ..database import get_session
from ..schemas import PartnerCreate, PartnerOut, AttributionCreate
from ..models import Partner, PartnerAttribution
from ..auth import hash_password, create_token
from ..deps import admin_required


router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/partners", response_model=PartnerOut)
async def create_partner(payload: PartnerCreate, session: AsyncSession = Depends(get_session), admin = Depends(admin_required)):
    q = await session.execute(select(Partner).where(Partner.email == payload.email))
    if q.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already exists")
    p = Partner(name=payload.name, email=payload.email, password_hash=hash_password(payload.password), is_admin=payload.is_admin)
    session.add(p)
    await session.commit()
    await session.refresh(p)
    return p


@router.get("/partners", response_model=list[PartnerOut])
async def list_partners(session: AsyncSession = Depends(get_session), admin = Depends(admin_required)):
    q = await session.execute(select(Partner))
    return q.scalars().all()


@router.post("/partners/attributions")
async def add_attribution(payload: AttributionCreate, session: AsyncSession = Depends(get_session), admin = Depends(admin_required)):
    if not payload.promo_code and not payload.utm_tag:
        raise HTTPException(status_code=400, detail="Provide promo_code or utm_tag")
    attr = PartnerAttribution(partner_id=payload.partner_id, promo_code=payload.promo_code, utm_tag=payload.utm_tag)
    session.add(attr)
    await session.commit()
    return {"ok": True}