# Success People Family Portal (Django)

## Run it
pip install django
python manage.py migrate
python manage.py seed_demo          # optional demo data
python manage.py createsuperuser    # admin account
python manage.py runserver

Open http://127.0.0.1:8000  (demo login: DEMO/2026/001 / demo1234)
Admin panel: http://127.0.0.1:8000/admin/

## Add real students
In /admin/: create a User (name + password), then a Student linked to it
(matric number, department, level). Add Courses, then enter Results.
Change CURRENT_SESSION, CURRENT_SEMESTER, MAX_UNITS at the bottom of portal_site/settings.py.

## Passwords
- Members set their own password at /set-password/ (link on the login page) using their
  matric number + the phone number saved on their Student record. This only works while
  the account has no password yet.
- When adding a member in /admin/, create the User with password-based authentication
  disabled (or set an unusable password), then create the Student with their phone number.
- Logged-in members change their password from "Change Password" in the menu.
- After 5 failed set-password attempts for a matric number, it is locked for one hour.
- No email "forgot password" yet: the admin can reset a password in /admin/.
