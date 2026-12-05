
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class EventType(str, Enum):
    CALL_STARTED = "call_started"
    USER_MESSAGE = "user_message"
    AGENT_RESPONSE = "agent_response"
    TOOL_CALL = "tool_call"
    CONSENT_GIVEN = "consent_given"
    AUTHENTICATION_SUCCESS = "authentication_success"
    CALL_ENDED = "call_ended"


class CallEvent(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    event_id: str = Field(min_length=1)
    call_id: str = Field(min_length=1)
    event_type: EventType
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    speaker: str | None = None
    content: str | None = None

    tool_name: str | None = None
    tool_arguments: dict[str, Any] = Field(default_factory=dict)

    metadata: dict[str, Any] = Field(default_factory=dict)


class CallRecord(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    call_id: str = Field(min_length=1)
    agent_id: str = Field(min_length=1)
    customer_id: str | None = None

    started_at: datetime
    ended_at: datetime | None = None

    events: list[CallEvent] = Field(default_factory=list)
