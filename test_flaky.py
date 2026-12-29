from flaky import detect_flaky


def result(name, commit, status):
    return {"name": name, "commit_sha": commit, "status": status}


def test_pass_and_fail_on_same_commit_is_flaky():
    results = [result("t1", "aaa", "passed"), result("t1", "aaa", "failed")]
    assert detect_flaky(results) == [{"name": "t1", "flaky_commits": 1}]


def test_always_failing_test_is_not_flaky():
    results = [
        result("t1", "aaa", "failed"),
        result("t1", "aaa", "failed"),
        result("t1", "bbb", "failed"),
    ]
    assert detect_flaky(results) == []


def test_different_commits_do_not_count():
    results = [result("t1", "aaa", "passed"), result("t1", "bbb", "failed")]
    assert detect_flaky(results) == []


def test_skipped_tests_are_ignored():
    results = [result("t1", "aaa", "passed"), result("t1", "aaa", "skipped")]
    assert detect_flaky(results) == []


def test_most_unstable_test_comes_first():
    results = [
        result("t1", "aaa", "passed"),
        result("t1", "aaa", "failed"),
        result("t2", "aaa", "passed"),
        result("t2", "aaa", "failed"),
        result("t2", "bbb", "passed"),
        result("t2", "bbb", "failed"),
    ]
    names = [item["name"] for item in detect_flaky(results)]
    assert names == ["t2", "t1"]