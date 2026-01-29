from fastapi import FastAPI
from app.api.interview_routers import router
from app.db import engine
from app.db_models import Base

app = FastAPI(title="AI Interview System")

# 🔥 This creates tables in Supabase automatically
Base.metadata.create_all(bind=engine)

app.include_router(router)

@app.get("/")
def root():
    return {"status": "Backend running 🚀"}
