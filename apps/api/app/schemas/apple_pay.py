from datetime import date, datetime, timezone, timedelta
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, allow_inf_nan=False)


class IncomingTransaction(Input):
    eventId: UUID
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: Literal['BRL']
    merchant: str | None = Field(default=None, min_length=1, max_length=200)
    cardReference: str | None = Field(default=None, min_length=1, max_length=80, pattern=r'^[a-zA-Z0-9_-]+$')
    occurredAt: AwareDatetime
    source: Literal['apple_pay']

    @field_validator('amount', mode='before')
    @classmethod
    def numeric_amount(cls, value):
        if isinstance(value, bool):
            raise ValueError('Invalid amount')
        return value

    @field_validator('occurredAt')
    @classmethod
    def sensible_date(cls, value):
        if value.year < 2000 or value > datetime.now(timezone.utc) + timedelta(days=1):
            raise ValueError('Invalid occurrence date')
        return value


class TokenRequest(Input):
    expiresInDays: int | None = Field(default=90, ge=1, le=365)


class SettingsUpdate(Input):
    enabled: bool | None = None
    defaultCategoryId: int | None = Field(default=None, gt=0)
    defaultReference: str | None = Field(default=None, max_length=80)


class MappingInput(Input):
    accountId: int | None = Field(default=None, gt=0)
    cardId: int | None = Field(default=None, gt=0)

    @model_validator(mode='after')
    def one_target(self):
        if (self.accountId is None) == (self.cardId is None):
            raise ValueError('Choose exactly one account or credit card')
        return self


class ConnectionTest(Input):
    cardReference: str | None = Field(default=None, max_length=80)


class ImportedEdit(Input):
    amount: Decimal | None = Field(default=None, gt=0, max_digits=18, decimal_places=2)
    description: str | None = Field(default=None, min_length=1, max_length=500)
    categoryId: int | None = Field(default=None, gt=0)
    occurredOn: date | None = None
    saveRule: bool = False

    @model_validator(mode='after')
    def required_values(self):
        for key in ('amount', 'description', 'occurredOn'):
            if key in self.model_fields_set and getattr(self, key) is None:
                raise ValueError('Cannot clear required fields')
        if self.saveRule and not self.categoryId:
            raise ValueError('Choose a category for the rule')
        return self
