from datetime import datetime, timedelta, timezone

from engram.forgetting import salience, should_surface

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_decisions_do_not_decay():
    old = NOW - timedelta(days=1000)
    assert salience("Decision", old, 0, False, NOW) == salience("Decision", NOW, 0, False, NOW)


def test_learnings_fade_out_of_surface():
    assert should_surface(salience("Learning", NOW, 0, False, NOW))
    assert not should_surface(salience("Learning", NOW - timedelta(days=365), 0, False, NOW))


def test_reinforcement_raises_score():
    then = NOW - timedelta(days=30)
    assert salience("Learning", then, 5, False, NOW) > salience("Learning", then, 0, False, NOW)


def test_superseded_scores_zero():
    assert salience("Decision", NOW, 10, True, NOW) == 0.0
