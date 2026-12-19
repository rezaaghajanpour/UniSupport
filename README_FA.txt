نسخه 0.6.0-design — قرارداد API، نه سامانه اجرایی.
بسته دیتابیس آزمایشی در design/database-lab و کد امنیت مستقل در backend/security-baseline است.
SQL را روی دیتابیس اصلی اجرا نکنید. Migration رسمی هنوز تولید نشده است.
برای آزمون: py -3 -m venv .venv سپس .venv\Scripts\python.exe -m pip install -r requirements-check.txt و .venv\Scripts\python.exe -m unittest discover -s tests -v
برای آزمون امنیت در پوشه backend/security-baseline دستور python -m unittest discover -s tests -v را اجرا کنید.
API هنوز endpoint اجرایی ندارد. قرارداد شامل سیاست‌های پیشنهادی است؛ x-roles صرفاً مستندات است.
