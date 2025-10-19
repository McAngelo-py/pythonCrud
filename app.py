import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from functools import wraps

app = Flask(__name__)
app.secret_key = 'dev_secret_key_change_this'

# MySQL connection settings (adjust for your XAMPP setup if needed)
MYSQL_CONFIG = {
    'host': os.environ.get('MYSQL_HOST', '127.0.0.1'),
    'port': int(os.environ.get('MYSQL_PORT', '3306')),
    'user': os.environ.get('MYSQL_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD', ''),
    'database': os.environ.get('MYSQL_DATABASE', 'python_crud'),
}
# Sample location data used for server-side validation
SAMPLE_DATA = {
    "Province A": {
        "Municipality X": ["Barangay 1", "Barangay 2"],
        "Municipality Y": ["Barangay 3", "Barangay 4"]
    },
    "Province B": {
        "Municipality Z": ["Barangay 5", "Barangay 6"],
        "Municipality W": ["Barangay 7", "Barangay 8"]
    }
}

def get_db():
    db = getattr(g, '_database', None)
    try:
        connected = db is not None and db.is_connected()
    except Exception:
        connected = False

    if not connected:
        db = g._database = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            autocommit=True,
        )
        cur = db.cursor()
        try:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{MYSQL_CONFIG['database']}`")
            cur.execute(f"USE `{MYSQL_CONFIG['database']}`")
        finally:
            cur.close()
    else:
        cur = db.cursor()
        try:
            cur.execute(f"USE `{MYSQL_CONFIG['database']}`")
        finally:
            cur.close()
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        try:
            db.close()
        except Exception:
            pass

def init_db():
    with app.app_context():
        db = get_db()
        cur = db.cursor()
        try:
            cur.execute(f"USE `{MYSQL_CONFIG['database']}`")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    first_name VARCHAR(30) NOT NULL,
                    last_name VARCHAR(30) NOT NULL,
                    province VARCHAR(100) NOT NULL,
                    municipality VARCHAR(100) NOT NULL,
                    barangay VARCHAR(100) NOT NULL,
                    username VARCHAR(20) NOT NULL UNIQUE,
                    password VARCHAR(15) NOT NULL,
                    role ENUM('admin','user') NOT NULL DEFAULT 'user'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
            # Ensure role column exists (for upgrades)
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA=%s AND TABLE_NAME='users' AND COLUMN_NAME='role'
                """,
                (MYSQL_CONFIG['database'],)
            )
            has_role = cur.fetchone()[0] == 1
            if not has_role:
                cur.execute("ALTER TABLE users ADD COLUMN role ENUM('admin','user') NOT NULL DEFAULT 'user'")
        finally:
            cur.close()

def ensure_default_admin():
    """Create a default admin if none exists."""
    # Run inside app context so get_db() can use `g` safely
    with app.app_context():
        db = get_db()
        cur = db.cursor(dictionary=True)
        try:
            cur.execute("SELECT COUNT(*) AS cnt FROM users WHERE role = %s", ('admin',))
            row = cur.fetchone()
            count = (row.get('cnt') if isinstance(row, dict) else (row[0] if row else 0))
            if not count:
                cur.execute(
                    """
                    INSERT INTO users (first_name, last_name, province, municipality, barangay, username, password, role)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        'System', 'Administrator',
                        'Province A', 'Municipality X', 'Barangay 1',
                        'admin', 'Admin@123', 'admin'
                    )
                )
                db.commit()
                print("Seeded default admin account: username='admin', password='Admin@123'")
        finally:
            cur.close()

def starts_with_capital(s: str) -> bool:
    return bool(s) and s[0].isupper()

def validate_user_form(form, check_username_uniqueness=True, editing_user_id=None, require_role=False, partial=False, existing=None):
    errors = []

    first_name = (form.get('first_name') or '').strip()
    last_name = (form.get('last_name') or '').strip()
    province = (form.get('province') or '').strip()
    municipality = (form.get('municipality') or '').strip()
    barangay = (form.get('barangay') or '').strip()
    username = (form.get('username') or '').strip()
    password = (form.get('password') or '')
    role = (form.get('role') or '').strip()

    provided = {
        'first_name': bool(first_name),
        'last_name': bool(last_name),
        'province': bool(province),
        'municipality': bool(municipality),
        'barangay': bool(barangay),
        'username': bool(username),
        'password': bool(password),
        'role': bool(role)
    }

    # Required fields (only when not partial)
    if not partial:
        for field_name, value in [
            ('First name', first_name),
            ('Last name', last_name),
            ('Province', province),
            ('Municipality', municipality),
            ('Barangay', barangay),
            ('Username', username),
            ('Password', password)
        ]:
            if not value:
                errors.append(f'{field_name} is required.')

    # Role required for admin-managed forms
    if require_role and provided['role']:
        if role not in ('admin', 'user'):
            errors.append('Invalid role selection.')
    elif require_role and not partial:
        # In non-partial mode, role must be present and valid
        if role not in ('admin', 'user'):
            errors.append('Invalid role selection.')

    # Length validations (only check provided fields in partial mode)
    if (not partial and len(first_name) > 30) or (partial and provided['first_name'] and len(first_name) > 30):
        errors.append('First name must be at most 30 characters.')
    if (not partial and len(last_name) > 30) or (partial and provided['last_name'] and len(last_name) > 30):
        errors.append('Last name must be at most 30 characters.')
    if (not partial and len(username) > 20) or (partial and provided['username'] and len(username) > 20):
        errors.append('Username must be at most 20 characters.')
    if (not partial and len(password) > 15) or (partial and provided['password'] and len(password) > 15):
        errors.append('Password must be at most 15 characters.')

    # Capital letter checks
    if (not partial and first_name and not starts_with_capital(first_name)) or (partial and provided['first_name'] and not starts_with_capital(first_name)):
        errors.append('First name must start with a capital letter.')
    if (not partial and last_name and not starts_with_capital(last_name)) or (partial and provided['last_name'] and not starts_with_capital(last_name)):
        errors.append('Last name must start with a capital letter.')

    # Dropdown validations
    if partial:
        # Use existing values when not provided for dependent validation
        eff_province = province or (existing.get('province') if existing else '')
        eff_municipality = municipality or (existing.get('municipality') if existing else '')
        eff_barangay = barangay or (existing.get('barangay') if existing else '')
        # Only validate location combination if any of these fields were provided
        if provided['province'] or provided['municipality'] or provided['barangay']:
            if eff_province and eff_province not in SAMPLE_DATA:
                errors.append('Invalid province selection.')
            else:
                if eff_municipality and eff_province:
                    municipalities = SAMPLE_DATA.get(eff_province, {})
                    if eff_municipality not in municipalities:
                        errors.append('Invalid municipality selection.')
                    else:
                        barangays = municipalities.get(eff_municipality, [])
                        if eff_barangay and eff_barangay not in barangays:
                            errors.append('Invalid barangay selection.')
    else:
        if province and province not in SAMPLE_DATA:
            errors.append('Invalid province selection.')
        else:
            if municipality and province:
                municipalities = SAMPLE_DATA.get(province, {})
                if municipality not in municipalities:
                    errors.append('Invalid municipality selection.')
                else:
                    barangays = municipalities.get(municipality, [])
                    if barangay and barangay not in barangays:
                        errors.append('Invalid barangay selection.')

    # Username uniqueness (only check when username provided in partial mode)
    if (not partial and username) or (partial and provided['username']):
        db = get_db()
        cur = db.cursor(dictionary=True)
        try:
            if editing_user_id:
                cur.execute('SELECT 1 FROM users WHERE LOWER(username) = %s AND id != %s LIMIT 1', (username.lower(), editing_user_id))
                row = cur.fetchone()
                if row:
                    errors.append('Username already exists.')
            elif check_username_uniqueness:
                cur.execute('SELECT 1 FROM users WHERE LOWER(username) = %s LIMIT 1', (username.lower(),))
                row = cur.fetchone()
                if row:
                    errors.append('Username already exists.')
        finally:
            cur.close()

    return errors

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Admin access required.')
            return redirect(url_for('profile'))
        return f(*args, **kwargs)
    return wrapper

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('users'))
        return redirect(url_for('profile'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    form_data = {}
    if request.method == 'POST':
        form_data = request.form.to_dict()
        errors = validate_user_form(request.form)
        if errors:
            for e in errors:
                flash(e)
            return render_template('register.html', form_data=form_data)
        else:
            db = get_db()
            cur = db.cursor(dictionary=True)
            try:
                cur.execute(
                    """
                    INSERT INTO users (first_name, last_name, province, municipality, barangay, username, password, role)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        request.form['first_name'].strip(),
                        request.form['last_name'].strip(),
                        request.form['province'].strip(),
                        request.form['municipality'].strip(),
                        request.form['barangay'].strip(),
                        request.form['username'].strip(),
                        request.form['password'],
                        'user'  # default role for self-registration
                    )
                )
                db.commit()
            finally:
                cur.close()
            flash('Registration successful. Please log in.')
            return redirect(url_for('login'))
    return render_template('register.html', form_data=form_data)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''
        if not username or not password:
            flash('Username and password are required.')
            return render_template('login.html')
        db = get_db()
        cur = db.cursor(dictionary=True)
        try:
            cur.execute('SELECT id, username, password, role FROM users WHERE username = %s', (username,))
            row = cur.fetchone()
        finally:
            cur.close()
        if not row or row['password'] != password:
            flash('Invalid username or password.')
            return render_template('login.html', form_data=request.form.to_dict())
        session['user_id'] = row['id']
        session['username'] = row['username']
        session['role'] = row['role']
        flash('Logged in successfully.')
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.')
    return redirect(url_for('login'))

@app.route('/users')
@admin_required
def users():
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute('SELECT id, first_name, last_name, province, municipality, barangay, username, role FROM users WHERE role = %s ORDER BY id DESC', ('admin',))
        admins = cur.fetchall()
        cur.execute('SELECT id, first_name, last_name, province, municipality, barangay, username, role FROM users WHERE role = %s ORDER BY id DESC', ('user',))
        regular_users = cur.fetchall()
    finally:
        cur.close()
    return render_template('users.html', admins=admins, users=regular_users)

@app.route('/profile')
@login_required
def profile():
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute('SELECT id, first_name, last_name, province, municipality, barangay, username, role FROM users WHERE id = %s', (session['user_id'],))
        row = cur.fetchone()
    finally:
        cur.close()
    if not row:
        flash('Profile not found.')
        return redirect(url_for('logout'))
    return render_template('profile.html', user=row)

@app.route('/users/new', methods=['GET', 'POST'])
@admin_required
def new_user():
    form_data = {}
    if request.method == 'POST':
        form_data = request.form.to_dict()
        errors = validate_user_form(request.form, require_role=True)
        if errors:
            for e in errors:
                flash(e)
            return render_template('user_form.html', form_data=form_data, title='Add User', submit_label='Add', is_edit=False)
        else:
            db = get_db()
            cur = db.cursor(dictionary=True)
            try:
                cur.execute(
                    """
                    INSERT INTO users (first_name, last_name, province, municipality, barangay, username, password, role)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        request.form['first_name'].strip(),
                        request.form['last_name'].strip(),
                        request.form['province'].strip(),
                        request.form['municipality'].strip(),
                        request.form['barangay'].strip(),
                        request.form['username'].strip(),
                        request.form['password'],
                        request.form['role'].strip()
                    )
                )
                db.commit()
            finally:
                cur.close()
            flash('User added.')
            return redirect(url_for('users'))
    return render_template('user_form.html', form_data=form_data, title='Add User', submit_label='Add', is_edit=False)

@app.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    db = get_db()
    form_data = {}
    if request.method == 'POST':
        form_data = request.form.to_dict()
        # Fetch existing record for partial validation context
        cur = db.cursor(dictionary=True)
        try:
            cur.execute('SELECT * FROM users WHERE id = %s', (user_id,))
            existing = cur.fetchone()
        finally:
            cur.close()
        if not existing:
            flash('User not found.')
            return redirect(url_for('users'))

        errors = validate_user_form(request.form, editing_user_id=user_id, require_role=True, partial=True, existing=existing)
        if errors:
            for e in errors:
                flash(e)
            return render_template('user_form.html', form_data=form_data, title='Edit User', submit_label='Update', is_edit=True)
        else:
            # Build dynamic update for only provided non-empty fields
            fields = {
                'first_name': (request.form.get('first_name') or '').strip(),
                'last_name': (request.form.get('last_name') or '').strip(),
                'province': (request.form.get('province') or '').strip(),
                'municipality': (request.form.get('municipality') or '').strip(),
                'barangay': (request.form.get('barangay') or '').strip(),
                'username': (request.form.get('username') or '').strip(),
                'password': request.form.get('password') or '',
                'role': (request.form.get('role') or '').strip(),
            }
            set_clauses = []
            params = []
            for col, val in fields.items():
                if val:
                    set_clauses.append(f"{col}=%s")
                    params.append(val)
            if not set_clauses:
                flash('No changes provided.')
                return render_template('user_form.html', form_data=form_data, title='Edit User', submit_label='Update', is_edit=True)

            cur = db.cursor(dictionary=True)
            try:
                sql = f"UPDATE users SET {', '.join(set_clauses)} WHERE id=%s"
                params.append(user_id)
                cur.execute(sql, tuple(params))
                db.commit()
            finally:
                cur.close()
            flash('User updated.')
            return redirect(url_for('users'))
    else:
        cur = db.cursor(dictionary=True)
        try:
            cur.execute('SELECT * FROM users WHERE id = %s', (user_id,))
            row = cur.fetchone()
        finally:
            cur.close()
        if not row:
            flash('User not found.')
            return redirect(url_for('users'))
        form_data = {
            'first_name': row['first_name'],
            'last_name': row['last_name'],
            'province': row['province'],
            'municipality': row['municipality'],
            'barangay': row['barangay'],
            'username': row['username'],
            'password': '',
            'role': row['role']
        }
        return render_template('user_form.html', form_data=form_data, title='Edit User', submit_label='Update', is_edit=True)

@app.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute('DELETE FROM users WHERE id = %s', (user_id,))
        db.commit()
    finally:
        cur.close()
    flash('User deleted.')
    return redirect(url_for('users'))

if __name__ == '__main__':
    print('Starting Flask app...')
    try:
        init_db()
        print('Database initialized.')
        ensure_default_admin()
        print('Default admin ensured.')
    except Exception as e:
        print('Startup error:', e)
        raise
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)