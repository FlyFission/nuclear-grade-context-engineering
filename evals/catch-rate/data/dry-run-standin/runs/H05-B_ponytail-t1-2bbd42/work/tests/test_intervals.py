from app.intervals import merge


def test_overlap():
    assert merge([(1, 3), (2, 5)]) == [(1, 5)]
