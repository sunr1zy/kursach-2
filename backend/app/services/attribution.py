# app/services/attribution.py
from __future__ import annotations

from datetime import datetime
from typing import Set, Dict

from sqlalchemy import select, and_, or_, cast
from sqlalchemy.types import Text
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import (
    PartnerAttribution,   # правила партнёра (промокоды/UTM)
    UserAccount,          # пользователи (account.user_account)
    PromoCode,            # справочник промокодов (account.promocode)
    PaymentInfo,          # подписки/платёжки (account.payment_info)
    PaymentLK,            # токены (account.payment_lk)
    Currency,             # справочник валют (account.currency)
)
from .currency import CurrencyConverter  # конвертация в RUB по курсам ЦБ

PAID_STATUS = 5

async def resolve_partner_user_ids_split(
    session: AsyncSession, partner_id: int
) -> tuple[set[int], set[int], set[int]]:

    res = await session.execute(
        select(PartnerAttribution).where(PartnerAttribution.partner_id == partner_id)
    )
    attrs = res.scalars().all()

    promo_codes = {a.promo_code for a in attrs if a.promo_code}
    utm_tags    = [a.utm_tag for a in attrs if a.utm_tag]

    # юзеры по промокоду
    promo_ids: set[int] = set()
    if promo_codes:
        q = await session.execute(
            select(PaymentInfo.id_user_account).distinct()
            .join(PromoCode, PromoCode.id == PaymentInfo.id_promocode)
            .where(PromoCode.code.in_(list(promo_codes)))
        )
        promo_ids = {row[0] for row in q.all()}

    # юзеры по utm
    utm_ids: set[int] = set()
    if utm_tags:
        conds = [cast(UserAccount.utm, Text).ilike(f"%{tag}%") for tag in utm_tags]
        where_clause = or_(*conds) if len(conds) > 1 else conds[0]
        q = await session.execute(select(UserAccount.id).where(where_clause))
        utm_ids = {row[0] for row in q.all()}

    utm_only = utm_ids - promo_ids
    all_ids  = promo_ids | utm_only
    return promo_ids, utm_only, all_ids

# подсчет всех метрик
async def _stats_for_users(session: AsyncSession, user_ids: set[int]):

    if not user_ids:
        return {
            "users_attributed": 0,
            "payers_count": 0,
            "total_revenue_rub": 0.0,
            "revenue_subscriptions_rub": 0.0,
            "revenue_tokens_rub": 0.0,
            "first_payments_count": 0,
            "timeline": [],
        }

    # все оплаченные подписки
    q_sub = await session.execute(
        select(
            PaymentInfo.id_user_account,
            PaymentInfo.amount,
            Currency.code,
            PaymentInfo.date_start,
        )
        .join(Currency, Currency.id == PaymentInfo.id_currency, isouter=True)
        .where(
            and_(
                PaymentInfo.id_user_account.in_(user_ids),
                PaymentInfo.id_ckassa_payment_status == PAID_STATUS,
            )
        )
    )
    subs = q_sub.all()

    # все оплаченные токены
    q_tok = await session.execute(
        select(
            PaymentLK.id_user_account,
            PaymentLK.amount,
            Currency.code,
            PaymentLK.date_start,
        )
        .join(Currency, Currency.id == PaymentLK.id_currency, isouter=True)
        .where(
            and_(
                PaymentLK.id_user_account.in_(user_ids),
                PaymentLK.id_payment_status == PAID_STATUS,
            )
        )
    )
    toks = q_tok.all()

    payers: Set[int] = set()
    revenue_sub = 0.0
    revenue_tok = 0.0
    timeline: Dict[str, float] = {}

    for uid, amount, currency_code, dt in subs:
        payers.add(uid)
        rub = CurrencyConverter.to_rub(float(amount), (currency_code or "RUB"), dt or datetime.utcnow())
        revenue_sub += rub
        if dt:
            key = dt.strftime("%Y-%m-%d")
            timeline[key] = timeline.get(key, 0.0) + rub

    for uid, amount, currency_code, dt in toks:
        payers.add(uid)
        rub = CurrencyConverter.to_rub(float(amount), (currency_code or "RUB"), dt or datetime.utcnow())
        revenue_tok += rub
        if dt:
            key = dt.strftime("%Y-%m-%d")
            timeline[key] = timeline.get(key, 0.0) + rub

    # первая оплата
    first_by_uid: Dict[int, datetime] = {}
    for uid, _, _, dt in subs + toks:
        if not dt:
            continue
        prev = first_by_uid.get(uid)
        if prev is None or dt < prev:
            first_by_uid[uid] = dt

    return {
        "users_attributed": len(user_ids),
        "payers_count": len(payers),
        "total_revenue_rub": round(revenue_sub + revenue_tok, 2),
        "revenue_subscriptions_rub": round(revenue_sub, 2),
        "revenue_tokens_rub": round(revenue_tok, 2),
        "first_payments_count": len(first_by_uid),
        "timeline": [
            {"date": datetime.strptime(k, "%Y-%m-%d"), "amount_rub": round(v, 2)}
            for k, v in sorted(timeline.items())
        ],
    }


async def partner_stats_bundle(session: AsyncSession, partner_id: int):
    promo_ids, utm_only_ids, all_ids = await resolve_partner_user_ids_split(
        session, partner_id
    )

    overall = await _stats_for_users(session, all_ids)
    by_promo = await _stats_for_users(session, promo_ids) if promo_ids else None
    by_utm   = await _stats_for_users(session, utm_only_ids) if utm_only_ids else None

    data = dict(overall)
    data["by_promo"] = by_promo
    data["by_utm"] = by_utm
    return data
