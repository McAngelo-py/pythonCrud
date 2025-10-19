# User Management (Flask + XAMPP MySQL)

A simple CRUD web app built with Flask that uses MySQL from XAMPP. It includes registration, login, an admin dashboard with separate Admins/Users tables, and partial-edit support.

## What You Need
- XAMPP (MySQL; Apache optional for phpMyAdmin)
- Python 3.9+ on Windows
- PowerShell (comes with Windows)

## Set Up in 10 Minutes (Beginner Friendly)

### 1) Start XAMPP and create the database
1. Open the XAMPP Control Panel.
2. Start `MySQL` (and optionally `Apache` to use phpMyAdmin).
3. Visit `http://localhost/phpmyadmin/`.
4. Click Databases → create a new database named `python_crud`.

### 2) (Optional) MySQL settings
The app works with XAMPP defaults:
- Host: `127.0.0.1`  •  Port: `3306`
- User: `root`       •  Password: (empty)
- Database: `python_crud`

If you changed any defaults, set environment variables in PowerShell before running:
```
$env:MYSQL_HOST = '127.0.0.1'
$env:MYSQL_PORT = '3306'
$env:MYSQL_USER = 'root'
$env:MYSQL_PASSWORD = ''
$env:MYSQL_DATABASE = 'python_crud'
```
(You can also edit `MYSQL_CONFIG` directly inside `app.py`.)

### 3) Install Python and run the app (step-by-step)
1. Open PowerShell.
2. Go to the project folder:
   ```
   cd C:\Users\Admin\Documents\pythonCrud
   ```
3. Create a virtual environment (isolates your Python packages):
   ```
   python -m venv .venv
   ```
4. Activate it:
   ```
   .\.venv\Scripts\activate
   ```
   You should see `(.venv)` at the start of your prompt.
5. Install required packages:
   ```
   pip install Flask mysql-connector-python
   ```
6. Start the app:
   ```
   python app.py
   ```
7. Open `http://127.0.0.1:5000/` in your browser.

On first run, the app creates the `users` table and seeds a default admin:
- Username: `admin`
- Password: `Admin@123`

## Using the App
- Login: `http://127.0.0.1:5000/login`
- Register: `http://127.0.0.1:5000/register`
- After login:
  - Admins see the Users page with separate **Admins** and **Users** tables.
  - Admins can add, edit (partial updates), and delete users.
  - Regular users see their **My Profile** page.

## UI Notes
- Login and registration screens use a minimalist, centered card design.
- Location dropdowns (Province/Municipality/Barangay) use sample data. Keep both sides in sync:
  - Client: `static/js/app.js` → `SAMPLE_DATA`
  - Server: `app.py` → `SAMPLE_DATA`s

## Troubleshooting (XAMPP + Windows)
- Can’t connect to MySQL:
  - Ensure MySQL is running in XAMPP and the database `python_crud` exists.
  - Check your port `3306` and the `root` user/password.
- `pip` not recognized:
  - Close PowerShell, reopen it, and ensure Python is installed. Try `py -m pip install ...`.
- `ModuleNotFoundError: mysql.connector`:
  - Run `pip install mysql-connector-python` inside the activated `.venv`.
- phpMyAdmin not loading:
  - Start Apache in XAMPP and visit `http://localhost/phpmyadmin/`.
- Port 5000 in use:
  - Edit `app.run(host='127.0.0.1', port=5000, debug=True)` in `app.py` to `5001` and restart.

## Notes
- A `database.db` file may exist but is not used; this app connects to MySQL via XAMPP.
- Passwords are stored in plain text for simplicity. For production use hashing (e.g., `werkzeug.security`), stronger rules, and HTTPS.

## Credits
Credits to Alyssa May Moldez Balatibat