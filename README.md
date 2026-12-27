# StoreFlow

سامانه‌ی تحت وب مدیریت فروشگاه و انبار.

## امکانات

- داشبورد وب واکنش‌گرا
- ثبت، ویرایش، حذف و جست‌وجوی کالا
- اعتبارسنجی ورودی و جلوگیری از نام تکراری (خطای 409)
- مستندات تعاملی API در `/docs`
- بررسی سلامت سرویس در `/health`

صفحه‌های انبارها، موقعیت‌ها، عملیات، تراکنش‌ها، تأمین‌کنندگان، گزارش‌ها، کاربران و تنظیمات هنوز در دست توسعه‌اند.

## تکنولوژی‌ها

| بخش | ابزار |
|---|---|
| بک‌اند | Python 3.12، FastAPI، SQLAlchemy |
| دیتابیس | PostgreSQL 16 |
| فرانت‌اند | Jinja2، JavaScript، CSS |
| وب‌سرور | Nginx (HTTPS) |
| اجرا و CI | Docker Compose، GitHub Actions |

## پیش‌نیازها

Git، Docker، Docker Compose و OpenSSL. پورت‌های 80 و 443 باید آزاد باشند.

## نصب و اجرا

```bash
git clone https://github.com/nimarasouli18-rs/RASOULI_FINAL_PROJECT.git
cd RASOULI_FINAL_PROJECT/04_application

cp .env.example .env
```

در فایل `.env` مقدار `POSTGRES_PASSWORD` را تغییر دهید (فقط حرف و عدد).

گواهی HTTPS را **قبل از اولین اجرا** بسازید:

```bash
mkdir -p nginx/ssl
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout nginx/ssl/selfsigned.key \
  -out nginx/ssl/selfsigned.crt \
  -subj "/CN=localhost"

docker compose up -d --build
docker compose ps
```

## آدرس‌ها

| آدرس | کاربرد |
|---|---|
| https://localhost | داشبورد |
| https://localhost/products | مدیریت کالا |
| https://localhost/docs | مستندات API |
| https://localhost/health | سلامت سرویس |

چون گواهی self-signed است، مرورگر هشدار می‌دهد. برای اجرای محلی، ادامه را بزنید.

## API

| متد | مسیر | کاربرد |
|---|---|---|
| GET | `/api/products` | فهرست کالاها |
| POST | `/api/products` | ثبت کالا |
| GET | `/api/products/search?name=...` | جست‌وجو |
| PUT | `/api/products/{id}` | ویرایش |
| DELETE | `/api/products/{id}` | حذف |

```bash
curl -k -X POST https://localhost/api/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Keyboard","price":29.99,"stock":10,"category":"Accessories"}'
```

## توقف

```bash
docker compose down      # داده‌ها می‌مانند
docker compose down -v   # داده‌ها پاک می‌شوند
```

## رفع خطا

**دریافت ایمیج‌ها با 403** (محدودیت Docker Hub): از mirror بگیرید و سپس دوباره اجرا کنید.

```bash
for img in python:3.12-slim postgres:16 nginx:stable-alpine; do
  docker pull docker.arvancloud.ir/library/$img
  docker tag docker.arvancloud.ir/library/$img $img
done
```

**Permission denied هنگام ساخت گواهی:**

```bash
sudo chown -R $USER:$USER nginx/ssl
```

**خطای رمز دیتابیس:** رمز فقط هنگام ساخت اولیه‌ی volume اعمال می‌شود. همان رمز قبلی را در `.env` بگذارید.
