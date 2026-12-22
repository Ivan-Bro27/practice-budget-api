from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from app.config import settings
from app.database import engine, Base
from app import models
from app.routers import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_TITLE,
    description="REST API платформы учёта личных расходов, доходов и контроля месячных бюджетов",
    version="1.0.0"
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера. Обратитесь к администратору."}
    )

app.include_router(router)

@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse("static/index.html")
