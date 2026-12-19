UniSupport 0.8.0-dev — محیط توسعه، نه نسخه عملیاتی
۱. Docker Desktop را با WSL2 و Linux containers راه‌اندازی کنید.
۲. در PowerShell داخل پوشه استخراج‌شده اجرا کنید:
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
۳. http://127.0.0.1:5173 را باز کنید. رابط هنوز نمایشی است.
۴. آزمون: powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\test.ps1
۵. توقف: docker compose down (بدون -v؛ داده‌ها حفظ می‌شوند).
۶. خطا: docker compose ps ; docker compose logs --tail=100 backend frontend db
فایل .env خودکار ساخته می‌شود؛ آن را ارسال یا commit نکنید. تغییر رمز DB در .env بعد از ایجاد volume کافی نیست.
دیتابیس آزمایشی design/database-lab مستقل است؛ SQL آن را روی دیتابیس Django اجرا نکنید.
Migration اولیه دستی نوشته شده و باید با makemigrations --check بررسی شود. ثبت نام، ورود، نقش‌های اجرایی و تیکتینگ هنوز فعال نیستند. هیچ حساب واقعی ایجاد نکنید.
Docker، Django و وابستگی‌های npm در محیط تولید این بسته قابل اجرا/نصب نبودند. ۴۵ آزمون قبلی و TypeScript API و syntax Python موفق بودند. آزمون‌های جدید Django و build کامل اجرا نشده‌اند. نسخه‌های وابستگی بازه‌ای هستند و lock هنوز تولید نشده است.
