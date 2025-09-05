from fastapi import FastAPI
from app.routers import contacts as contacts_router

app = FastAPI(title="Contacts API", version="0.1.0")

app.include_router(contacts_router.router, prefix="/api/contacts", tags=["contacts"])


@app.get("/", tags=["health"])
def root():
    return {"status": "ok"}
