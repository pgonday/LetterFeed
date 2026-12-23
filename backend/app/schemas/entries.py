import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict


def _to_utc(value: datetime.datetime) -> datetime.datetime:
    """Convert to UTC. SQLite drops the offset, so a naive value is already UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=datetime.UTC)
    return value.astimezone(datetime.UTC)


UtcDatetime = Annotated[datetime.datetime, AfterValidator(_to_utc)]


class EntryBase(BaseModel):
    """Base schema for an entry."""

    subject: str
    body: str
    message_id: str
    received_at: UtcDatetime | None = None


class EntryCreate(EntryBase):
    """Schema for creating a new entry."""

    pass


class Entry(EntryBase):
    """Schema for retrieving an entry with its ID and newsletter ID."""

    id: str
    newsletter_id: str
    received_at: UtcDatetime

    model_config = ConfigDict(from_attributes=True)
