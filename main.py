from fastapi import FastAPI

app = FastAPI(title="Flaky Test Tracker")


@app.get("/health")
def health():
    return {"status": "ok"}