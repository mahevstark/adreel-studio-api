import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

from routes import generate, generations, library, avatars
from models.database import Base, engine

# Create tables
Base.metadata.create_all(bind=engine)

# Ensure storage dir
storage_path = os.getenv("STORAGE_PATH", "./storage")
os.makedirs(storage_path, exist_ok=True)

app = FastAPI(
    title="AdReel Studio API",
    description="AI-powered ad reel generation backend",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve storage files
if os.path.exists(storage_path):
    app.mount("/storage", StaticFiles(directory=storage_path), name="storage")

app.include_router(generate.router, prefix="/api")
app.include_router(generations.router, prefix="/api")
app.include_router(library.router, prefix="/api")
app.include_router(avatars.router, prefix="/api")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": "0.1.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
