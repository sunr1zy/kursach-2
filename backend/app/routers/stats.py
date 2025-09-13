from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..deps import current_partner
from ..schemas import StatsSummary
from ..services.attribution import partner_stats_bundle

router = APIRouter(prefix="/stats", tags=["stats"])

@router.post("/summary", response_model=StatsSummary)
async def summary(
    partner = Depends(current_partner),
    session: AsyncSession = Depends(get_session),
):
    data = await partner_stats_bundle(session, partner.id)
    return {"partner_id": partner.id, **data}
