import os
import random
import hmac
import hashlib
import json
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, session, url_for, flash, jsonify
import mysql.connector
from mysql.connector import Error
from decimal import Decimal
from flask.json.provider import DefaultJSONProvider

class CustomJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

app = Flask(__name__)
app.json = CustomJSONProvider(app)
app.secret_key = 'smartrail_super_secret_key'

DB_CONFIG = {
    'host': 'localhost',
    'database': 'Reservation_Management_System',
    'user': 'root',
    'password': '1234Xyz@1234'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
    return None

def fetch_one(query, params=()):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result
    return None

def fetch_all(query, params=()):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result
    return []

def execute_query(query, params=(), fetch_last_id=False):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        last_id = cursor.lastrowid if fetch_last_id else None
        cursor.close()
        conn.close()
        return last_id
    return None

# ==========================================
# ADVANCED LOGIC: HMAC, CONCURRENCY, ALLOCATION
# ==========================================

def generate_digital_signature(pnr, user_id, train_code):
    """HMAC SHA256 cryptographic signature for ticket integrity"""
    msg = f"{pnr}{user_id}{train_code}".encode('utf-8')
    key = app.secret_key.encode('utf-8')
    return hmac.new(key, msg, digestmod=hashlib.sha256).hexdigest()

def calculate_dynamic_price(train_code, journey_date, base_price):
    query_total = "SELECT COUNT(seat_id) as total FROM seats s JOIN coaches c ON s.coach_id = c.coach_id WHERE c.train_code = %s"
    total_res = fetch_one(query_total, (train_code,))
    total_seats = total_res['total'] if total_res else 0
    if total_seats == 0: return float(base_price)

    query_booked = """
        SELECT COUNT(sa.seat_id) as booked
        FROM seat_allocation sa JOIN ticket t ON sa.pnr = t.pnr
        WHERE t.train_code = %s AND t.journey_date = %s
    """
    booked_res = fetch_one(query_booked, (train_code, journey_date))
    booked_seats = booked_res['booked'] if booked_res else 0
    
    if (booked_seats / total_seats) > 0.50:
        return float(base_price) * 1.15
    return float(base_price)

def allocate_seats(passenger_list, train_code, date):
    """
    Smart Allocation Algorithm:
    - Rule A: If age > 60, prioritize berth_type='Lower'
    - Rule B: Group passengers of same PNR in the same cabin_no and coach_id
    Automatically locks them for 5 minutes.
    """
    # Exclude seats that are physically linked to an allocation on THIS date, OR are currently LOCKED globally
    # Wait, the prompt says "System ignores any seats where status = 'Locked' AND locked_until > NOW()"
    # Also ignore 'Booked' theoretically (handled via seat_allocation for the date)
    
    # Unlock expired seats globally (cleanup)
    execute_query("UPDATE seats SET status='Available', locked_until=NULL WHERE status='Locked' AND locked_until < NOW()")

    # Fetch available seats (not locked, not booked for this date)
    query = """
        SELECT s.seat_id, s.coach_id, c.coach_no, s.cabin_no, s.seat_no, s.berth_type, bp.multiplier
        FROM seats s
        JOIN coaches c ON s.coach_id = c.coach_id
        JOIN berth_pricing bp ON s.berth_type = bp.berth_type
        WHERE c.train_code = %s
        AND s.status = 'Available'
        AND s.seat_id NOT IN (
            SELECT sa.seat_id FROM seat_allocation sa
            JOIN ticket t ON sa.pnr = t.pnr
            WHERE t.train_code = %s AND t.journey_date = %s
        )
    """
    available_seats = fetch_all(query, (train_code, train_code, date))
    # Convert Decimal to float for JSON session compatibility
    for s in available_seats:
        if 'multiplier' in s and isinstance(s['multiplier'], Decimal):
            s['multiplier'] = float(s['multiplier'])
    
    
    if len(available_seats) < len(passenger_list):
        return [] # Not enough seats

    # Step 1: Sort by Age (Seniors first)
    def safe_age(p):
        try: return int(p.get('age', 0))
        except: return 0
    sorted_passengers = sorted(passenger_list, key=safe_age, reverse=True)
    
    # Organize seats by Coach -> Cabin
    cabins = {}
    for s in available_seats:
        key = (s['coach_id'], s['cabin_no'])
        cabins.setdefault(key, []).append(s)
        
    # Find a cabin that can fit everyone if possible
    selected_cabin = None
    target_len = len(sorted_passengers)
    for key, seats_in_cabin in cabins.items():
        if len(seats_in_cabin) >= target_len:
            # Check if it has enough lower berths for seniors
            seniors_count = sum(1 for p in sorted_passengers if int(p['age']) >= 60)
            lowers_count = sum(1 for s in seats_in_cabin if s['berth_type'] == 'Lower')
            
            # Prioritize cabin that satisfies seniors, else just any cabin that fits
            if lowers_count >= seniors_count:
                selected_cabin = key
                break
            elif not selected_cabin:
                selected_cabin = key
                
    if not selected_cabin:
        # Fallback: Just take all available seats 
        seat_pool = available_seats
    else:
        seat_pool = cabins[selected_cabin]
        
    allocations = []
    
    for px in sorted_passengers:
        chosen_seat = None
        if safe_age(px) >= 60:
            lowers = [s for s in seat_pool if s.get('berth_type') == 'Lower']
            if lowers:
                chosen_seat = lowers[0]
                
        if not chosen_seat and seat_pool:
            chosen_seat = seat_pool[0]
            
        if chosen_seat:
            # Step: Lock the seat!
            lock_until = datetime.now() + timedelta(minutes=5)
            execute_query("UPDATE seats SET status='Locked', locked_until=%s WHERE seat_id=%s", (lock_until, chosen_seat['seat_id']))
            chosen_seat['locked_until'] = lock_until.strftime("%Y-%m-%d %H:%M:%S")
            allocations.append({'passenger': px, 'seat': chosen_seat})
            seat_pool.remove(chosen_seat)
            
    return allocations

# ==========================================
# ROUTES
# ==========================================

@app.route('/')
def index():
    stations = fetch_all("SELECT * FROM station")
    return render_template('index.html', stations=stations)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = fetch_one("SELECT * FROM users WHERE email=%s AND password=%s", (request.form.get('email'), request.form.get('password')))
        if user:
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            return redirect(url_for('dashboard'))
        flash("Invalid credentials!", "error")
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        existing = fetch_one("SELECT * FROM users WHERE email=%s", (email,))
        if existing:
            flash("Email already registered. Please log in.", "error")
            return redirect(url_for('signup'))
            
        import random, string
        user_id = 'U' + ''.join(random.choices(string.digits, k=5))
        
        execute_query("INSERT INTO users (user_id, password, name, email) VALUES (%s, %s, %s, %s)", (user_id, password, name, email))
        
        session['user_id'] = user_id
        session['name'] = name
        flash("Account successfully created! Welcome to SmartRail.", "success")
        return redirect(url_for('dashboard'))
        
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    query = """
        SELECT t.pnr, t.journey_date, t.status, tr.train_name, t.digital_signature,
               s1.station_name as start_station, s2.station_name as dest_station
        FROM ticket t
        JOIN train tr ON t.train_code = tr.train_code
        JOIN station s1 ON t.start_code = s1.station_code
        JOIN station s2 ON t.destination_code = s2.station_code
        WHERE t.user_id = %s ORDER BY t.journey_date DESC
    """
    tickets = fetch_all(query, (session['user_id'],))
    return render_template('dashboard.html', tickets=tickets)

@app.route('/search', methods=['POST'])
def search():
    src, dest, date = request.form.get('source'), request.form.get('destination'), request.form.get('date')
    
    # Cleanup expired locks globally
    execute_query("UPDATE seats SET status='Available', locked_until=NULL WHERE status='Locked' AND locked_until < NOW()")
    
    query = """
        SELECT r1.train_code, tr.train_name, tr.base_price, r1.departure_time, r2.arrival_time,
               s1.station_name as src_name, s2.station_name as dest_name
        FROM routes r1
        JOIN routes r2 ON r1.train_code = r2.train_code
        JOIN train tr ON r1.train_code = tr.train_code
        JOIN station s1 ON r1.station_code = s1.station_code
        JOIN station s2 ON r2.station_code = s2.station_code
        WHERE r1.station_code = %s AND r2.station_code = %s AND r1.station_order < r2.station_order
    """
    results = fetch_all(query, (src, dest))
    for r in results:
        r['dynamic_price'] = calculate_dynamic_price(r['train_code'], date, r['base_price'])
        
    return render_template('search_results.html', results=results, src=src, dest=dest, date=date)


@app.route('/booking', methods=['GET', 'POST'])
def booking():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    if request.method == 'GET':
        return render_template('booking.html', 
                          train_code=request.args.get('train_code'), 
                          src=request.args.get('src'), 
                          dest=request.args.get('dest'), 
                          date=request.args.get('date'), 
                          base_price=request.args.get('price'))

    # POST: Submit Passengers -> Smart Allocation -> Redirect to Seat Map for Confirmation
    train_code = request.form.get('train_code')
    src, dest, date, base_price = request.form.get('src'), request.form.get('dest'), request.form.get('date'), request.form.get('base_price')
    
    passengers = []
    for i in range(1, 7):
        name = request.form.get(f'pname_{i}')
        if name:
            passengers.append({'temp_id': i, 'name': name, 'age': request.form.get(f'page_{i}'), 'gender': request.form.get(f'pgender_{i}')})
            
    if not passengers:
        flash("No passengers provided.", "error")
        return redirect(url_for('index'))

    # Step 1: SMART ALLOCATION & SEAT LOCKING
    allocations = allocate_seats(passengers, train_code, date)
    if not allocations:
        flash("Not enough combined seats available in cabins.", "error")
        return redirect(url_for('index'))
        
    # Store session temp variables
    session['temp_booking'] = {
        'train_code': train_code, 'src': src, 'dest': dest, 'date': date, 'base_price': base_price,
        'allocations': allocations
    }
    
    # Redirect to Interactive Seat Map / Confirmation logic
    return redirect(url_for('seat_map'))

@app.route('/seat_map')
def seat_map():
    if 'temp_booking' not in session: return redirect(url_for('index'))
    booking_data = session['temp_booking']
    
    # We fetch ALL seats for visual map, but we'll highlight the 'allocations' specifically
    train_code = booking_data['train_code']
    seats_query = """
        SELECT s.seat_id, c.coach_no, c.coach_type, s.cabin_no, s.seat_no, s.berth_type, bp.multiplier,
               s.status, s.locked_until,
               CASE 
                   WHEN sa.allocation_id IS NOT NULL THEN 'Booked'
                   ELSE s.status
               END as effective_status
        FROM seats s
        JOIN coaches c ON s.coach_id = c.coach_id
        JOIN berth_pricing bp ON s.berth_type = bp.berth_type
        LEFT JOIN seat_allocation sa ON s.seat_id = sa.seat_id 
             AND sa.pnr IN (SELECT pnr FROM ticket t WHERE t.journey_date=%s AND t.train_code=%s)
        WHERE c.train_code = %s
        ORDER BY c.coach_id, s.cabin_no, s.seat_no
    """
    all_seats = fetch_all(seats_query, (booking_data['date'], train_code, train_code))
    
    # Organize for UI
    coaches = {}
    for s in all_seats:
        k = f"{s['coach_no'].upper()} ({s['coach_type']})"
        coaches.setdefault(k, {}).setdefault(s['cabin_no'], []).append(s)
        
    my_seat_ids = [a['seat']['seat_id'] for a in booking_data['allocations']]
    
    return render_template('seat_map.html', 
                          booking_data=booking_data, 
                          coaches=coaches, 
                          my_seat_ids=my_seat_ids)

@app.route('/swap_seat', methods=['POST'])
def swap_seat():
    data = request.json
    old_seat_id = data.get('old_seat_id')
    new_seat_id = data.get('new_seat_id')
    
    seat = fetch_one("SELECT status, locked_until FROM seats WHERE seat_id=%s", (new_seat_id,))
    if not seat or (seat['status'] == 'Locked' and seat['locked_until'] and seat['locked_until'] > datetime.now()):
        return jsonify({'success': False, 'error': 'Target seat unavailable'}), 400
        
    lock_until = datetime.now() + timedelta(minutes=5)
    execute_query("UPDATE seats SET status='Locked', locked_until=%s WHERE seat_id=%s", (lock_until, new_seat_id))
    execute_query("UPDATE seats SET status='Available', locked_until=NULL WHERE seat_id=%s", (old_seat_id,))
    
    booking = session.get('temp_booking')
    for alloc in booking['allocations']:
        if alloc['seat']['seat_id'] == old_seat_id:
            new_s = fetch_one("SELECT s.seat_id, s.coach_id, c.coach_no, s.cabin_no, s.seat_no, s.berth_type, bp.multiplier FROM seats s JOIN coaches c ON s.coach_id = c.coach_id JOIN berth_pricing bp ON s.berth_type = bp.berth_type WHERE s.seat_id=%s", (new_seat_id,))
            if new_s and isinstance(new_s.get('multiplier'), Decimal):
                new_s['multiplier'] = float(new_s['multiplier'])
            alloc['seat'] = new_s
            break
            
    session['temp_booking'] = booking
    session.modified = True
    return jsonify({'success': True})

@app.route('/confirm_booking', methods=['POST'])
def confirm_booking():
    if 'temp_booking' not in session: return redirect(url_for('index'))
    data = session.pop('temp_booking')
    
    # Verify locks haven't expired!
    my_seat_ids = [a['seat']['seat_id'] for a in data['allocations']]
    format_strings = ','.join(['%s'] * len(my_seat_ids))
    check = fetch_all(f"SELECT seat_id, status, locked_until FROM seats WHERE seat_id IN ({format_strings})", tuple(my_seat_ids))
    
    for s in check:
        if s['status'] != 'Locked' or s['locked_until'] < datetime.now():
            flash("Your session expired. Seats were released.", "error")
            return redirect(url_for('index'))
            
    # Proceed to finalize
    import random, string
    pnr = 'PNR' + ''.join(random.choices(string.digits, k=7))
    user_id = session.get('user_id')
    
    # CRITICAL FIX: Verify user still exists in DB (to prevent IntegrityError after DB reset)
    user_check = fetch_one("SELECT * FROM users WHERE user_id=%s", (user_id,))
    if not user_check:
        session.clear()
        flash("Your session is invalid or the database was reset. Please Sign Up or Login again.", "error")
        return redirect(url_for('signup'))
        
    train_code = data['train_code']
    base_price = float(data['base_price'])
    
    total_fare = sum([base_price * float(a['seat']['multiplier']) for a in data['allocations']])
    
    # 1. Generate HMAC Digital Signature
    digital_sig = generate_digital_signature(pnr, user_id, train_code)
    
    # 2. Insert Ticket
    execute_query(
        "INSERT INTO ticket (pnr, user_id, journey_date, start_code, destination_code, train_code, status, digital_signature, total_fare) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (pnr, user_id, data['date'], data['src'], data['dest'], train_code, 'Confirmed', digital_sig, total_fare)
    )
    
    # 3. Insert Passengers and Allocations, and PERMANENTLY mark seats 'Booked' (or keep Available but tied to allocation map)
    # Standard practice: we can set status = 'Booked'. 
    for alloc in data['allocations']:
        px = alloc['passenger']
        seat = alloc['seat']
        px_id = execute_query(
            "INSERT INTO passengers (pnr, passenger_name, gender, age) VALUES (%s, %s, %s, %s)",
            (pnr, px['name'], px['gender'], px['age']), fetch_last_id=True
        )
        execute_query(
            "INSERT INTO seat_allocation (passenger_id, seat_id, pnr, booking_status) VALUES (%s, %s, %s, %s)",
            (px_id, seat['seat_id'], pnr, 'Confirmed')
        )
        # Release the temporary global pessimistic lock so the seat can be booked by other people on different dates
        execute_query("UPDATE seats SET status='Available', locked_until=NULL WHERE seat_id=%s", (seat['seat_id'],))
        
    flash(f"Booking Successful! Your PNR is {pnr}. Cryptographic Signature applied.", "success")
    return redirect(url_for('dashboard'))

@app.route('/pnr_status', methods=['GET', 'POST'])
def pnr_status():
    if request.method == 'POST':
        pnr = request.form.get('pnr')
        ticket = fetch_one("SELECT * FROM ticket WHERE pnr=%s", (pnr,))
        if not ticket:
            flash("PNR not found. Please check your number.", "error")
            return redirect(url_for('pnr_status'))
        return redirect(url_for('ticket_details', pnr=pnr))
    return render_template('pnr_status.html')

@app.route('/admin')
def admin():
    bookings_count = fetch_one("SELECT COUNT(*) as c FROM ticket")['c']
    revenue = fetch_one("SELECT SUM(tr.base_price) as r FROM ticket t JOIN train tr ON t.train_code = tr.train_code")['r']
    recent = fetch_all("SELECT t.pnr, t.journey_date, t.status, t.digital_signature, u.name FROM ticket t JOIN users u ON t.user_id = u.user_id ORDER BY t.journey_date DESC LIMIT 5")
    return render_template('admin.html', bookings=bookings_count, revenue=revenue, recent=recent)

@app.route('/ticket/<pnr>')
def ticket_details(pnr):
    if 'user_id' not in session: return redirect(url_for('login'))
    
    query_t = """
        SELECT t.*, tr.train_name, s1.station_name as start_station, s2.station_name as dest_station
        FROM ticket t JOIN train tr ON t.train_code = tr.train_code
        JOIN station s1 ON t.start_code = s1.station_code
        JOIN station s2 ON t.destination_code = s2.station_code
        WHERE t.pnr = %s AND t.user_id = %s
    """
    ticket = fetch_one(query_t, (pnr, session['user_id']))
    if not ticket: return "Invalid Ticket", 404
    
    query_p = """
        SELECT p.passenger_name, p.age, p.gender, s.seat_no, c.coach_no, s.berth_type
        FROM passengers p
        JOIN seat_allocation sa ON p.passenger_id = sa.passenger_id
        JOIN seats s ON sa.seat_id = s.seat_id
        JOIN coaches c ON s.coach_id = c.coach_id
        WHERE p.pnr = %s
    """
    allocations = fetch_all(query_p, (pnr,))
    
    return render_template('ticket_details.html', ticket=ticket, allocations=allocations)

if __name__ == '__main__':
    app.run(debug=True)
