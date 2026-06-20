import pytest
from app.services.gmail import _detect_status, _status_priority
from app.models import StatusEnum


def test_detect_rejected():
    assert _detect_status("unfortunately we have decided to move forward with other candidates") == StatusEnum.rejected


def test_detect_interview():
    assert _detect_status("We'd like to schedule an interview with you.") == StatusEnum.interview


def test_detect_oa():
    assert _detect_status("Please complete the following online assessment on HackerRank.") == StatusEnum.oa


def test_detect_offer():
    assert _detect_status("Congratulations! We are pleased to offer you a position.") == StatusEnum.offer


def test_detect_none():
    assert _detect_status("Thank you for applying. We will be in touch.") is None


def test_status_priority_ordering():
    assert _status_priority(StatusEnum.offer) > _status_priority(StatusEnum.interview)
    assert _status_priority(StatusEnum.interview) > _status_priority(StatusEnum.applied)
    assert _status_priority(StatusEnum.applied) > _status_priority(StatusEnum.saved)
