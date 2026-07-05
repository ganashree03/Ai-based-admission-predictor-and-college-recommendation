import sqlite3
import hashlib
import os
from datetime import datetime
import pandas as pd

# ============================================
# DATABASE SETUP
# ============================================

def init_database():
    """Initialize SQLite database with all required tables"""
    conn = sqlite3.connect('admission_predictor.db')
    c = conn.cursor()
    
    # Users table (with password auth)
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            phone TEXT,
            district TEXT,
            password_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    try:
        c.execute("ALTER TABLE users ADD COLUMN name TEXT")
    except:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
    except:
        pass
    
    # College searches table
    c.execute('''
        CREATE TABLE IF NOT EXISTS college_searches (
            search_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            stream TEXT,
            district TEXT,
            min_cutoff INTEGER,
            max_fee INTEGER,
            min_placement INTEGER,
            course_name TEXT,
            results_count INTEGER,
            search_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # Admission predictions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS admission_predictions (
            prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            college_name TEXT,
            college_district TEXT,
            course TEXT,
            student_12th REAL,
            student_10th REAL,
            student_district TEXT,
            entrance_score INTEGER,
            predicted_probability REAL,
            quota_applicable BOOLEAN,
            prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # College comparisons table
    c.execute('''
        CREATE TABLE IF NOT EXISTS college_comparisons (
            comparison_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            college_a TEXT,
            college_b TEXT,
            district TEXT,
            comparison_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # Chat history table
    c.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            user_message TEXT,
            bot_response TEXT,
            chat_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # Leads table
    c.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            district TEXT,
            preferred_stream TEXT,
            budget_range TEXT,
            status TEXT DEFAULT 'New',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Analytics / page views
    c.execute('''
        CREATE TABLE IF NOT EXISTS page_views (
            view_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            page_name TEXT,
            view_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # Shortlisted colleges table
    c.execute('''
        CREATE TABLE IF NOT EXISTS shortlisted_colleges (
            shortlist_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            college_name TEXT,
            district TEXT,
            course TEXT,
            notes TEXT,
            shortlist_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # College details table (extended info)
    c.execute('''
        CREATE TABLE IF NOT EXISTS college_details (
            detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_name TEXT UNIQUE,
            description TEXT,
            website TEXT,
            email TEXT,
            phone TEXT,
            address TEXT,
            facilities TEXT,
            achievements TEXT,
            image_path TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

# ============================================
# AUTH HELPERS
# ============================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(name, email, phone, district, password):
    """Register new user. Returns (user_id, error_msg)."""
    conn = sqlite3.connect('admission_predictor.db')
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO users (name, email, phone, district, password_hash)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, phone, district, hash_password(password)))
        user_id = c.lastrowid
        conn.commit()
        conn.close()
        return user_id, None
    except sqlite3.IntegrityError:
        conn.close()
        return None, "Email already registered. Please log in."

def login_user(email, password):
    """Authenticate user. Returns (user_id, name, error_msg)."""
    conn = sqlite3.connect('admission_predictor.db')
    c = conn.cursor()
    c.execute('SELECT user_id, name, password_hash FROM users WHERE email = ?', (email,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None, None, "No account found with this email."
    if row[2] != hash_password(password):
        return None, None, "Incorrect password."
    return row[0], row[1], None

def get_user_profile(user_id):
    """Get user profile info."""
    conn = sqlite3.connect('admission_predictor.db')
    c = conn.cursor()
    c.execute('SELECT user_id, name, email, phone, district, created_at FROM users WHERE user_id = ?', (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {'user_id': row[0], 'name': row[1], 'email': row[2], 'phone': row[3], 'district': row[4], 'created_at': row[5]}
    return None

# ============================================
# DATABASE HELPER FUNCTIONS
# ============================================

def get_db_connection():
    return sqlite3.connect('admission_predictor.db')

def create_user(email, phone, district):
    """Legacy: Create a new user or return existing user_id"""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (email, phone, district) VALUES (?, ?, ?)', (email, phone, district))
        user_id = c.lastrowid
    except sqlite3.IntegrityError:
        c.execute('SELECT user_id FROM users WHERE email = ?', (email,))
        result = c.fetchone()
        user_id = result[0] if result else None
    conn.commit()
    conn.close()
    return user_id

def save_college_search(user_id, stream, district, min_cutoff, max_fee, min_placement, course_name, results_count):
    if not user_id:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO college_searches (user_id, stream, district, min_cutoff, max_fee, min_placement, course_name, results_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, stream, district, min_cutoff, max_fee, min_placement, course_name, results_count))
    conn.commit()
    conn.close()

def save_admission_prediction(user_id, college_name, college_district, course, student_12th, student_10th, student_district, entrance_score, predicted_probability, quota_applicable):
    if not user_id:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO admission_predictions (user_id, college_name, college_district, course, student_12th, student_10th, student_district, entrance_score, predicted_probability, quota_applicable)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, college_name, college_district, course, student_12th, student_10th, student_district, entrance_score, predicted_probability, quota_applicable))
    conn.commit()
    conn.close()

def save_college_comparison(user_id, college_a, college_b, district):
    if not user_id:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('INSERT INTO college_comparisons (user_id, college_a, college_b, district) VALUES (?, ?, ?, ?)',
              (user_id, college_a, college_b, district))
    conn.commit()
    conn.close()

def save_chat_message(user_id, user_message, bot_response):
    if not user_id:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('INSERT INTO chat_history (user_id, user_message, bot_response) VALUES (?, ?, ?)',
              (user_id, user_message, bot_response))
    conn.commit()
    conn.close()

def save_lead(name, email, phone, district, preferred_stream, budget_range):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('INSERT INTO leads (name, email, phone, district, preferred_stream, budget_range) VALUES (?, ?, ?, ?, ?, ?)',
              (name, email, phone, district, preferred_stream, budget_range))
    conn.commit()
    conn.close()

def save_page_view(user_id, page_name):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('INSERT INTO page_views (user_id, page_name) VALUES (?, ?)', (user_id, page_name))
    conn.commit()
    conn.close()

def get_user_stats(user_id):
    if not user_id:
        return 0, 0, 0
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM college_searches WHERE user_id = ?', (user_id,))
    search_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM admission_predictions WHERE user_id = ?', (user_id,))
    prediction_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM college_comparisons WHERE user_id = ?', (user_id,))
    comparison_count = c.fetchone()[0]
    conn.close()
    return search_count, prediction_count, comparison_count

def get_recent_predictions(user_id, limit=5):
    if not user_id:
        return []
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT college_name, course, predicted_probability, prediction_date
        FROM admission_predictions WHERE user_id = ? ORDER BY prediction_date DESC LIMIT ?
    ''', (user_id, limit))
    results = c.fetchall()
    conn.close()
    return results

def get_analytics_summary():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM users')
    total_users = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM college_searches')
    total_searches = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM admission_predictions')
    total_predictions = c.fetchone()[0]
    c.execute('SELECT AVG(predicted_probability) FROM admission_predictions')
    avg_prob = c.fetchone()[0] or 0
    c.execute('SELECT COUNT(*) FROM leads')
    total_leads = c.fetchone()[0]
    conn.close()
    return {
        'total_users': total_users,
        'total_searches': total_searches,
        'total_predictions': total_predictions,
        'avg_probability': round(avg_prob, 1),
        'total_leads': total_leads
    }

def get_popular_colleges(limit=10):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT college_name, college_district, COUNT(*) as count
        FROM admission_predictions
        GROUP BY college_name, college_district
        ORDER BY count DESC LIMIT ?
    ''', (limit,))
    results = c.fetchall()
    conn.close()
    return results

def export_user_data(user_id):
    if not user_id:
        return None
    conn = get_db_connection()
    searches = pd.read_sql_query('SELECT * FROM college_searches WHERE user_id = ?', conn, params=(user_id,))
    predictions = pd.read_sql_query('SELECT * FROM admission_predictions WHERE user_id = ?', conn, params=(user_id,))
    comparisons = pd.read_sql_query('SELECT * FROM college_comparisons WHERE user_id = ?', conn, params=(user_id,))
    chats = pd.read_sql_query('SELECT * FROM chat_history WHERE user_id = ?', conn, params=(user_id,))
    conn.close()
    return {'searches': searches, 'predictions': predictions, 'comparisons': comparisons, 'chats': chats}

# ============================================
# SHORTLIST / WISHLIST FUNCTIONS
# ============================================

def save_shortlisted_college(user_id, college_name, district, course, notes=""):
    if not user_id:
        return False, "Please log in to shortlist colleges"
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT shortlist_id FROM shortlisted_colleges 
        WHERE user_id = ? AND college_name = ? AND course = ?
    ''', (user_id, college_name, course))
    if c.fetchone():
        conn.close()
        return False, "College already in your shortlist"
    c.execute('''
        INSERT INTO shortlisted_colleges (user_id, college_name, district, course, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, college_name, district, course, notes))
    conn.commit()
    conn.close()
    return True, "Added to shortlist!"

def remove_shortlisted_college(user_id, shortlist_id):
    if not user_id:
        return False
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('DELETE FROM shortlisted_colleges WHERE shortlist_id = ? AND user_id = ?', 
              (shortlist_id, user_id))
    conn.commit()
    conn.close()
    return True

def get_shortlisted_colleges(user_id):
    if not user_id:
        return []
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT shortlist_id, college_name, district, course, notes, 
               datetime(shortlist_date, 'localtime') as shortlist_date
        FROM shortlisted_colleges 
        WHERE user_id = ? 
        ORDER BY shortlist_date DESC
    ''', (user_id,))
    results = c.fetchall()
    conn.close()
    return results

def is_college_shortlisted(user_id, college_name, course):
    if not user_id:
        return False
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT shortlist_id FROM shortlisted_colleges 
        WHERE user_id = ? AND college_name = ? AND course = ?
    ''', (user_id, college_name, course))
    result = c.fetchone()
    conn.close()
    return result is not None

def get_shortlist_count(user_id):
    if not user_id:
        return 0
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM shortlisted_colleges WHERE user_id = ?', (user_id,))
    count = c.fetchone()[0]
    conn.close()
    return count

def update_shortlist_note(user_id, shortlist_id, notes):
    if not user_id:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('UPDATE shortlisted_colleges SET notes = ? WHERE shortlist_id = ? AND user_id = ?',
              (notes, shortlist_id, user_id))
    conn.commit()
    conn.close()

# ============================================
# COLLEGE DETAILS FUNCTIONS
# ============================================

def get_college_image_path(college_name):
    """Get image path for a college - returns default if not found"""
    image_name = college_name.split('–')[0].strip().replace(' ', '_').replace(',', '').replace("'", "")
    image_path = f"college_images/{image_name}.jpg"
    if os.path.exists(image_path):
        return image_path
    return "college_images/default.jpg"

def init_college_details():
    """Insert sample college details if not exists"""
    conn = get_db_connection()
    c = conn.cursor()
    
    sample_details = [
        ("RV College of Engineering", 
         "RV College of Engineering is one of India's premier engineering institutions, established in 1963. Located in Bengaluru, it's known for academic excellence and strong industry connections.",
         "https://www.rvce.edu.in", "admissions@rvce.edu.in", "+91-80-67178000",
         "Mysore Road, Bengaluru - 560059", 
         "Library, Hostel, Sports Complex, Labs, WiFi, Cafeteria, Auditorium, Gym",
         "NAAC A++ Grade, NBA Accredited, Top 10 Engineering Colleges in India",
         "RV_College.jpg"),
        
        ("BMS College of Engineering",
         "BMS College of Engineering, established in 1946, is the oldest private engineering college in Karnataka. It's autonomous and affiliated to VTU.",
         "https://www.bmsce.ac.in", "info@bmsce.ac.in", "+91-80-26622130",
         "Basavanagudi, Bengaluru - 560019",
         "Library, Hostel, Sports Ground, Research Centers, Innovation Lab, Cafeteria",
         "NAAC A++ Grade, NBA Accredited, 75+ Years of Excellence",
         "BMS_College.jpg"),
        
        ("PES University",
         "PES University is a leading private university in Bengaluru, known for its excellent placement record and innovative curriculum.",
         "https://www.pes.edu", "admissions@pes.edu", "+91-80-26721983",
         "100 Feet Ring Road, BSK 3rd Stage, Bengaluru - 560085",
         "Modern Labs, Library, Hostel, Sports Complex, Innovation Hub, Food Court",
         "NAAC A+ Grade, 95%+ Placements, Research Excellence Award",
         "PES_University.jpg"),
        
        ("MS Ramaiah Institute of Technology",
         "MS Ramaiah Institute of Technology (MSRIT) is an autonomous engineering college established in 1962, known for quality education and research.",
         "https://www.msrit.edu", "admissions@msrit.edu", "+91-80-23600822",
         "MSR Nagar, Mathikere, Bengaluru - 560054",
         "Digital Library, Hostel, Sports Facilities, Research Centers, Incubation Cell",
         "NAAC A++ Grade, NBA Accredited, Top 25 Engineering Colleges",
         "MS_Ramaiah.jpg"),
        
        ("Christ University",
         "Christ University is a deemed university founded in 1969, offering diverse programs across multiple disciplines with a focus on holistic education.",
         "https://www.christuniversity.in", "admissions@christuniversity.in", "+91-80-40129100",
         "Hosur Road, Bengaluru - 560029",
         "Library, Hostel, Sports Complex, Chapel, Cafeteria, Gym, Auditorium",
         "NAAC A+ Grade, UGC Deemed University, International Collaborations",
         "Christ_University.jpg"),
    ]
    
    for detail in sample_details:
        try:
            c.execute('''
                INSERT OR IGNORE INTO college_details 
                (college_name, description, website, email, phone, address, facilities, achievements, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', detail)
        except:
            pass
    
    conn.commit()
    conn.close()

def get_college_details(college_name):
    """Get extended details for a college"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        SELECT description, website, email, phone, address, facilities, achievements, image_path
        FROM college_details WHERE college_name = ?
    ''', (college_name,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            'description': result[0],
            'website': result[1],
            'email': result[2],
            'phone': result[3],
            'address': result[4],
            'facilities': result[5],
            'achievements': result[6],
            'image_path': result[7]
        }
    return None

# Initialize database and college details
init_database()
init_college_details()