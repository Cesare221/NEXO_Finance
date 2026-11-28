from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Integer, JSON, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ApplePayIntegration(Base):
    __tablename__ = 'apple_pay_integrations'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    token_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    default_category_id: Mapped[int | None] = mapped_column(ForeignKey('categories.id', ondelete='SET NULL'))
    default_reference: Mapped[str | None] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_sync_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ApplePayMapping(Base):
    __tablename__ = 'apple_pay_mappings'
    __table_args__ = (
        UniqueConstraint('integration_id', 'external_reference', name='uq_apple_pay_mapping'),
        CheckConstraint('(account_id IS NULL) <> (card_id IS NULL)', name='ck_apple_pay_mapping_target'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    integration_id: Mapped[int] = mapped_column(ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), index=True)
    external_reference: Mapped[str] = mapped_column(String(80))
    account_id: Mapped[int | None] = mapped_column(ForeignKey('financial_accounts.id', ondelete='CASCADE'))
    card_id: Mapped[int | None] = mapped_column(ForeignKey('credit_cards.id', ondelete='CASCADE'))


class ApplePayCategoryRule(Base):
    __tablename__ = 'apple_pay_category_rules'
    __table_args__ = (UniqueConstraint('integration_id', 'merchant_key', name='uq_apple_pay_category_rule'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    integration_id: Mapped[int] = mapped_column(ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), index=True)
    merchant_key: Mapped[str] = mapped_column(String(200))
    category_id: Mapped[int] = mapped_column(ForeignKey('categories.id', ondelete='CASCADE'))


class ApplePayEvent(Base):
    __tablename__ = 'apple_pay_events'
    __table_args__ = (UniqueConstraint('integration_id', 'external_id', name='uq_apple_pay_event'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    integration_id: Mapped[int] = mapped_column(ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), index=True)
    external_id: Mapped[str] = mapped_column(String(36))
    payload_hash: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    occurred_on: Mapped[date] = mapped_column(Date, index=True)
    card_reference: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), default='pending')
    # The ledger holds the foreign key to this event; this ID is an audit snapshot.
    transaction_id: Mapped[int | None] = mapped_column(Integer)
    review_required: Mapped[bool] = mapped_column(Boolean, default=False)
    error_code: Mapped[str | None] = mapped_column(String(40))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
