UniSupport 0.9.0-dev — مرحله نهم
بسته تجمعی، نام ثابت UniSupport.zip. همه فایل‌های مرحله ۸ حفظ شده‌اند.
برای توسعه محلی و داده ساختگی؛ آماده تولید نیست.
در پوشه اصلی PowerShell:
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
docker compose exec backend python manage.py seed_demo_majors
docker compose exec backend python manage.py bootstrap_admin
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\test.ps1
http://127.0.0.1:5173
اگر دیتابیس مرحله قبل دارید، همان .env و نام پروژه Compose را حفظ کنید؛ پیش از migration پشتیبان بگیرید. فایل .env را به اشتراک نگذارید. down -v اجرا نکنید.
مدیر فقط از CLI ساخته می‌شود. تأیید هویت و بازیابی از API مدیر، پس از بررسی حضوری؛ توکن فقط یک بار در پاسخ تأیید، ۳۰ دقیقه معتبر. بازیابی مدیر از API مسدود است. رابط مدیریتی واقعی هنوز ساخته نشده.
محدودیت‌ها: Django و Docker در محیط تولید بسته موجود نبودند؛ migration و آزمون‌های جدید و Build React اجرا نشده‌اند. مدل Profile مشترک جایگزین موقت سه جدول تخصصی است. اطلاعات خصوصی اضافی، پیوند حساب‌ها، تعلیق/غیرفعال‌سازی، مدیریت کامل نشست، تاریخچه تأیید مستقل، گزارش خطا، صفحه‌بندی واقعی، سیاست رسمی هویت و شرایط استفاده باقی مانده‌اند. API قرارداد کامل مرحله ۶ حفظ شده اما همه مسیرها اجرایی نیستند. محدودیت ورود ثابت است و IP پشت proxy ممکن است مشترک باشد. نشست GET فعالیت محسوب نمی‌شود. هیچ داده واقعی وارد نکنید.
