
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routers.products import router as products_router
from app.routers.pages import router as pages_router
from app.routers.inventory import router as inventory_router

app = FastAPI(
    title="StoreFlow API",
    version="2.0.0",
    description="StoreFlow Warehouse Management System",
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)

templates = Jinja2Templates(directory="app/templates")

app.include_router(products_router)
app.include_router(inventory_router)

@app.get("/")
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "active_page": "dashboard",
            "page_title": "داشبورد",
            "page_subtitle": "نمای کلی عملیات انبار",
        },
    )


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "StoreFlow",
        "version": "2.0.0",
    }


# Keep this router last because it contains /{page_name}.
app.include_router(pages_router)
 
