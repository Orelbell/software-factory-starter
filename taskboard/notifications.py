"""Project notifications. Decision record: docs/decisions/D-12-pause-notifications.md"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from .models import Alert, Pause, Project, User


def should_notify(user: User, project: Project, alert: Alert, pauses: list[Pause], now: datetime) -> bool:
    if user.id not in project.member_ids:
        return False
    for p in pauses:
        if p.user_id == user.id and p.project_id == project.id and now < p.until:
            return False
    return True


def recipients(project: Project, users: dict[str, User], alert: Alert, pauses: list[Pause], now: datetime) -> list[User]:
    return [users[uid] for uid in sorted(project.member_ids) if should_notify(users[uid], project, alert, pauses, now)]


def pause_ends_at(user_or_pause: User | Pause, pause_or_user: Pause | User) -> datetime:
    """Return the moment the pause ends, shown in the user's own time zone."""
    if isinstance(user_or_pause, User):
        user = user_or_pause
        pause = pause_or_user  # type: ignore
    else:
        pause = user_or_pause
        user = pause_or_user  # type: ignore
    return pause.until.astimezone(ZoneInfo(user.timezone))


pause_end = pause_ends_at

