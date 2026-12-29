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