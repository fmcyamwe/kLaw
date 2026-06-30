"""Pydantic models matching frontend expectations."""

import copy
import re
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator
from dataclasses import dataclass

_CHANNEL_VALUE_KEYS = (
    "sms",
    "call",
    "voicemail"
)

_SEQUENCEL_VALUE_KEYS = (
    "followup",
    "winback",
    "review_request",
    "seasonal"
)

#entities{ customer_ref, job_ref, equipment_ref }
@dataclass
class Entities:
    customer_ref: str
    job_ref:str
    equipment_ref:str

#id, channel(call|sms|voicemail), direction, participants[], transcript, duration, sentiment_score, intents[], entities{ customer_ref, job_ref, equipment_ref }, urgency, outcome, agent_handled(bool), recorded_at }
@dataclass
class Conversation:
    id: str
    channel: Literal["call","sms","voicemail"]
    direction:str 
    participants:list[str]
    transcript: str
    duration: str
    duration: float
    sentiment_score: str 
    intents: list[str]
    entities: {Entities}
    urgency: str
    outcome: str
    agent_handled: bool
    recorded_at: str

#{ id, source, contact, intent, qualification_score, quoted_amount, status, last_touch_at, next_action }
@dataclass
class Lead:
    id: str # huh no complains when no str and it's identity of object?!?
    source: str
    contact: str 
    intent: str
    qualification_score: int
    quoted_amount: float
    status: str
    last_touch_at: str
    next_action: str

#{ id, type(followup|winback|review_request|seasonal), trigger_rule, steps[{ delay, channel, template, condition }], enrollees[] }
@dataclass
class Sequence:
    id: str
    type: Literal['followup','winback','review_request','seasonal']
    trigger_rule: str
    steps: list[{ "delay", "channel", "template", "condition" }]
    enrollees: list[str]

