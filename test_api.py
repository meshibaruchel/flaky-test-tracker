from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

SAMPLE_XML = (
    "<testsuites><testsuite>"
    '<testcase classname="test_a" name="test_one"/>'
    '<testcase classname="test_a" name="test_two"><failure message="x"/></testcase>'
    "</testsuite></testsuites>"
)


def test_upload_run_is_saved():
    response = client.post(
        "/runs",
        json={"commit_sha": "abc123", "branch": "main", "junit_xml": SAMPLE_XML},
    )
    assert response.status_code == 201
    assert response.json() == {"run_id": 1, "tests_saved": 2}


def test_broken_xml_returns_400():
    response = client.post(
        "/runs", json={"commit_sha": "abc123", "junit_xml": "this is not xml"}
    )
    assert response.status_code == 400


def test_missing_commit_sha_returns_422():
    response = client.post("/runs", json={"junit_xml": SAMPLE_XML})
    assert response.status_code == 422

def test_upload_and_read_back():
    client.post(
        "/runs",
        json={"commit_sha": "abc123", "branch": "main", "junit_xml": SAMPLE_XML},
    )
    response = client.get("/runs/1")
    assert response.status_code == 200
    assert response.json()["commit_sha"] == "abc123"
    assert len(response.json()["results"]) == 2


def test_unknown_run_returns_404():
    response = client.get("/runs/999")
    assert response.status_code == 404

def test_flaky_endpoint_finds_test_that_changed_on_same_commit():
    passing = (
        "<testsuites><testsuite>"
        '<testcase classname="test_a" name="test_one"/>'
        "</testsuite></testsuites>"
    )
    failing = (
        "<testsuites><testsuite>"
        '<testcase classname="test_a" name="test_one"><failure message="x"/></testcase>'
        "</testsuite></testsuites>"
    )
    client.post("/runs", json={"commit_sha": "abc123", "junit_xml": passing})
    client.post("/runs", json={"commit_sha": "abc123", "junit_xml": failing})

    response = client.get("/flaky")
    assert response.status_code == 200
    assert response.json() == {
        "flaky_tests": [{"name": "test_a::test_one", "flaky_commits": 1}]
    }