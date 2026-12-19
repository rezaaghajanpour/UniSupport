Phase 05 security building blocks (not a runnable Django application).
Run: python -m unittest discover -s tests -v (Python 3.11+).
Copy unisupport_security into backend only when phase 08 creates the project.
Merge integration settings manually; never overwrite existing settings.
All Actor, Ticket, Assignment and Message inputs must be derived from trusted DB rows.
Policies are necessary but not sufficient: filter list queries, recheck under locks for writes,
apply visibility to notifications, reports and downloads. Never accept role or assignment from client.
Reset token verification must run under row lock and consume token atomically with password update
and session revocation. No delivery via unverified email/phone. No temporary passwords.
Nginx snippet is not standalone; verify TLS, proxy trust, filesystem mount and header inheritance.
Use XlsxWriter.write_string for untrusted text; disable strings_to_formulas and strings_to_urls.
Do not apply phase04 SQL to the final Django database; migrations are canonical.
