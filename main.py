import os
from xml.etree.ElementTree import ParseError

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from database import get_connection, init_db, save_run
from junit_parser import parse_junit_xml

app = FastAPI(title="Flaky Test Tracker")


def get_db():
    """Open a database connection for one request, and close it afterwards."""
    conn = get_connection(os.environ.get("TRACKER_DB", "tracker.db"))
    init_db(conn)
    try:
        yield conn
    finally:
        conn.close()


class RunUpload(BaseModel):
    commit_sha: str
    branch: str = "unknown"
    junit_xml: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/runs", status_code=201)
def create_run(upload: RunUpload, conn=Depends(get_db)):
    try:
        results = parse_junit_xml(upload.junit_xml)
    except ParseError:
        raise HTTPException(status_code=400, detail="junit_xml is not valid XML")

    run_id = save_run(conn, upload.commit_sha, upload.branch, results)
    return {"run_id": run_id, "tests_saved": len(results)}