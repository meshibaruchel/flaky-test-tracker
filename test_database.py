from database import get_connection, get_results_for_run, get_run, init_db, save_run

def make_db():
    conn = get_connection(":memory:")
    init_db(conn)
    return conn


def test_save_run_and_read_back():
    conn = make_db()
    results = [
        {"name": "test_a::test_one", "status": "passed"},
        {"name": "test_a::test_two", "status": "failed"},
    ]
    run_id = save_run(conn, "abc123", "main", results)
    assert get_results_for_run(conn, run_id) == results


def test_each_run_gets_its_own_id():
    conn = make_db()
    first = save_run(conn, "aaa", "main", [])
    second = save_run(conn, "bbb", "main", [])
    assert first != second

def test_get_run_returns_run_details():
    conn = make_db()
    run_id = save_run(conn, "abc123", "main", [])
    run = get_run(conn, run_id)
    assert run["commit_sha"] == "abc123"
    assert run["branch"] == "main"


def test_get_run_returns_none_when_missing():
    conn = make_db()
    assert get_run(conn, 999) is None