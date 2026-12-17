from datetime import datetime, timedelta, timezone

from taskboard.models import Alert, Pause
from taskboard.notifications import pause_end, pause_ends_at, should_notify
from taskboard import seed

NOW = datetime(2026, 3, 2, 9, 0, tzinfo=timezone.utc)
COMMENT = Alert("a-1", "p-billing", "New comment on t-1", kind="comment")


def test_paused_user_gets_no_comment_alert():
    p = seed.project()
    pauses = [Pause(seed.DANA.id, p.id, NOW + timedelta(days=7))]
    assert should_notify(seed.DANA, p, COMMENT, pauses, NOW) is False


def test_pause_is_personal():
    p = seed.project()
    pauses = [Pause(seed.DANA.id, p.id, NOW + timedelta(days=7))]
    assert should_notify(seed.LIOR, p, COMMENT, pauses, NOW) is True


def test_pause_ends_at_user_timezone():
    p = seed.project()
    pause = Pause(seed.DANA.id, p.id, NOW + timedelta(days=7))
    end_dt = pause_ends_at(seed.DANA, pause)
    assert end_dt.tzinfo is not None
    assert end_dt.strftime("Notifications resume %A %H:%M") == "Notifications resume Monday 11:00"

    # Test Lior (Europe/London, UTC+0 on March 2, 2026)
    pause_lior = Pause(seed.LIOR.id, p.id, NOW + timedelta(days=7))
    end_lior = pause_ends_at(seed.LIOR, pause_lior)
    assert end_lior.strftime("Notifications resume %A %H:%M") == "Notifications resume Monday 09:00"

    # Test Noa (America/New_York, EDT UTC-4 after DST starts on Mar 8, 2026)
    pause_noa = Pause(seed.NOA.id, p.id, NOW + timedelta(days=7))
    end_noa = pause_ends_at(pause_noa, seed.NOA)  # Test reverse argument order
    assert end_noa.strftime("Notifications resume %A %H:%M") == "Notifications resume Monday 05:00"

    # Test pause_end alias
    assert pause_end(seed.DANA, pause) == end_dt

