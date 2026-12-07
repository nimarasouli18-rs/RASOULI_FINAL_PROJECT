# پروژه نهایی DevOps — استقرار وب‌اپ روی Kubernetes در ابر آروان

این مخزن یک اسکلت اجرایی و آموزشی برای تکلیف نهایی است. پیش از استقرار روی Arvan Cloud، مقادیر محیطی و روش نصب Kubernetes را مطابق زیرساخت واقعی خود تکمیل کنید.

## معماری
- Flask app با `/health` و دو endpoint نمونه `/api/info` و `/api/items`
- Docker image و Docker Compose برای تست محلی
- Helm chart برای Deployment، Service، Ingress، ConfigMap، Secret و probes
- Ansible با دو Role برای آماده‌سازی پایه سرور و نصب ابزارهای موردنیاز
- PrometheusRule نمونه برای دو alert؛ برای فعال‌شدن باید Prometheus Operator/monitoring stack سازگار نصب باشد
- GitHub Actions برای تست و build/push image
- health check و runbook

## شروع محلی
```bash
cd 04_application
docker build -t devops-final-app:local .
docker run --rm -p 8080:8080 devops-final-app:local
```
در ترمینال دیگری:
```bash
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/api/info
curl -i http://127.0.0.1:8080/api/items
```

## مهم
- این بسته، فایل‌ها و راهنمای اجرایی را آماده می‌کند؛ خودش به حساب Arvan، GitHub یا Registry شما دسترسی ندارد و VM یا کلاستر ابری ایجاد نمی‌کند.
- پیش از اجرای playbook یا دستورات شبکه روی سرور واقعی، فایل‌های inventory و firewall را بازبینی کنید.
- هیچ credential واقعی را در Git قرار ندهید.
