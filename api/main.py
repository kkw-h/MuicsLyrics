from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="Music Lyrics API",
    description="API for searching and retrieving music lyrics from various platforms",
    version="1.0.0"
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)