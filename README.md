# User Management (Flask + XAMPP MySQL)

Beginner-friendly setup using XAMPP and system Python (no virtualenv). The app provides registration, login, an admin dashboard with separate Admins/Users tables, and partial edits.

## Quick Start (No Virtualenv)

1) Start XAMPP and create the database
- Open XAMPP Control Panel → start MySQL (and Apache for phpMyAdmin).
- Go to `http://localhost/phpmyadmin/`.
- Create a database named `python_crud`.

2) Install Python packages globally (Windows)
- Using `py` (recommended):
```
py -m pip install Flask mysql-connector-python
```
- Or using `python`:
```
pip install Flask mysql-connector-python
```

3) Run the app
- Using `py`:
```
py app.py
```
- Or using `python`:
```
python app.py
```
- Open `http://127.0.0.1:5000/` in your browser.

On first run, the app creates the `users` table and seeds a default admin:
- Username: `admin`
- Password: `Admin@123`

## Configuration (Optional)
The app works with XAMPP defaults:
- Host `127.0.0.1`, Port `3306`, User `root`, Password empty, DB `python_crud`.
If you changed these, set environment variables in PowerShell before running:
```
$env:MYSQL_HOST = '127.0.0.1'
$env:MYSQL_PORT = '3306'
$env:MYSQL_USER = 'root'
$env:MYSQL_PASSWORD = ''
$env:MYSQL_DATABASE = 'python_crud'
```
(You can also edit `MYSQL_CONFIG` in `app.py`.)

## Using the App
- Login: `http://127.0.0.1:5000/login`
- Register: `http://127.0.0.1:5000/register`
- After login:
  - Admins see separate **Admins** and **Users** tables; can add, edit (partial updates), delete.
  - Regular users see **My Profile**.

## UI Notes
- Minimalist, centered auth screens.
- Location dropdowns use sample data; keep both in sync:
  - Client: `static/js/app.js` → `SAMPLE_DATA`
  - Server: `app.py` → `SAMPLE_DATA`

## Troubleshooting (XAMPP + Windows)
- Can’t connect to MySQL: ensure MySQL is running and `python_crud` exists; check port `3306` and `root` user.
- `pip` not recognized: reopen PowerShell; try `py -m pip install ...`.
- `ModuleNotFoundError: mysql.connector`: install `mysql-connector-python` as above.
- phpMyAdmin not loading: start Apache → `http://localhost/phpmyadmin/`.
- Port 5000 in use: change `app.run(..., port=5000)` to `5001` in `app.py`.

## Notes & Security
- A `database.db` file may exist but is not used; this app connects to MySQL.
- Passwords are plain text for simplicity; for production, hash passwords, enforce stronger rules, use HTTPS.

## Credits
Credits to Alyssa May Moldez Balatibat