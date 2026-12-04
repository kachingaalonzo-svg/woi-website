from flask import Flask, render_template, request, jsonify, redirect, session
import sqlite3, hashlib, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "barak-secret-2026"

ADMIN_USER = "admin"
ADMIN_PASS = "Barak2026!"

# ---------- DATABASE PATH - RENDER DISK FIX ----------
# Render Disk is at /data, local is barak.db
DB = os.environ.get("DB_PATH", "/data/barak.db" if os.path.exists("/data") else "barak.db")

def get_db():
    folder = os.path.dirname(DB)
    if folder:
        os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def hash_pw(pw):
    return hashlib.sha256(str(pw).encode()).hexdigest()

def init_db():
    os.makedirs(os.path.dirname(DB) or ".", exist_ok=True)
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS members
        (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT, email TEXT, phone TEXT, location TEXT, interest TEXT, password TEXT, created_at TEXT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS donations
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, project TEXT, amount TEXT, created_at TEXT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS book_orders
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT, book TEXT, created_at TEXT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS contacts
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, message TEXT, created_at TEXT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS announcements
        (id INTEGER PRIMARY KEY AUTOINCREMENT, branch TEXT, title TEXT, body TEXT, date TEXT, is_preview INTEGER DEFAULT 0)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS events
        (id INTEGER PRIMARY KEY AUTOINCREMENT, branch TEXT, title TEXT, body TEXT, date TEXT, location TEXT, is_preview INTEGER DEFAULT 0)''')

    if conn.execute("SELECT COUNT(*) FROM announcements").fetchone()[0] == 0:
        seeds = [
            ("Main","Sunday Service — Mass Media","Join us Sunday 09:00 for worship, Word and prayer. All welcome.", "2026-12-06", 0),
            ("Main","Christmas Outreach — Garden Compound","We feed 500 children + gift packs. Volunteers needed.", "2026-12-20", 0),
            ("Main","New Year Crossover Night","31 Dec — Crossover into 2027 with Barak. Mass Media.", "2026-12-31", 0),
            ("Main","Members Prayer Retreat","Members only: 2-day retreat, transport + meals. Details inside dashboard.", "2027-01-15", 0),
            ("Main","Church Building Fund Update","Members: See building progress + giving report.", "2027-01-20", 0),
            ("Main","Sunday School Teachers Meeting","All Sunday School teachers meet after service. Bring notebook.", "2027-01-25", 0),
            ("Main","Choir Practice — New Songs","Choir practice every Saturday 14:00. New members welcome.", "2026-12-13", 0),
            ("Main","Baptism Sunday","Baptism class every Wednesday 17:00. Sign up with ushers.", "2027-02-01", 0),
            ("WOI","WOI First Saturday Meeting","First Saturday 13:00 — WOI + Wise Men Joint Meeting.", "2026-12-06", 0),
            ("WOI","Tie & Dye Skills Training","Learn Tie & Dye + business. K50 materials.", "2026-12-12", 0),
            ("WOI","Widows Christmas Party","Celebration for widows + gift hampers.", "2026-12-19", 0),
            ("WOI","WOI Prayer Warrior Fast","Members: 3-day Esther fast + prayer points inside.", "2027-01-05", 0),
            ("WOI","WOI Village Banking Launch","Members: New village banking groups + rules.", "2027-01-10", 0),
            ("WOI","WOI Cooking & Baking Class","Learn baking, cakes + samosas. Bring apron + K30.", "2027-01-17", 0),
            ("WOI","WOI Marriage Seminar","Marriage, parenting + communication. Couples welcome.", "2027-01-24", 0),
            ("Wise Men","Wise Men First Saturday","First Saturday 13:00 — Wisdom, Integrity, Provision.", "2026-12-06", 0),
            ("Wise Men","Fathers & Sons Breakfast","Mentorship breakfast for fathers + sons.", "2026-12-13", 0),
            ("Wise Men","Kingdom Business Workshop","Start + grow a business with integrity.", "2026-12-18", 0),
            ("Wise Men","Wise Men Accountability Groups","Members: Join your accountability group.", "2027-01-08", 0),
            ("Wise Men","Men's Prayer Retreat","Members: Location + transport inside.", "2027-01-22", 0),
            ("Wise Men","Wise Men Business Breakfast","Network + learn. Bring business card + 1 idea.", "2027-01-29", 0),
            ("Bible School","Bible School Saturday Classes","Saturdays 09:00 — Certificate in Ministry.", "2026-12-06", 0),
            ("Bible School","Bible School Graduation","Graduation for 2026 class. Invite family!", "2026-12-15", 0),
            ("Bible School","New Intake — January 2027","Applications open. K500/term, scholarships available.", "2027-01-10", 0),
            ("Bible School","Exam Timetable","Members: Full exam timetable + venue.", "2027-01-12", 0),
            ("Bible School","Scholarship List","Members: Approved scholarship list.", "2027-01-14", 0),
            ("Bible School","Preaching Practicum","Students preach 10 mins. Feedback + coaching.", "2027-01-19", 0),
            ("Bible School","Bible School Open Day","Come and see: Try one free class. Bring a friend.", "2027-01-26", 0),
        ]
        for b,t,body,d,p in seeds:
            conn.execute("INSERT INTO announcements (branch,title,body,date,is_preview) VALUES (?,?,?,?,?)",(b,t,body,d,p))

    if conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0:
        ev = [
            ("Main","Sunday Service","Weekly service + worship","2026-12-06","Mass Media, Lusaka",0),
            ("Main","Christmas Outreach","Feed 500 children","2026-12-20","Garden Compound",0),
            ("Main","Crossover Night","New Year service","2026-12-31","Mass Media",0),
            ("Main","Members Retreat","Members only retreat","2027-01-15","Lusaka",0),
            ("Main","Choir Practice","New songs rehearsal","2026-12-13","Mass Media",0),
            ("Main","Baptism Sunday","Baptism service","2027-02-01","Mass Media",0),
            ("WOI","WOI Meeting","First Saturday","2026-12-06","Mass Media",0),
            ("WOI","Tie & Dye Training","Skills training","2026-12-12","Mass Media",0),
            ("WOI","Widows Party","Christmas party","2026-12-19","Mass Media",0),
            ("WOI","Cooking Class","Baking class","2027-01-17","Mass Media",0),
            ("WOI","Marriage Seminar","Marriage + parenting","2027-01-24","Mass Media",0),
            ("Wise Men","Wise Men Meeting","First Saturday","2026-12-06","Mass Media",0),
            ("Wise Men","Fathers Breakfast","Mentorship","2026-12-13","Mass Media",0),
            ("Wise Men","Kingdom Business Workshop","Business workshop","2026-12-18","Mass Media",0),
            ("Wise Men","Business Breakfast","Networking","2027-01-29","Mass Media",0),
            ("Bible School","Saturday Classes","Weekly classes","2026-12-06","Mass Media",0),
            ("Bible School","Graduation","2026 Graduation","2026-12-15","Mass Media",0),
            ("Bible School","New Intake","Jan 2027 intake","2027-01-10","Mass Media",0),
            ("Bible School","Preaching Practicum","Student preaching","2027-01-19","Mass Media",0),
            ("Bible School","Open Day","Try one free class","2027-01-26","Mass Media",0),
        ]
        for b,t,body,d,l,p in ev:
            conn.execute("INSERT INTO events (branch,title,body,date,location,is_preview) VALUES (?,?,?,?,?,?)",(b,t,body,d,l,p))

    conn.commit(); conn.close()

init_db()

# ---------- PUBLIC PAGES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/woi')
def woi():
    return render_template('woi.html')

@app.route('/wise-men')
def wise_men():
    return render_template('wise_men.html')

@app.route('/bible-school')
def bible_school():
    return render_template('bible_school.html')

@app.route('/transparency')
def transparency():
    if os.path.exists('templates/transparency.html'):
        return render_template('transparency.html')
    return render_template('index.html')

# ---------- ANNOUNCEMENTS / EVENTS - MEMBERS ONLY - NO PREVIEW ----------
@app.route('/announcements')
def announcements():
    if 'member_id' not in session:
        return redirect('/member/login?next=/announcements')
    conn = get_db()
    data = {}
    for branch in ["Main","WOI","Wise Men","Bible School"]:
        data[branch] = conn.execute(
            "SELECT * FROM announcements WHERE branch=? ORDER BY date", (branch,)
        ).fetchall()
    conn.close()
    return render_template('announcements.html', data=data, member_name=session.get('member_name','Member'))

@app.route('/events')
def events_page():
    if 'member_id' not in session:
        return redirect('/member/login?next=/events')
    conn = get_db()
    data = {}
    for branch in ["Main","WOI","Wise Men","Bible School"]:
        data[branch] = conn.execute(
            "SELECT * FROM events WHERE branch=? ORDER BY date", (branch,)
        ).fetchall()
    conn.close()
    return render_template('events.html', data=data, member_name=session.get('member_name','Member'))

# ---------- REGISTER / MEMBER ----------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    if request.is_json:
        d = request.get_json()
        full_name = d.get('full_name') or d.get('name') or ''
        email = d.get('email') or d.get('phone') or ''
        phone = d.get('phone') or d.get('email') or ''
        location = d.get('location') or ''
        interest = d.get('interest') or 'General'
        password = d.get('password') or phone or '1234'
    else:
        full_name = request.form.get('full_name','')
        email = request.form.get('email','')
        phone = request.form.get('phone','')
        location = request.form.get('location','')
        interest = request.form.get('interest','General')
        password = request.form.get('password') or phone or '1234'

    if not full_name or not phone:
        if request.is_json:
            return jsonify({"msg":"Please fill name + phone"}), 400
        return render_template('register.html', error="Please fill name + phone")

    conn = get_db()
    ex = conn.execute("SELECT * FROM members WHERE phone=?", (phone,)).fetchone()
    if ex:
        conn.execute(
            "UPDATE members SET full_name=?, email=?, location=?, interest=?, password=? WHERE phone=?",
            (full_name, email, location, interest, hash_pw(password), phone)
        )
        mid = ex['id']
    else:
        cur = conn.execute(
            "INSERT INTO members (full_name,email,phone,location,interest,password,created_at) VALUES (?,?,?,?,?,?,?)",
            (full_name, email, phone, location, interest, hash_pw(password), datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        mid = cur.lastrowid
    conn.commit(); conn.close()

    if request.is_json:
        return jsonify({"msg":"Welcome to Barak! You can now login with your phone + password (your phone number if you didn't set one)."})
    session['member_id'] = mid
    session['member_name'] = full_name
    return redirect('/member/dashboard')

@app.route('/member/login', methods=['GET','POST'])
def member_login():
    if request.method == 'GET':
        return render_template('member_login.html', next=request.args.get('next','/member/dashboard'))

    if request.is_json:
        d = request.get_json()
        login_id = d.get('phone') or d.get('email') or ''
        password = d.get('password') or login_id
        nxt = d.get('next','/member/dashboard')
    else:
        login_id = request.form.get('phone') or request.form.get('email') or ''
        password = request.form.get('password') or login_id
        nxt = request.form.get('next','/member/dashboard')

    conn = get_db()
    m = conn.execute("SELECT * FROM members WHERE phone=? OR email=?", (login_id, login_id)).fetchone()
    conn.close()

    if not m:
        if request.is_json:
            return jsonify({"msg":"No member found with that phone/email. Please Register first."}), 404
        return render_template('member_login.html', error="No member found. Please Register first.", next=nxt)

    if m['password'] != hash_pw(password) and m['password'] != hash_pw(m['phone']):
        if request.is_json:
            return jsonify({"msg":"Wrong password."}), 401
        return render_template('member_login.html', error="Wrong password. Try your phone number as password.", next=nxt)

    session['member_id'] = m['id']
    session['member_name'] = m['full_name']
    if request.is_json:
        return jsonify({"msg":"Welcome back!","redirect": nxt})
    return redirect(nxt)

@app.route('/member/dashboard')
def member_dashboard():
    if 'member_id' not in session:
        return redirect('/member/login?next=/member/dashboard')
    conn = get_db()
    ann = conn.execute("SELECT * FROM announcements ORDER BY date").fetchall()
    ev = conn.execute("SELECT * FROM events ORDER BY date").fetchall()
    conn.close()
    return render_template('member_dashboard.html', ann=ann, ev=ev, member_name=session.get('member_name','Member'))

@app.route('/member/logout')
def member_logout():
    session.pop('member_id', None)
    session.pop('member_name', None)
    return redirect('/')

# ---------- FORMS ----------
@app.route('/donate', methods=['POST'])
def donate():
    d = request.get_json() or {}
    conn = get_db()
    conn.execute("INSERT INTO donations (name,project,amount,created_at) VALUES (?,?,?,?)",
                 (d.get('name',''), d.get('project',''), d.get('amount',''), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()
    return jsonify({"msg":"Thank you for giving! God bless you."})

@app.route('/order-book', methods=['POST'])
def order_book():
    d = request.get_json() or {}
    conn = get_db()
    conn.execute("INSERT INTO book_orders (name,phone,book,created_at) VALUES (?,?,?,?)",
                 (d.get('name',''), d.get('phone',''), d.get('book',''), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()
    return jsonify({"msg":"Order received! We will WhatsApp you."})

@app.route('/contact', methods=['POST'])
def contact():
    d = request.get_json() or {}
    conn = get_db()
    conn.execute("INSERT INTO contacts (name,email,message,created_at) VALUES (?,?,?,?)",
                 (d.get('name',''), d.get('email',''), d.get('message',''), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()
    return jsonify({"msg":"Message received! We will reply soon."})

# ---------- ADMIN ----------
# Fix: /admin/login should also go to /admin (so you never get 404 again)
@app.route('/admin/login')
def admin_login_redirect():
    return redirect('/admin')

@app.route('/admin', methods=['GET','POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('username') == ADMIN_USER and request.form.get('password') == ADMIN_PASS:
            session['admin'] = True
            return redirect('/admin')
        return render_template('admin_login.html', error="Wrong username or password")
    if 'admin' not in session:
        return render_template('admin_login.html')
    conn = get_db()
    members = conn.execute("SELECT * FROM members ORDER BY id DESC").fetchall()
    donations = conn.execute("SELECT * FROM donations ORDER BY id DESC").fetchall()
    orders = conn.execute("SELECT * FROM book_orders ORDER BY id DESC").fetchall()
    contacts = conn.execute("SELECT * FROM contacts ORDER BY id DESC").fetchall()
    ann = conn.execute("SELECT * FROM announcements ORDER BY date").fetchall()
    ev = conn.execute("SELECT * FROM events ORDER BY date").fetchall()
    conn.close()
    return render_template('admin.html', members=members, donations=donations, orders=orders, contacts=contacts, ann=ann, ev=ev)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect('/admin')

@app.route('/admin/add-announcement', methods=['POST'])
def admin_add_announcement():
    if 'admin' not in session:
        return redirect('/admin')
    conn = get_db()
    conn.execute("INSERT INTO announcements (branch,title,body,date,is_preview) VALUES (?,?,?,?,?)",
        (request.form.get('branch'), request.form.get('title'), request.form.get('body'), request.form.get('date'), 1 if request.form.get('is_preview') else 0))
    conn.commit(); conn.close()
    return redirect('/admin')

@app.route('/admin/add-event', methods=['POST'])
def admin_add_event():
    if 'admin' not in session:
        return redirect('/admin')
    conn = get_db()
    conn.execute("INSERT INTO events (branch,title,body,date,location,is_preview) VALUES (?,?,?,?,?,?)",
        (request.form.get('branch'), request.form.get('title'), request.form.get('body'), request.form.get('date'), request.form.get('location'), 1 if request.form.get('is_preview') else 0))
    conn.commit(); conn.close()
    return redirect('/admin')

@app.route('/admin/delete-announcement/<int:id>')
def admin_del_ann(id):
    if 'admin' not in session:
        return redirect('/admin')
    conn = get_db()
    conn.execute("DELETE FROM announcements WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect('/admin')

@app.route('/admin/delete-event/<int:id>')
def admin_del_ev(id):
    if 'admin' not in session:
        return redirect('/admin')
    conn = get_db()
    conn.execute("DELETE FROM events WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect('/admin')

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
