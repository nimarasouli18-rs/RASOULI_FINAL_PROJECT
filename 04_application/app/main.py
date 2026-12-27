
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, engine
from app.routers.products import router as products_router
from app.routers.pages import router as pages_router


# --------------------------------------------------
# Application
# --------------------------------------------------

app = FastAPI(
    title="StoreFlow API",
    version="2.0.0",
    description="StoreFlow Warehouse Management System"
)


# --------------------------------------------------
# Database
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# Static files and templates
# --------------------------------------------------

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(
    directory="app/templates"
)


# --------------------------------------------------
# API Routers
# --------------------------------------------------

app.include_router(products_router)


# --------------------------------------------------
# Dashboard
# --------------------------------------------------

@app.get("/")
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "active_page": "dashboard",
            "page_title": "داشبورد",
            "page_subtitle": "نمای کلی عملیات انبار"
        }
    )


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "StoreFlow",
        "version": "2.0.0"
    }


# --------------------------------------------------
# Frontend Pages Router
# IMPORTANT: Keep this router at the end.
# It contains a dynamic /{page_name} route.
# --------------------------------------------------

app.include_router(pages_router)
 
