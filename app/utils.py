"""Utility helpers."""

from datetime import datetime
from .models import Event


def compute_event_status(event: Event) -> str:
    now = datetime.utcnow()
    if event.start_time <= now <= event.end_time:
        return "ongoing"
    elif now < event.start_time:
        return "upcoming"
    else:
        return "ended"


def compute_remaining_seats(event: Event) -> int:
    return max(event.capacity - len(event.registrations), 0)
