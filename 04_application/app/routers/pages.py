
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


PAGES = {
    "/warehouses": {
        "title": "مدیریت انبارها",
        "subtitle": "مشاهده و مدیریت فضای انبار",
        "icon": "▥",
        "description": "در این بخش می‌توان انبارها و ظرفیت آن‌ها را مدیریت کرد.",
        "items": [
            {"title": "انبار مرکزی", "detail": "موقعیت اصلی ذخیره‌سازی", "status": "در انتظار اتصال داده", "symbol": "A"},
            {"title": "انبار پشتیبان", "detail": "فضای ذخیره‌سازی ثانویه", "status": "در انتظار اتصال داده", "symbol": "B"},
        ],
    },
    "/locations": {
        "title": "موقعیت‌های انبار",
        "subtitle": "مدیریت قفسه‌ها و محل نگهداری کالا",
        "icon": "⌖",
        "description": "ساختار موقعیت‌های فیزیکی انبار در این قسمت نمایش داده می‌شود.",
        "items": [
            {"title": "ناحیه A", "detail": "قفسه‌های ذخیره‌سازی", "status": "در انتظار اتصال داده", "symbol": "A"},
            {"title": "ناحیه B", "detail": "ناحیه آماده‌سازی سفارش", "status": "در انتظار اتصال داده", "symbol": "B"},
        ],
    },
    "/operations": {
        "title": "عملیات انبار",
        "subtitle": "مدیریت جریان ورود، خروج و انتقال کالا",
        "icon": "⇄",
        "description": "ثبت عملیات انبار پس از پیاده‌سازی API مربوطه فعال خواهد شد.",
        "items": [
            {"title": "ورود کالا", "detail": "ثبت دریافت کالا از تأمین‌کننده", "status": "نیازمند API", "symbol": "↓"},
            {"title": "خروج کالا", "detail": "ثبت خروج کالا از انبار", "status": "نیازمند API", "symbol": "↑"},
            {"title": "انتقال کالا", "detail": "انتقال کالا بین موقعیت‌ها", "status": "نیازمند API", "symbol": "⇄"},
        ],
    },
    "/transactions": {
        "title": "تراکنش‌ها",
        "subtitle": "تاریخچه تغییرات موجودی",
        "icon": "↻",
        "description": "تراکنش‌ها پس از اضافه شدن مدل و API مربوطه در این صفحه ثبت خواهند شد.",
        "items": [],
    },
    "/suppliers": {
        "title": "تأمین‌کنندگان",
        "subtitle": "مدیریت اطلاعات تأمین‌کنندگان",
        "icon": "♧",
        "description": "اطلاعات تأمین‌کنندگان پس از پیاده‌سازی بخش مربوطه در این صفحه نمایش داده می‌شود.",
        "items": [],
    },
    "/reports": {
        "title": "گزارش‌ها",
        "subtitle": "تحلیل وضعیت موجودی و عملکرد انبار",
        "icon": "▥",
        "description": "گزارش‌های واقعی پس از تکمیل APIهای تحلیلی به این صفحه متصل خواهند شد.",
        "items": [],
    },
    "/users": {
        "title": "کاربران",
        "subtitle": "مدیریت کاربران و سطح دسترسی",
        "icon": "♙",
        "description": "مدیریت کاربران پس از پیاده‌سازی احراز هویت فعال خواهد شد.",
        "items": [],
    },
    "/settings": {
        "title": "تنظیمات",
        "subtitle": "تنظیمات محیط StoreFlow",
        "icon": "⚙",
        "description": "تنظیمات سامانه در این بخش قرار می‌گیرند.",
        "items": [],
    },
}


@router.get("/products", response_class=HTMLResponse)
async def products_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={
            "request": request,
            "active_page": "products",
            "page_title": "مدیریت کالاها",
            "page_subtitle": "مشاهده و مدیریت موجودی محصولات",
        },
    )


@router.get("/{page_name}", response_class=HTMLResponse)
async def section_page(request: Request, page_name: str):
    path = f"/{page_name}"
    page = PAGES.get(path)

    if page is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Page not found")

    return templates.TemplateResponse(
        request=request,
        name="section.html",
        context={
            "request": request,
            "active_page": page_name,
            "page_title": page["title"],
            "page_subtitle": page["subtitle"],
            "page_icon": page["icon"],
            "page_description": page["description"],
            "items": page["items"],
        },
    )
