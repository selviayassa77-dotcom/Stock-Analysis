import database


def test_init_db_creates_table(tmp_path):
    db = tmp_path / "t.db"
    database.init_db(path=db)
    assert db.exists()
    assert database.recent_searches(path=db) == []


def test_record_and_recent_searches_order(tmp_path):
    db = tmp_path / "t.db"
    database.init_db(path=db)
    for sym in ["AAPL", "msft", " googl "]:
        database.record_search(sym, path=db)

    rows = database.recent_searches(path=db)
    symbols = [r[0] for r in rows]
    assert symbols == ["GOOGL", "MSFT", "AAPL"]


def test_recent_searches_limit(tmp_path):
    db = tmp_path / "t.db"
    database.init_db(path=db)
    for sym in ["A", "B", "C", "D", "E"]:
        database.record_search(sym, path=db)
    rows = database.recent_searches(limit=2, path=db)
    assert len(rows) == 2
    assert [r[0] for r in rows] == ["E", "D"]


def test_distinct_recent_symbols_dedupes(tmp_path):
    db = tmp_path / "t.db"
    database.init_db(path=db)
    for sym in ["AAPL", "MSFT", "AAPL", "GOOGL", "MSFT"]:
        database.record_search(sym, path=db)
    rows = database.distinct_recent_symbols(path=db)
    symbols = [r[0] for r in rows]
    assert symbols == ["MSFT", "GOOGL", "AAPL"]
