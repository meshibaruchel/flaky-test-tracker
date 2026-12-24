from junit_parser import parse_junit_xml

SAMPLE_XML = """<?xml version="1.0" encoding="utf-8"?>
<testsuites>
  <testsuite name="pytest" tests="3">
    <testcase classname="test_login" name="test_login_ok" time="0.5"/>
    <testcase classname="test_login" name="test_login_wrong_password" time="0.4">
      <failure message="assert False">trace here</failure>
    </testcase>
    <testcase classname="test_upload" name="test_upload_item" time="0.1">
      <skipped message="not ready"/>
    </testcase>
  </testsuite>
</testsuites>
"""


def test_parse_returns_one_result_per_test():
    results = parse_junit_xml(SAMPLE_XML)
    assert len(results) == 3


def test_parse_detects_passed_failed_and_skipped():
    results = parse_junit_xml(SAMPLE_XML)
    statuses = {r["name"]: r["status"] for r in results}
    assert statuses["test_login::test_login_ok"] == "passed"
    assert statuses["test_login::test_login_wrong_password"] == "failed"
    assert statuses["test_upload::test_upload_item"] == "skipped"