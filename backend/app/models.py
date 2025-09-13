from sqlalchemy import (
    BigInteger, DateTime, ForeignKey, Integer, Numeric, String, Text, Boolean
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from .database import Base

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "account"}
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime)


class UserAccount(Base):
    __tablename__ = "user_account"
    __table_args__ = {"schema": "account"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)   # ключ во всех связях
    utm: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # полный UTM/фрагмент


class PromoCode(Base):
    __tablename__ = "promocode"
    __table_args__ = {"schema": "account"}

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)  # читаемый код промо

# подписки из paymentinfo
class PaymentInfo(Base):
    __tablename__ = "payment_info"
    __table_args__ = {"schema": "account"}

    id: Mapped[int] = mapped_column(primary_key=True)

    id_user_account: Mapped[int] = mapped_column(
        ForeignKey("account.user_account.id")
    )
    id_promocode: Mapped[int | None] = mapped_column(
        ForeignKey("account.promocode.id")
    )

    amount: Mapped[Numeric] = mapped_column(Numeric(18, 2))
    id_tariff: Mapped[int | None] = mapped_column(Integer)
    id_company: Mapped[int | None] = mapped_column(Integer)
    id_currency: Mapped[int | None] = mapped_column(Integer)     # ссылка на account.currency.id
    id_ckassa_payment_status: Mapped[int] = mapped_column(Integer)
    payment_number: Mapped[str | None] = mapped_column(String(255))
    is_yookassa: Mapped[bool | None] = mapped_column(Boolean)
    bonus_used: Mapped[bool | None] = mapped_column(Boolean)
    date_start: Mapped[DateTime | None] = mapped_column(DateTime)
    date_end: Mapped[DateTime | None] = mapped_column(DateTime)

#разовые покупки токено из paymentlk
class PaymentLK(Base):
    __tablename__ = "payment_lk"
    __table_args__ = {"schema": "account"}

    id: Mapped[int] = mapped_column(primary_key=True)

    id_user_account: Mapped[int] = mapped_column(
        ForeignKey("account.user_account.id")
    )

    amount: Mapped[Numeric] = mapped_column(Numeric(18, 2))
    id_payment_status: Mapped[int] = mapped_column(Integer)
    id_currency: Mapped[int | None] = mapped_column(Integer)      # account.currency.id
    tokens_amount: Mapped[Numeric | None] = mapped_column(Numeric(18, 2))
    payment_number: Mapped[str | None] = mapped_column(String(255))
    date_start: Mapped[DateTime | None] = mapped_column(DateTime)
    bonus_used: Mapped[bool | None] = mapped_column(Boolean)


# учетка партнера
class Partner(Base):
    __tablename__ = "partners"
    __table_args__ = {"schema": "analytics"}
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

# связь партнера с атрибутами
class PartnerAttribution(Base):
    __tablename__ = "partner_attributions"
    __table_args__ = {"schema": "analytics"}
    id: Mapped[int] = mapped_column(primary_key=True)
    partner_id: Mapped[int] = mapped_column(ForeignKey("partners.id", ondelete="CASCADE"))
    promo_code: Mapped[str | None] = mapped_column(String(64), nullable=True)    # сопоставляется с account.promocode.code
    utm_tag: Mapped[str | None] = mapped_column(String(255), nullable=True)      # ищем по ILIKE %tag%

    partner_id: Mapped[int] = mapped_column(
        ForeignKey("analytics.partners.id", ondelete="CASCADE")
    )

# справочник валют 
class Currency(Base):
    __tablename__ = "currency"
    __table_args__ = {"schema": "account"}

    id: Mapped[int] = mapped_column(primary_key=True) 
    code: Mapped[str] = mapped_column(String(8))
