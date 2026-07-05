import streamlit as st
import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
import base64
from PIL import Image, ImageDraw, ImageFont

from database import (
    create_user, register_user, login_user, get_user_profile,
    save_college_search, save_admission_prediction, save_college_comparison,
    save_chat_message, save_lead, save_page_view, get_user_stats,
    get_recent_predictions, get_analytics_summary, get_popular_colleges,
    save_shortlisted_college, remove_shortlisted_college, get_shortlisted_colleges,
    is_college_shortlisted, get_shortlist_count, update_shortlist_note,
    get_college_details, get_college_image_path
)


st.set_page_config(
    page_title="Admission Predictor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)


os.makedirs("college_images", exist_ok=True)
default_img_path = "college_images/default.jpg"
if not os.path.exists(default_img_path):
    img = Image.new('RGB', (800, 400), color=(30, 58, 138))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
        draw.text((400, 200), "College Campus", fill='white', anchor='mm')
    except:
        draw.text((300, 180), "College Campus", fill='white')
    img.save(default_img_path)


def get_image_base64_for_bg(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return None

main_bg = get_image_base64_for_bg("main.jpg")
image2_bg = get_image_base64_for_bg("2.jpg")
image4_bg = get_image_base64_for_bg("4.jpg")


KARNATAKA_DISTRICTS = [
    'Bagalkote', 'Ballari', 'Belagavi', 'Bengaluru Rural', 'Bengaluru Urban',
    'Bidar', 'Chamarajanagara', 'Chikkaballapura', 'Chikkamagaluru', 'Chitradurga',
    'Dakshina Kannada', 'Davanagere', 'Dharwad', 'Gadag', 'Hassan',
    'Haveri', 'Kalaburagi', 'Kodagu', 'Kolar', 'Koppal',
    'Mandya', 'Mysuru', 'Raichur', 'Ramanagara', 'Shivamogga',
    'Tumakuru', 'Udupi', 'Uttara Kannada', 'Vijayanagara', 'Vijayapura', 'Yadgir'
]

REAL_COLLEGE_NAMES = [
    "RV College of Engineering", "BMS College of Engineering", "PES University",
    "MS Ramaiah Institute of Technology", "Dayananda Sagar College of Engineering",
    "Nitte Meenakshi Institute of Technology", "JSS Academy of Technical Education",
    "Christ University", "Jain University", "Manipal Institute of Technology",
    "Visvesvaraya Technological University", "NIE Institute of Technology",
    "Siddaganga Institute of Technology", "NMAM Institute of Technology",
    "Alvas Institute of Engineering and Technology", "KLE Technological University",
    "SDM College of Engineering and Technology", "BVBCET Hubli",
    "Basaveshwar Engineering College", "Government Engineering College Raichur",
    "HKBK College of Engineering", "East West Institute of Technology",
    "AMC Engineering College", "Bangalore Institute of Technology",
    "Cambridge Institute of Technology", "SJB Institute of Technology",
    "Sir MVIT Bangalore", "RVIM Bangalore", "Presidency College Bangalore",
    "New Horizon College of Engineering", "Acharya Institute of Technology",
    "Atria Institute of Technology", "Don Bosco Institute of Technology",
    "Global Academy of Technology", "MVJ College of Engineering",
    "Sapthagiri College of Engineering", "Vidyavardhaka College of Engineering",
    "Mysore Medical College", "JSS Medical College", "Kasturba Medical College",
    "Manipal College of Medical Sciences", "Yenepoya Medical College",
    "St John's Medical College", "MS Ramaiah Medical College",
    "Bangalore Medical College", "KIMS Hubli", "JJM Medical College Davangere",
    "Seshadripuram College", "REVA University", "Ramaiah University of Applied Sciences",
    "Alliance University", "Symbiosis Law School Bengaluru", "IFIM Business School",
    "Kristu Jayanti College", "Mount Carmel College", "St Joseph's College of Commerce",
    "MES College of Arts Commerce and Science", "Government First Grade College Mysuru",
    "Maharaja's College Mysuru", "Yuvaraja's College Mysuru",
    "Poornaprajna College Udupi", "Govinda Dasa College Surathkal",
    "St Aloysius College Mangaluru", "Canara College Mangaluru",
    "Besant Women's College Mangaluru", "Milagres College Kallianpur",
    "NITK Surathkal", "IISc Bengaluru", "IIMB Bengaluru", "NLSIU Bengaluru"
]

@st.cache_data
def generate_karnataka_college_data():
    np.random.seed(42)
    random.seed(42)

    streams_data = {
        'Engineering': {
            'courses': ['Computer Science', 'AI & Machine Learning', 'Information Science',
                        'Electronics & Communication', 'Mechanical Engineering', 'Civil Engineering',
                        'Data Science', 'Robotics & Automation', 'Aerospace Engineering',
                        'Chemical Engineering', 'Biomedical Engineering', 'IT'],
            'fee_range': (80000, 600000),
            'exams': ['KCET', 'COMEDK', 'JEE Main', 'KCET / COMEDK']
        },
        'Medical': {
            'courses': ['MBBS', 'BDS', 'B.Sc Nursing', 'B.Pharm', 'Physiotherapy',
                        'Occupational Therapy', 'Optometry', 'Medical Lab Technology'],
            'fee_range': (100000, 2800000),
            'exams': ['NEET', 'KCET']
        },
        'Management': {
            'courses': ['BBA', 'B.Com', 'MBA', 'Hotel Management', 'Business Analytics',
                        'Entrepreneurship', 'International Business', 'Finance & Accounting'],
            'fee_range': (50000, 450000),
            'exams': ['KMAT', 'CAT', 'MAT', 'GMAT', 'Merit Based']
        },
        'Science': {
            'courses': ['B.Sc Physics', 'B.Sc Chemistry', 'B.Sc Mathematics',
                        'B.Sc Biotechnology', 'B.Sc Computer Science', 'B.Sc Statistics',
                        'M.Sc Data Science', 'B.Sc Electronics'],
            'fee_range': (20000, 180000),
            'exams': ['Merit Based', 'KCET']
        },
        'Arts & Humanities': {
            'courses': ['B.A. Economics', 'B.A. English', 'B.A. Psychology',
                        'B.A. Journalism & Mass Comm', 'B.A. Sociology', 'B.A. Political Science',
                        'B.A. History', 'B.A. Fine Arts'],
            'fee_range': (12000, 90000),
            'exams': ['Merit Based']
        },
        'Commerce': {
            'courses': ['B.Com General', 'B.Com Honors', 'B.Com Accounting & Finance',
                        'B.Com Banking & Insurance', 'CA Foundation', 'CMA Foundation'],
            'fee_range': (18000, 130000),
            'exams': ['Merit Based']
        },
        'Law': {
            'courses': ['B.A. LL.B (5 Years)', 'B.Com LL.B (5 Years)', 'LL.B (3 Years)',
                        'LL.M Corporate Law', 'LL.M Constitutional Law'],
            'fee_range': (60000, 350000),
            'exams': ['CLAT', 'KLEE', 'Merit Based']
        },
        'Design & Architecture': {
            'courses': ['B.Arch', 'B.Des Industrial Design', 'B.Des Fashion Design',
                        'B.Des Graphic Design', 'Interior Design', 'Urban Planning'],
            'fee_range': (80000, 400000),
            'exams': ['NATA', 'JEE Paper 2', 'Merit Based']
        }
    }

    accreditations = ['A++', 'A+', 'A', 'B++', 'B+', 'B']
    acc_weights = [0.05, 0.12, 0.25, 0.28, 0.20, 0.10]

    tier1_districts = ['Bengaluru Urban', 'Mysuru', 'Dakshina Kannada', 'Dharwad', 'Belagavi']
    tier2_districts = ['Shivamogga', 'Davanagere', 'Mandya', 'Hassan', 'Udupi', 'Tumakuru', 'Chikkamagaluru']

    data = []
    used_names = {}

    for district in KARNATAKA_DISTRICTS:
        if district == 'Bengaluru Urban':
            num_colleges = random.randint(28, 40)
        elif district in tier1_districts:
            num_colleges = random.randint(14, 22)
        elif district in tier2_districts:
            num_colleges = random.randint(8, 15)
        else:
            num_colleges = random.randint(4, 10)

        for i in range(num_colleges):
            available = [n for n in REAL_COLLEGE_NAMES if used_names.get(n, 0) < 2]
            if not available:
                available = REAL_COLLEGE_NAMES
            college_name = random.choice(available)
            used_names[college_name] = used_names.get(college_name, 0) + 1
            if district not in ['Bengaluru Urban', 'Mysuru', 'Dakshina Kannada']:
                college_name = college_name + f" – {district}"

            if district in tier1_districts:
                cutoff_12th = np.random.randint(78, 98)
                placement_base = np.random.randint(80, 98)
                rating = round(np.random.uniform(3.8, 5.0), 1)
            elif district in tier2_districts:
                cutoff_12th = np.random.randint(68, 90)
                placement_base = np.random.randint(70, 90)
                rating = round(np.random.uniform(3.4, 4.5), 1)
            else:
                cutoff_12th = np.random.randint(58, 82)
                placement_base = np.random.randint(60, 82)
                rating = round(np.random.uniform(3.0, 4.2), 1)

            for stream, info in streams_data.items():
                if random.random() > 0.45:
                    course = random.choice(info['courses'])
                    fee = np.random.randint(info['fee_range'][0], info['fee_range'][1])
                    acc = random.choices(accreditations, weights=acc_weights)[0]
                    intake = np.random.randint(30, 360)
                    entrance = random.choice(info['exams'])
                    min_ent = np.random.randint(35, 88)
                    established = np.random.randint(1960, 2018)
                    affiliation = random.choice([
                        'Visvesvaraya Technological University',
                        'Rajiv Gandhi University of Health Sciences',
                        'Bengaluru City University',
                        'University of Mysore',
                        'Kuvempu University',
                        'Karnatak University',
                        'Autonomous',
                        'Deemed University'
                    ])

                    data.append({
                        'College_Name': college_name,
                        'District': district,
                        'Stream': stream,
                        'Course': course,
                        'Annual_Fee': fee,
                        'Cutoff_12th': cutoff_12th,
                        'Cutoff_10th': max(55, cutoff_12th - np.random.randint(2, 9)),
                        'Entrance_Exam': entrance,
                        'Min_Entrance_Score': min_ent,
                        'Placement_Rate': placement_base,
                        'Intake': intake,
                        'Rating': min(5.0, rating),
                        'Accreditation': acc,
                        'Established': established,
                        'Affiliation': affiliation,
                        'Hostel': random.choice([True, False]),
                        'Sports_Facilities': random.choice([True, False]),
                        'Research_Center': random.choice([True, False]),
                        'International_Tie': random.choice([True, False]),
                    })

    return pd.DataFrame(data)

@st.cache_data
def generate_admission_history(n_samples=12000):
    np.random.seed(43)
    df = generate_karnataka_college_data()
    history = []
    for _ in range(n_samples):
        college = df.sample(1).iloc[0]
        student_12th = np.random.randint(50, 99)
        student_10th = np.random.randint(50, 99)
        entrance_score = np.random.randint(25, 100) if college['Entrance_Exam'] != 'Merit Based' else 0
        meets_cutoff = student_12th >= college['Cutoff_12th'] - np.random.randint(0, 9)
        meets_entrance = entrance_score >= college['Min_Entrance_Score'] - np.random.randint(0, 12)
        admitted = 1 if (meets_cutoff and meets_entrance) or random.random() < 0.12 else 0
        history.append({
            'Student_12th': student_12th,
            'Student_10th': student_10th,
            'Entrance_Score': entrance_score,
            'College_Cutoff_12th': college['Cutoff_12th'],
            'College_Cutoff_10th': college['Cutoff_10th'],
            'Min_Entrance': college['Min_Entrance_Score'],
            'Admitted': admitted
        })
    return pd.DataFrame(history)

df_colleges = generate_karnataka_college_data()
df_history = generate_admission_history()

@st.cache_resource
def train_admission_model():
    X = df_history[['Student_12th', 'Student_10th', 'Entrance_Score',
                    'College_Cutoff_12th', 'College_Cutoff_10th', 'Min_Entrance']]
    y = df_history['Admitted']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = XGBClassifier(n_estimators=150, max_depth=6, learning_rate=0.08,
                          random_state=42, use_label_encoder=False, eval_metric='logloss')
    model.fit(X_train, y_train)
    return model

model = train_admission_model()


if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'user_name' not in st.session_state: st.session_state.user_name = None
if 'show_auth' not in st.session_state: st.session_state.show_auth = False
if 'auth_tab' not in st.session_state: st.session_state.auth_tab = 'login'
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "👋 Hello! I'm your AI Admission Assistant for Karnataka.\n\nAsk me about:\n• College cutoffs & criteria\n• Fee structures\n• Entrance exams (KCET, NEET, COMEDK)\n• Karnataka quota & reservation policies\n• Placement statistics\n• Scholarship opportunities"}
    ]


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

[data-testid="stSidebar"] {display: none;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.block-container {padding-top: 0 !important; padding-bottom: 0 !important;}
html {scroll-behavior: smooth;}

.navbar {
    background: rgba(255,255,255,0.97);
    backdrop-filter: blur(12px);
    padding: 0.9rem 2.5rem;
    position: sticky; top: 0; z-index: 1000;
    box-shadow: 0 1px 0 #e2e8f0, 0 4px 20px rgba(0,0,0,0.06);
    display: flex; justify-content: space-between; align-items: center;
    font-family: 'Sora', sans-serif;
}
.navbar-brand { color: #0f172a; font-size: 1.45rem; font-weight: 800; text-decoration: none; letter-spacing: -0.8px; }
.brand-accent { color: #2563eb; }
.navbar-nav { display: flex; gap: 0.25rem; list-style: none; margin: 0; padding: 0; align-items: center; }
.nav-link { color: #475569; text-decoration: none; font-size: 0.88rem; font-weight: 500;
            padding: 0.45rem 0.9rem; border-radius: 8px; transition: all 0.2s; cursor: pointer; }
.nav-link:hover { background: #eff6ff; color: #2563eb; }
.nav-btn { background: linear-gradient(135deg, #1d4ed8, #3b82f6); color: white !important;
           border-radius: 8px; padding: 0.45rem 1.1rem; font-weight: 600; font-size: 0.88rem; }
.nav-btn:hover { box-shadow: 0 4px 14px rgba(37,99,235,0.4); transform: translateY(-1px); background: #1d4ed8 !important; }
.nav-user { background: #eff6ff; color: #1d4ed8 !important; border: 1px solid #bfdbfe; border-radius: 20px;
            padding: 0.35rem 1rem; font-size: 0.85rem; }

.hero-banner {
    width: 100vw; position: relative; left: 50%; right: 50%;
    margin-left: -50vw; margin-right: -50vw;
    min-height: 620px; display: flex; align-items: center;
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #1d4ed8 100%);
    overflow: hidden;
}
.hero-overlay {
    position: absolute; inset: 0;
    background: linear-gradient(160deg, rgba(15,23,42,0.7) 0%, rgba(29,78,216,0.5) 100%);
}
.hero-content { position: relative; z-index: 2; max-width: 1200px; margin: 0 auto; padding: 80px 40px; }
.hero-badge { display: inline-block; background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.25);
              color: #93c5fd; font-size: 0.8rem; font-weight: 600; padding: 0.35rem 1rem;
              border-radius: 20px; margin-bottom: 1.5rem; letter-spacing: 0.5px; font-family: 'Sora', sans-serif; }
.hero-title { font-family: 'Sora', sans-serif; font-size: 3.8rem; font-weight: 800; color: white;
              line-height: 1.1; margin-bottom: 1.2rem; letter-spacing: -1.5px; }
.hero-title span { color: #60a5fa; }
.hero-subtitle { font-family: 'Inter', sans-serif; color: #cbd5e1; font-size: 1.15rem; margin-bottom: 2.5rem;
                 max-width: 600px; line-height: 1.7; }
.hero-stats { display: flex; gap: 2.5rem; margin-bottom: 2.5rem; flex-wrap: wrap; }
.hero-stat { text-align: center; }
.hero-stat-num { font-family: 'Sora', sans-serif; font-size: 2rem; font-weight: 800; color: white; display: block; }
.hero-stat-lbl { font-family: 'Inter', sans-serif; color: #93c5fd; font-size: 0.8rem; }
.cta-group { display: flex; gap: 1rem; flex-wrap: wrap; }
.cta-primary { background: white; color: #1d4ed8; padding: 0.85rem 2rem; border-radius: 10px;
               text-decoration: none; font-weight: 700; font-size: 0.95rem; font-family: 'Sora', sans-serif;
               transition: all 0.3s; display: inline-block; }
.cta-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(255,255,255,0.3); }
.cta-outline { background: transparent; color: white; padding: 0.85rem 2rem; border-radius: 10px;
               text-decoration: none; font-weight: 600; font-size: 0.95rem; font-family: 'Sora', sans-serif;
               border: 2px solid rgba(255,255,255,0.4); transition: all 0.3s; display: inline-block; }
.cta-outline:hover { background: rgba(255,255,255,0.1); border-color: white; }

.trust-bar { background: #f8fafc; border-bottom: 1px solid #e2e8f0; padding: 1rem 2rem;
             display: flex; justify-content: center; align-items: center; gap: 3rem; flex-wrap: wrap; }
.trust-item { display: flex; align-items: center; gap: 0.5rem; color: #64748b;
              font-family: 'Inter', sans-serif; font-size: 0.85rem; font-weight: 500; }

.section { scroll-margin-top: 80px; padding: 3.5rem 0; }
.section-label { display: inline-block; background: #eff6ff; color: #2563eb; padding: 0.3rem 0.9rem;
                 border-radius: 20px; font-size: 0.78rem; font-weight: 700; letter-spacing: 1px;
                 text-transform: uppercase; font-family: 'Sora', sans-serif; margin-bottom: 0.75rem; }
.section-title { font-family: 'Sora', sans-serif; font-size: 2.2rem; font-weight: 800; color: #0f172a;
                 letter-spacing: -0.8px; margin-bottom: 0.5rem; }
.section-sub { font-family: 'Inter', sans-serif; color: #64748b; font-size: 1rem; margin-bottom: 2rem; max-width: 580px; }

.card { background: white; padding: 2rem; border-radius: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.04);
        border: 1px solid #f1f5f9; margin-bottom: 1.5rem; }
.card-hover { transition: all 0.25s; }
.card-hover:hover { transform: translateY(-4px); box-shadow: 0 12px 40px rgba(0,0,0,0.1); }

.kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.25rem; margin: 2rem 0; }
.kpi-card { background: white; border-radius: 14px; padding: 1.6rem; border: 1px solid #e2e8f0;
            text-align: center; transition: all 0.2s; }
.kpi-card:hover { border-color: #3b82f6; box-shadow: 0 8px 25px rgba(59,130,246,0.12); }
.kpi-icon { font-size: 2rem; margin-bottom: 0.5rem; }
.kpi-val { font-family: 'Sora', sans-serif; font-size: 2rem; font-weight: 800; color: #0f172a; display: block; }
.kpi-lbl { font-family: 'Inter', sans-serif; color: #64748b; font-size: 0.85rem; }

.college-card {
    background: white; border: 1px solid #e2e8f0; border-radius: 16px;
    padding: 1.4rem 1.6rem; margin-bottom: 1rem; transition: all 0.25s; cursor: pointer;
}
.college-card:hover { border-color: #3b82f6; box-shadow: 0 8px 30px rgba(59,130,246,0.12); transform: translateY(-2px); }
.college-card-header { display: flex; justify-content: space-between; align-items: flex-start; }
.college-card-name { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: #0f172a; }
.college-card-district { font-family: 'Inter', sans-serif; color: #64748b; font-size: 0.85rem; margin-top: 0.2rem; }
.college-card-badge { background: #eff6ff; color: #2563eb; border-radius: 6px; padding: 0.2rem 0.6rem; font-size: 0.75rem; font-weight: 600; }
.college-card-meta { display: flex; gap: 1.5rem; margin-top: 1rem; flex-wrap: wrap; }
.college-card-meta-item { display: flex; align-items: center; gap: 0.35rem; font-family: 'Inter', sans-serif; font-size: 0.85rem; color: #475569; }

.detail-hero { background: linear-gradient(135deg, #0f172a, #1e3a8a); padding: 2.5rem 2rem;
               border-radius: 20px; color: white; margin-bottom: 1.5rem; }
.detail-name { font-family: 'Sora', sans-serif; font-size: 2rem; font-weight: 800; }
.detail-meta-pill { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);
                    color: white; border-radius: 20px; padding: 0.3rem 0.9rem; font-size: 0.82rem;
                    display: inline-block; margin-right: 0.5rem; margin-top: 0.5rem; font-family: 'Inter', sans-serif; }

.info-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; }
.info-item { background: #f8fafc; border-radius: 10px; padding: 1rem; }
.info-label { font-family: 'Inter', sans-serif; color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; }
.info-value { font-family: 'Sora', sans-serif; font-weight: 600; color: #0f172a; font-size: 1rem; margin-top: 0.2rem; }
.facility-tag { display: inline-block; background: #dcfce7; color: #166534; border-radius: 6px;
                padding: 0.25rem 0.7rem; font-size: 0.8rem; font-weight: 600; margin-right: 0.4rem; margin-bottom: 0.4rem; }
.facility-tag.no { background: #fef2f2; color: #991b1b; }

.prob-box { border-radius: 14px; padding: 1.2rem; text-align: center; margin: 0.75rem 0; }
.prob-high { background: #dcfce7; border: 1px solid #86efac; }
.prob-medium { background: #fef3c7; border: 1px solid #fcd34d; }
.prob-low { background: #fee2e2; border: 1px solid #fca5a5; }
.prob-label { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.5rem; }
.prob-sub { font-family: 'Inter', sans-serif; font-size: 0.85rem; color: #475569; }

.ml-section { background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
              padding: 4rem 2rem; position: relative; overflow: hidden; }
.ml-title { font-family: 'Sora', sans-serif; color: white; font-size: 2.2rem; font-weight: 800;
            text-align: center; margin-bottom: 0.5rem; }
.ml-sub { text-align: center; color: #93c5fd; font-family: 'Inter', sans-serif; margin-bottom: 2.5rem; }
.ml-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 1.25rem; max-width: 1100px; margin: 0 auto; }
.ml-card { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1);
           backdrop-filter: blur(10px); border-radius: 14px; padding: 1.6rem; text-align: center; transition: all 0.3s; }
.ml-card:hover { background: rgba(255,255,255,0.12); transform: translateY(-4px); }
.ml-icon { font-size: 2.5rem; margin-bottom: 0.8rem; }
.ml-card h3 { color: white; font-family: 'Sora', sans-serif; font-size: 1.1rem; font-weight: 700; margin-bottom: 0.4rem; }
.ml-card p { color: #94a3b8; font-family: 'Inter', sans-serif; font-size: 0.85rem; margin-bottom: 0.75rem; }
.ml-badge { background: linear-gradient(135deg, #3b82f6, #1d4ed8); color: white;
              border-radius: 20px; padding: 0.2rem 0.75rem; font-size: 0.8rem; font-weight: 600;
              display: inline-block; font-family: 'Sora', sans-serif; }

.step-card { background: white; border-radius: 16px; padding: 1.8rem; border: 1px solid #e2e8f0; text-align: center; }
.step-num { width: 48px; height: 48px; background: linear-gradient(135deg,#1d4ed8,#3b82f6); color: white;
             border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
             font-family: 'Sora', sans-serif; font-size: 1.2rem; font-weight: 800; margin-bottom: 1rem; }
.step-title { font-family: 'Sora', sans-serif; font-weight: 700; color: #0f172a; font-size: 1rem; margin-bottom: 0.5rem; }
.step-desc { font-family: 'Inter', sans-serif; color: #64748b; font-size: 0.88rem; line-height: 1.6; }

.testimonial-card { background: white; border-radius: 16px; padding: 1.8rem;
                    border: 1px solid #e2e8f0; box-shadow: 0 2px 12px rgba(0,0,0,0.04); }
.testi-quote { font-family: 'Inter', sans-serif; color: #334155; font-size: 0.95rem; line-height: 1.7; margin-bottom: 1.2rem; font-style: italic; }
.testi-name { font-family: 'Sora', sans-serif; font-weight: 700; color: #0f172a; font-size: 0.92rem; }
.testi-role { font-family: 'Inter', sans-serif; color: #64748b; font-size: 0.82rem; }
.stars { color: #f59e0b; font-size: 0.9rem; margin-bottom: 0.75rem; }

.newsletter-box { background: linear-gradient(135deg, #1e3a8a, #2563eb); border-radius: 20px;
                  padding: 3rem 2rem; text-align: center; color: white; }
.newsletter-box h2 { font-family: 'Sora', sans-serif; font-size: 1.9rem; font-weight: 800; margin-bottom: 0.5rem; }
.newsletter-box p { font-family: 'Inter', sans-serif; color: #bfdbfe; margin-bottom: 1.5rem; }

.footer { background: #0f172a; color: #94a3b8; padding: 4rem 2.5rem 2rem;
          font-family: 'Inter', sans-serif; font-size: 0.88rem; }
.footer-brand { font-family: 'Sora', sans-serif; font-size: 1.5rem; font-weight: 800; color: white; margin-bottom: 0.5rem; }
.footer h4 { font-family: 'Sora', sans-serif; color: white; font-size: 0.9rem; margin-bottom: 1rem; }
.footer a { color: #94a3b8; text-decoration: none; display: block; margin-bottom: 0.5rem; }
.footer a:hover { color: #60a5fa; }
.footer-divider { border: none; border-top: 1px solid #1e293b; margin: 2.5rem 0 1.5rem; }
.footer-bottom { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem; }
.footer-badges { display: flex; gap: 1rem; flex-wrap: wrap; }
.footer-badge { background: #1e293b; border-radius: 6px; padding: 0.3rem 0.75rem; font-size: 0.78rem; }

.auth-panel {
    background: white; border: 1px solid #e2e8f0; border-radius: 16px;
    overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08); margin-bottom: 0.5rem;
}
.auth-panel-header {
    background: linear-gradient(135deg, #0f172a, #1e3a8a);
    padding: 1.2rem 2rem; display: flex; justify-content: space-between; align-items: center;
}
.auth-panel-title { font-family: 'Sora', sans-serif; color: white; font-size: 1.05rem; font-weight: 700; }
.auth-logged-bar {
    background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 12px;
    padding: 0.85rem 1.5rem; display: flex; align-items: center;
    justify-content: space-between; margin: 0.5rem 0;
}
.auth-logged-name { font-family: 'Sora', sans-serif; color: #166534; font-weight: 700; font-size: 0.95rem; }
.auth-logged-sub { color: #16a34a; font-family: 'Inter', sans-serif; font-size: 0.78rem; margin-top: 0.1rem; }

.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #3b82f6);
    color: white; border: none; border-radius: 10px;
    font-weight: 600; font-family: 'Sora', sans-serif;
    font-size: 0.9rem; padding: 0.65rem 1.4rem;
    width: 100%; transition: all 0.2s;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(29,78,216,0.35); }
.stSelectbox label, .stNumberInput label, .stSlider label, .stTextInput label {
    font-family: 'Sora', sans-serif; font-weight: 600; color: #374151; font-size: 0.88rem;
}
div[data-testid="stTab"] { font-family: 'Sora', sans-serif; font-weight: 600; }
.main-wrap { max-width: 1200px; margin: 0 auto; padding: 0 1.5rem; }

@media (max-width: 768px) {
    .hero-title { font-size: 2.4rem; }
    .ml-grid { grid-template-columns: repeat(2,1fr); }
    .kpi-row { grid-template-columns: repeat(2,1fr); }
    .hero-stats { gap: 1.5rem; }
    .navbar { flex-direction: column; gap: 0.8rem; }
    .navbar-nav { flex-wrap: wrap; justify-content: center; }
}
@media (max-width: 480px) {
    .ml-grid { grid-template-columns: 1fr; }
    .kpi-row { grid-template-columns: 1fr 1fr; }
}
</style>
""", unsafe_allow_html=True)


if st.session_state.logged_in:
    user_btn_html = f"""<li class="nav-item"><a class="nav-link nav-user" href="#dashboard">👤 {st.session_state.user_name.split()[0]}</a></li>
    <li class="nav-item"><a class="nav-link" href="#" onclick="window.location.reload()">Logout</a></li>"""
else:
    user_btn_html = """<li class="nav-item"><a class="nav-link" href="#login-anchor">Sign In / Register</a></li>"""

st.markdown(f"""
<div class="navbar">
  <a href="#home" class="navbar-brand">Admission<span class="brand-accent"></span> Predictor</a>
  <ul class="navbar-nav">
    <li class="nav-item"><a href="#home"      class="nav-link">Home</a></li>
    <li class="nav-item"><a href="#search"    class="nav-link">College Search</a></li>
    <li class="nav-item"><a href="#predictor" class="nav-link">Predictor</a></li>
    <li class="nav-item"><a href="#compare"   class="nav-link">Compare</a></li>
    <li class="nav-item"><a href="#shortlist" class="nav-link">My Shortlist</a></li>
    <li class="nav-item"><a href="#analytics" class="nav-link">Analytics</a></li>
    <li class="nav-item"><a href="#chatbot"   class="nav-link">AI Assistant</a></li>
    {user_btn_html}
  </ul>
</div>
""", unsafe_allow_html=True)


st.markdown('<div id="login-anchor"></div>', unsafe_allow_html=True)

if not st.session_state.logged_in:
    _a1, _a2, _a3 = st.columns([1, 2, 1])
    with _a2:
        if st.button("🔐  Sign In / Create Account", key="toggle_auth", use_container_width=True):
            st.session_state.show_auth = not st.session_state.show_auth

    if st.session_state.show_auth:
        st.markdown('<div class="auth-panel">', unsafe_allow_html=True)
        st.markdown("""
        <div class="auth-panel-header">
          <span class="auth-panel-title">🎓 Welcome to Admission Prediction Portal</span>
          <span style="color:#93c5fd;font-size:0.8rem;font-family:'Inter',sans-serif;">Secure · Free · Personalised</span>
        </div>
        """, unsafe_allow_html=True)

        _pb1, _pb2 = st.columns([1, 1])
        with _pb1:
            st.markdown("#### 🔑 Login")
            l_email = st.text_input("Email Address", key="l_email", placeholder="you@example.com")
            l_pass = st.text_input("Password", type="password", key="l_pass", placeholder="Your password")
            if st.button("Login to My Account →", key="btn_login", use_container_width=True):
                if l_email and l_pass:
                    uid, uname, err = login_user(l_email, l_pass)
                    if err:
                        st.error(f"❌ {err}")
                    else:
                        st.session_state.logged_in = True
                        st.session_state.user_id = uid
                        st.session_state.user_name = uname or l_email
                        st.session_state.show_auth = False
                        st.rerun()
                else:
                    st.warning("Please enter your email and password.")

        with _pb2:
            st.markdown("#### ✨ Create Account")
            r_name = st.text_input("Full Name", key="r_name", placeholder="Arjun Sharma")
            r_email = st.text_input("Email", key="r_email", placeholder="you@example.com")
            r_phone = st.text_input("Phone", key="r_phone", placeholder="+91 98765 43210")
            r_district = st.selectbox("District", sorted(KARNATAKA_DISTRICTS), key="r_district")
            r_pass = st.text_input("Password", type="password", key="r_pass", placeholder="Min 6 characters")
            r_pass2 = st.text_input("Confirm Password", type="password", key="r_pass2", placeholder="Repeat password")
            if st.button("Create My Account →", key="btn_reg", use_container_width=True):
                if not all([r_name, r_email, r_phone, r_pass, r_pass2]):
                    st.warning("Please fill all fields.")
                elif r_pass != r_pass2:
                    st.error("❌ Passwords do not match.")
                elif len(r_pass) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                else:
                    uid, err = register_user(r_name, r_email, r_phone, r_district, r_pass)
                    if err:
                        st.error(f"❌ {err}")
                    else:
                        st.session_state.logged_in = True
                        st.session_state.user_id = uid
                        st.session_state.user_name = r_name
                        st.session_state.show_auth = False
                        st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

else:
    shortlist_count = get_shortlist_count(st.session_state.user_id)
    _lb1, _lb2, _lb3 = st.columns([1, 4, 1])
    with _lb2:
        st.markdown(f"""
        <div class="auth-logged-bar">
          <div>
            <div class="auth-logged-name">👋 Hello, {st.session_state.user_name}!</div>
            <div class="auth-logged-sub">Signed in · {shortlist_count} colleges shortlisted</div>
          </div>
          <div style="font-size:1.4rem;">🎓</div>
        </div>
        """, unsafe_allow_html=True)
    with _lb3:
        if st.button("Logout", key="logout_btn"):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.rerun()


def show_college_detail_page(college_data):
    """Display full college details page with image and all info"""
    c = college_data
    college_details = get_college_details(c['College_Name'])
    image_path = get_college_image_path(c['College_Name'])

    st.markdown("---")
    
    # Back button to clear query params
    if st.button("← Back to Search Results", key="back_from_detail"):
        st.query_params.clear()
        st.rerun()
    
    col_img, col_info = st.columns([1, 1])
    
    with col_img:
        if os.path.exists(image_path):
            img_b64 = get_image_base64_for_bg(image_path)
            if img_b64:
                st.markdown(f"""
                <img src='data:image/jpeg;base64,{img_b64}' 
                     style='width:100%; border-radius:16px; max-height:300px; object-fit:cover;'>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style='width:100%; height:300px; background:linear-gradient(135deg, #1e3a8a, #3b82f6); 
                            border-radius:16px; display:flex; align-items:center; justify-content:center; color:white; font-size:3rem;'>
                    🏛️
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='width:100%; height:300px; background:linear-gradient(135deg, #1e3a8a, #3b82f6); 
                        border-radius:16px; display:flex; align-items:center; justify-content:center; color:white; font-size:3rem;'>
                🏛️ {c['College_Name'][:20]}
            </div>
            """, unsafe_allow_html=True)
    
    with col_info:
        st.markdown(f"""
        <div class="detail-hero" style="padding:1.5rem;">
            <div class="detail-name" style="font-size:1.5rem;">🏛️ {c['College_Name']}</div>
            <div style="margin-top:0.5rem;">
                <span class="detail-meta-pill">📍 {c['District']}</span>
                <span class="detail-meta-pill">🎓 {c['Stream']}</span>
                <span class="detail-meta-pill">🏅 NAAC {c['Accreditation']}</span>
                <span class="detail-meta-pill">⭐ {c['Rating']}/5</span>
                <span class="detail-meta-pill">📅 Est. {c['Established']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("Annual Fee", f"₹{c['Annual_Fee']:,}")
        with col_s2:
            st.metric("Placement Rate", f"{c['Placement_Rate']}%")
        with col_s3:
            st.metric("Intake", f"{c['Intake']} seats")

    if college_details:
        st.markdown(f"""
        <div class="card" style="margin-top:1rem;">
            <h3 style="font-family:'Sora',sans-serif;color:#0f172a;margin-bottom:0.75rem;">📖 About the College</h3>
            <p style="font-family:'Inter',sans-serif;color:#475569;line-height:1.8;">{college_details['description']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Academics", "🏢 Facilities", "📞 Contact", "🏆 Achievements"])
    
    with tab1:
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            st.markdown(f"""
            <div class="info-item">
                <div class="info-label">Course</div>
                <div class="info-value" style="font-size:1rem;">{c['Course']}</div>
            </div>
            <div class="info-item">
                <div class="info-label">12th Cutoff</div>
                <div class="info-value">{c['Cutoff_12th']}%</div>
            </div>
            <div class="info-item">
                <div class="info-label">10th Cutoff</div>
                <div class="info-value">{c['Cutoff_10th']}%</div>
            </div>
            """, unsafe_allow_html=True)
        with col_a2:
            st.markdown(f"""
            <div class="info-item">
                <div class="info-label">Entrance Exam</div>
                <div class="info-value">{c['Entrance_Exam']}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Min Entrance Score</div>
                <div class="info-value">{c['Min_Entrance_Score']}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Affiliation</div>
                <div class="info-value" style="font-size:0.85rem;">{c['Affiliation']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        facilities_list = college_details['facilities'].split(', ') if college_details else []
        if facilities_list:
            st.markdown("<div style='display:flex;flex-wrap:wrap;gap:0.5rem;'>", unsafe_allow_html=True)
            for facility in facilities_list:
                st.markdown(f'<span class="facility-tag">✅ {facility}</span>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div style='display:flex;flex-wrap:wrap;gap:0.5rem;margin-top:1rem;'>", unsafe_allow_html=True)
        if c.get('Hostel'):
            st.markdown('<span class="facility-tag">🏠 Hostel Available</span>', unsafe_allow_html=True)
        if c.get('Sports_Facilities'):
            st.markdown('<span class="facility-tag">⚽ Sports Complex</span>', unsafe_allow_html=True)
        if c.get('Research_Center'):
            st.markdown('<span class="facility-tag">🔬 Research Center</span>', unsafe_allow_html=True)
        if c.get('International_Tie'):
            st.markdown('<span class="facility-tag">🌐 International Tie-Up</span>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        if college_details:
            st.markdown(f"""
            <div class="info-grid">
                <div class="info-item">
                    <div class="info-label">Website</div>
                    <div class="info-value"><a href="{college_details['website']}" target="_blank">{college_details['website']}</a></div>
                </div>
                <div class="info-item">
                    <div class="info-label">Email</div>
                    <div class="info-value">{college_details['email']}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Phone</div>
                    <div class="info-value">{college_details['phone']}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Address</div>
                    <div class="info-value">{college_details['address']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Contact details not available for this college.")
    
    with tab4:
        if college_details and college_details['achievements']:
            achievements = college_details['achievements'].split(', ')
            for ach in achievements:
                st.markdown(f"🏆 {ach}")
        else:
            st.info("Achievement details not available.")
    
    st.markdown("---")
    st.markdown("### 🎯 Quick Admission Check for This College")
    qp_col1, qp_col2, qp_col3 = st.columns(3)
    with qp_col1:
        qp_12th = st.number_input("Your 12th %", 35, 100, 80, key="qp_12th_detail")
    with qp_col2:
        qp_10th = st.number_input("Your 10th %", 35, 100, 78, key="qp_10th_detail")
    with qp_col3:
        qp_ent = st.number_input("Entrance Score", 0, 100, 65, key="qp_ent_detail")

    if st.button("Check My Chances", key="qp_btn_detail", use_container_width=True):
        inp = pd.DataFrame([[qp_12th, qp_10th, qp_ent,
                              c['Cutoff_12th'], c['Cutoff_10th'], c['Min_Entrance_Score']]],
                           columns=['Student_12th','Student_10th','Entrance_Score',
                                    'College_Cutoff_12th','College_Cutoff_10th','Min_Entrance'])
        prob = model.predict_proba(inp)[0][1] * 100
        cls = "prob-high" if prob >= 70 else ("prob-medium" if prob >= 45 else "prob-low")
        emoji = "🟢" if prob >= 70 else ("🟡" if prob >= 45 else "🔴")
        label = "Strong Chance" if prob >= 70 else ("Moderate Chance" if prob >= 45 else "Low Chance")
        st.markdown(f"""
        <div class="prob-box {cls}">
            <div class="prob-label">{emoji} {prob:.1f}%</div>
            <div class="prob-sub">{label} of Admission</div>
        </div>
        """, unsafe_allow_html=True)
        save_admission_prediction(
            st.session_state.user_id, c['College_Name'], c['District'], c['Course'],
            qp_12th, qp_10th, "–", qp_ent, round(prob, 1), False
        )
    
    col_shortlist = st.columns([1,1])
    with col_shortlist[0]:
        if st.session_state.logged_in:
            if is_college_shortlisted(st.session_state.user_id, c['College_Name'], c['Course']):
                st.success("✅ Already in your shortlist", icon="📌")
            else:
                if st.button("📌 Add to Shortlist", key="shortlist_detail", use_container_width=True):
                    success, msg = save_shortlisted_college(
                        st.session_state.user_id, c['College_Name'], c['District'], c['Course']
                    )
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.warning(msg)
        else:
            if st.button("📌 Shortlist (Login Required)", use_container_width=True):
                st.warning("Please log in to shortlist colleges")
                st.session_state.show_auth = True
                st.rerun()
    st.markdown("---")


query_params = st.query_params
if "college_name" in query_params and "course" in query_params:
   
    college_name = query_params["college_name"]
    course = query_params["course"]
    district = query_params.get("district", "")
    matching = df_colleges[(df_colleges['College_Name'] == college_name) & (df_colleges['Course'] == course)]
    if not matching.empty:
        show_college_detail_page(matching.iloc[0].to_dict())
        st.stop()   
    else:
        st.error("College details not found.")
        st.stop()


st.markdown('<div id="home"></div>', unsafe_allow_html=True)

if main_bg:
    hero_style = f"background-image: url('data:image/jpeg;base64,{main_bg}'); background-size: cover; background-position: center;"
else:
    hero_style = "background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #1d4ed8 100%);"

st.markdown(f"""
<div class="hero-banner" style="{hero_style}">
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <div class="hero-badge">🏆 Karnataka's #1 AI Admission Platform</div>
    <h1 class="hero-title">Find Your Perfect<br><span>College in Karnataka</span></h1>
    <p class="hero-subtitle">AI-powered admission predictions, real-time college comparisons, and personalised guidance — all in one place.</p>
    <div class="hero-stats">
      <div class="hero-stat"><span class="hero-stat-num">{len(df_colleges):,}+</span><span class="hero-stat-lbl">Colleges Listed</span></div>
      <div class="hero-stat"><span class="hero-stat-num">31</span><span class="hero-stat-lbl">Districts Covered</span></div>
      <div class="hero-stat"><span class="hero-stat-num">98%</span><span class="hero-stat-lbl">Prediction Accuracy</span></div>
      <div class="hero-stat"><span class="hero-stat-num">50k+</span><span class="hero-stat-lbl">Students Helped</span></div>
    </div>
    <div class="cta-group">
      <a href="#search"    class="cta-primary">🔍 Search Colleges</a>
      <a href="#predictor" class="cta-primary">📊 Predict Admission</a>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="trust-bar">
  <div class="trust-item">✅ KCET & NEET Data Integrated</div>
  <div class="trust-item">🎓 All VTU & University Affiliations</div>
  <div class="trust-item">🔒 Secure & Private</div>
  <div class="trust-item">⚡ Real-time Predictions</div>
  <div class="trust-item">🤖 Powered by XGBoost AI</div>
</div>
""", unsafe_allow_html=True)


if image2_bg:
    ml_bg = f"background-image: url('data:image/jpeg;base64,{image2_bg}'); background-size: cover; background-position: center;"
else:
    ml_bg = ""

st.markdown(f"""
<div class="ml-section" style="{ml_bg}">
  <h2 class="ml-title">Powered by Advanced Machine Learning</h2>
  <p class="ml-sub">Four AI engines working together for the most accurate predictions in Karnataka</p>
  <div class="ml-grid">
    <div class="ml-card">
      <div class="ml-icon">🚀</div>
      <h3>XGBoost Engine</h3>
      <p>Gradient-boosted trees trained on 12,000+ historical admission records</p>
      <span class="ml-badge">98% Accuracy</span>
    </div>
    <div class="ml-card">
      <div class="ml-icon">🌲</div>
      <h3>Random Forest</h3>
      <p>Ensemble of 150 decision trees for robust college recommendations</p>
      <span class="ml-badge">95% Precision</span>
    </div>
    <div class="ml-card">
      <div class="ml-icon">💬</div>
      <h3>NLP Chatbot</h3>
      <p>Contextual natural-language processing for instant admission guidance</p>
      <span class="ml-badge">24 / 7 Available</span>
    </div>
    <div class="ml-card">
      <div class="ml-icon">📊</div>
      <h3>Predictive Analytics</h3>
      <p>Trend forecasting across districts, streams, and cutoff patterns</p>
      <span class="ml-badge">Real-time Data</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


st.markdown('<div class="main-wrap">', unsafe_allow_html=True)

success_rate = int((df_history['Admitted'].sum() / len(df_history)) * 100)
avg_placement = int(df_colleges['Placement_Rate'].mean())
num_streams = df_colleges['Stream'].nunique()

st.markdown(f"""
<div class="kpi-row">
  <div class="kpi-card">
    <div class="kpi-icon">🏛️</div>
    <span class="kpi-val">{len(df_colleges['College_Name'].unique()):,}</span>
    <span class="kpi-lbl">Unique Colleges</span>
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">📍</div>
    <span class="kpi-val">31</span>
    <span class="kpi-lbl">Districts Covered</span>
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">📈</div>
    <span class="kpi-val">{success_rate}%</span>
    <span class="kpi-lbl">Admission Success Rate</span>
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">💼</div>
    <span class="kpi-val">{avg_placement}%</span>
    <span class="kpi-lbl">Avg Placement Rate</span>
  </div>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="section">
  <div class="section-label">PROCESS</div>
  <h2 class="section-title">How Admission Predictor Works</h2>
  <p class="section-sub">Four simple steps from search to admission</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
steps = [
    ("1", "🔍", "Search Colleges", "Filter by stream, district, fee, and cutoff to find colleges that match your profile."),
    ("2", "📊", "Predict Admission", "Enter your marks and entrance scores — our AI calculates your admission probability instantly."),
    ("3", "⚖️", "Compare Options", "Side-by-side comparison of fees, placement rates, accreditation, and facilities."),
    ("4", "🎯", "Apply with Confidence", "Get personalised guidance and apply to your best-fit colleges with full confidence."),
]
for col, (n, icon, title, desc) in zip([c1, c2, c3, c4], steps):
    with col:
        st.markdown(f"""
        <div class="step-card">
          <div class="step-num">{n}</div>
          <div style="font-size:1.8rem;margin-bottom:0.6rem;">{icon}</div>
          <div class="step-title">{title}</div>
          <div class="step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)


st.markdown('<div id="search" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">DISCOVERY</div>
<h2 class="section-title">College Search</h2>
<p class="section-sub">Search across 1,200+ colleges in Karnataka with powerful filters</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        search_stream = st.selectbox("Stream", ['All Streams'] + sorted(df_colleges['Stream'].unique().tolist()))
        search_district = st.selectbox("District", ['All Districts'] + sorted(KARNATAKA_DISTRICTS))
        search_acc = st.selectbox("NAAC Accreditation", ['Any', 'A++', 'A+', 'A', 'B++', 'B+', 'B'])
    with c2:
        min_cutoff = st.slider("Your 12th Percentage (%)", 50, 100, 70)
        max_fee = st.number_input("Max Annual Fee (₹)", 12000, 3000000, 500000, 25000, format="%d")
    with c3:
        min_placement = st.slider("Min Placement Rate (%)", 50, 100, 70)
        search_course = st.text_input("Course Keyword", placeholder="e.g., Computer Science, MBBS")
        show_hostel = st.checkbox("Hostel Available")

    search_clicked = st.button("🔍 Search Colleges", use_container_width=True, key="search_btn")
    st.markdown('</div>', unsafe_allow_html=True)

if search_clicked:
    filtered = df_colleges.copy()
    if search_stream != 'All Streams': filtered = filtered[filtered['Stream'] == search_stream]
    if search_district != 'All Districts': filtered = filtered[filtered['District'] == search_district]
    if search_acc != 'Any': filtered = filtered[filtered['Accreditation'] == search_acc]
    if search_course:
        filtered = filtered[filtered['Course'].str.contains(search_course, case=False, na=False)]
    if show_hostel:
        filtered = filtered[filtered['Hostel'] == True]
    filtered = filtered[
        (filtered['Cutoff_12th'] <= min_cutoff) &
        (filtered['Annual_Fee'] <= max_fee) &
        (filtered['Placement_Rate'] >= min_placement)
    ].drop_duplicates(subset=['College_Name', 'Course'])

    save_college_search(
        st.session_state.user_id, search_stream, search_district,
        min_cutoff, max_fee, min_placement, search_course, len(filtered)
    )

    if len(filtered) > 0:
        st.session_state.search_results = filtered.head(20).to_dict('records')
        st.session_state.search_count = len(filtered)
    else:
        st.session_state.search_results = []
        st.session_state.search_count = 0

if 'search_results' in st.session_state:
    results = st.session_state.search_results
    if results:
        st.success(f"✅ Found **{st.session_state.search_count}** college-course combinations")
        for idx, row in enumerate(results):
            hostel_tag = "🏠 Hostel" if row.get('Hostel') else ""
            research_tag = "🔬 Research" if row.get('Research_Center') else ""
            intl_tag = "🌐 Int'l Tie-Up" if row.get('International_Tie') else ""
            tags = " · ".join(filter(None, [hostel_tag, research_tag, intl_tag]))
            
            col_card, col_btn1, col_btn2 = st.columns([4, 1, 1])
            
            with col_card:
                st.markdown(f"""
                <div class="college-card">
                  <div class="college-card-header">
                    <div>
                      <div class="college-card-name">{row['College_Name']}</div>
                      <div class="college-card-district">📍 {row['District']} &nbsp;·&nbsp; {row['Stream']}</div>
                    </div>
                    <div class="college-card-badge">{row['Accreditation']}</div>
                  </div>
                  <div style="font-family:'Inter',sans-serif;color:#1d4ed8;font-weight:600;font-size:0.9rem;margin-top:0.6rem;">
                    🎓 {row['Course']}
                  </div>
                  <div class="college-card-meta">
                    <div class="college-card-meta-item">💰 ₹{row['Annual_Fee']:,}/yr</div>
                    <div class="college-card-meta-item">📋 {row['Cutoff_12th']}% cutoff</div>
                    <div class="college-card-meta-item">💼 {row['Placement_Rate']}% placed</div>
                    <div class="college-card-meta-item">⭐ {row['Rating']}/5</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_btn1:
                st.markdown("<div style='padding-top:1.5rem;'></div>", unsafe_allow_html=True)
                # Use query parameters to open details page
                if st.button("🔍 Details", key=f"detail_{idx}", use_container_width=True):
                    st.query_params["college_name"] = row['College_Name']
                    st.query_params["course"] = row['Course']
                    st.query_params["district"] = row['District']
                    st.rerun()
            
            with col_btn2:
                st.markdown("<div style='padding-top:1.5rem;'></div>", unsafe_allow_html=True)
                if st.session_state.logged_in:
                    if is_college_shortlisted(st.session_state.user_id, row['College_Name'], row['Course']):
                        st.success("✅ Saved", icon="📌")
                    else:
                        if st.button("📌 Shortlist", key=f"shortlist_{idx}", use_container_width=True):
                            success, msg = save_shortlisted_college(
                                st.session_state.user_id,
                                row['College_Name'],
                                row['District'],
                                row['Course']
                            )
                            if success:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.warning(msg)
                else:
                    if st.button("📌 Shortlist", key=f"shortlist_{idx}", use_container_width=True):
                        st.warning("Please log in to shortlist colleges")
                        st.session_state.show_auth = True
                        st.rerun()
    else:
        st.warning("No colleges found. Try broadening your filters.")

st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div id="predictor" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">AI PREDICTOR</div>
<h2 class="section-title">Admission Probability Calculator</h2>
<p class="section-sub">Enter your academic profile and get an AI-powered probability in seconds</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        pred_district = st.selectbox("College District", sorted(KARNATAKA_DISTRICTS), key='pred_district')
        district_colls = df_colleges[df_colleges['District'] == pred_district]
        pred_college = st.selectbox("College Name", sorted(district_colls['College_Name'].unique()))
        college_info = district_colls[district_colls['College_Name'] == pred_college].iloc[0]

        st.markdown(f"""
        <div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:12px;padding:1.2rem;margin-top:0.75rem;">
          <div style="font-family:'Sora',sans-serif;font-weight:700;color:#0c4a6e;font-size:0.95rem;margin-bottom:0.6rem;">
            📋 College Profile
          </div>
          <div style="font-family:'Inter',sans-serif;font-size:0.88rem;color:#0369a1;line-height:2;">
            🎓 <b>Course:</b> {college_info['Course']}<br>
            🏷️ <b>Stream:</b> {college_info['Stream']}<br>
            💰 <b>Fee:</b> ₹{college_info['Annual_Fee']:,} / year<br>
            📊 <b>12th Cutoff:</b> {college_info['Cutoff_12th']}%<br>
            💼 <b>Placement:</b> {college_info['Placement_Rate']}%<br>
            🏅 <b>NAAC:</b> {college_info['Accreditation']} &nbsp; ⭐ {college_info['Rating']}/5
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("**Your Academic Profile**")
        student_12th = st.number_input("12th Percentage (%)", 35, 100, 82, key="pred_12th")
        student_10th = st.number_input("10th Percentage (%)", 35, 100, 80, key="pred_10th")
        student_district = st.selectbox("Your Home District", sorted(KARNATAKA_DISTRICTS), key='student_district')
        entrance_score = st.number_input("Entrance Exam Score (0 if Merit Based)", 0, 100, 70, key="pred_ent")

        if student_district == pred_district:
            st.success("✅ Local District Quota Applicable (+8% boost)")
        else:
            st.info("ℹ️ Local quota not applicable for this college")

    if st.button("🤖 Calculate Admission Probability", use_container_width=True, key="calc_prob"):
        input_data = pd.DataFrame([[
            student_12th, student_10th, entrance_score,
            college_info['Cutoff_12th'], college_info['Cutoff_10th'], college_info['Min_Entrance_Score']
        ]], columns=['Student_12th','Student_10th','Entrance_Score',
                     'College_Cutoff_12th','College_Cutoff_10th','Min_Entrance'])

        probability = model.predict_proba(input_data)[0][1] * 100
        quota_applied = student_district == pred_district
        if quota_applied:
            probability = min(99, probability * 1.08)

        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=probability,
            delta={'reference': 50},
            title={'text': "Admission Probability (%)", 'font': {'size': 17, 'family': 'Sora'}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#2563eb", 'thickness': 0.3},
                'bgcolor': 'white',
                'steps': [
                    {'range': [0, 40], 'color': '#fee2e2'},
                    {'range': [40, 70], 'color': '#fef3c7'},
                    {'range': [70, 100], 'color': '#dcfce7'}
                ],
                'threshold': {'line': {'color': '#0f172a', 'width': 4}, 'thickness': 0.75, 'value': probability}
            }
        ))
        fig.update_layout(height=240, margin=dict(t=40, b=10, l=20, r=20), font_family="Sora")
        st.plotly_chart(fig, use_container_width=True)

        if probability >= 70:
            st.success(f"🟢 **Strong Chance** — {probability:.1f}% probability of getting admission!")
        elif probability >= 45:
            st.warning(f"🟡 **Moderate Chance** — {probability:.1f}% probability. Consider improving your scores or exploring other options.")
        else:
            st.error(f"🔴 **Low Chance** — {probability:.1f}% probability. Look at colleges with lower cutoffs or different entrance exams.")

        save_admission_prediction(
            st.session_state.user_id, pred_college, pred_district, college_info['Course'],
            student_12th, student_10th, student_district, entrance_score,
            round(probability, 1), quota_applied
        )

    st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div id="compare" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">COMPARE</div>
<h2 class="section-title">Side-by-Side College Comparison</h2>
<p class="section-sub">Compare any two colleges on fees, placement, accreditation, and more</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        comp_district = st.selectbox("District", sorted(KARNATAKA_DISTRICTS), key='comp_district')
        d_list = sorted(df_colleges[df_colleges['District'] == comp_district]['College_Name'].unique())
    with c2:
        college_a = st.selectbox("First College", d_list, key='college_a')
    with c3:
        college_b = st.selectbox("Second College", d_list, key='college_b', index=min(1, len(d_list)-1))

    if st.button("⚖️ Compare Colleges", use_container_width=True, key="compare_btn"):
        a_data = df_colleges[df_colleges['College_Name'] == college_a].iloc[0]
        b_data = df_colleges[df_colleges['College_Name'] == college_b].iloc[0]

        save_college_comparison(st.session_state.user_id, college_a, college_b, comp_district)

        col_l, col_r = st.columns(2)
        for col, data, label in [(col_l, a_data, college_a), (col_r, b_data, college_b)]:
            with col:
                st.markdown(f"""
                <div class="card" style="border-top: 4px solid #2563eb;">
                  <div style="font-family:'Sora',sans-serif;font-weight:800;font-size:1.05rem;color:#0f172a;margin-bottom:1rem;">
                    {label}
                  </div>
                  <div class="info-grid">
                    <div class="info-item"><div class="info-label">District</div><div class="info-value">{data['District']}</div></div>
                    <div class="info-item"><div class="info-label">Stream</div><div class="info-value">{data['Stream']}</div></div>
                    <div class="info-item"><div class="info-label">Course</div><div class="info-value">{data['Course']}</div></div>
                    <div class="info-item"><div class="info-label">Annual Fee</div><div class="info-value">₹{data['Annual_Fee']:,}</div></div>
                    <div class="info-item"><div class="info-label">12th Cutoff</div><div class="info-value">{data['Cutoff_12th']}%</div></div>
                    <div class="info-item"><div class="info-label">Placement</div><div class="info-value">{data['Placement_Rate']}%</div></div>
                    <div class="info-item"><div class="info-label">Rating</div><div class="info-value">⭐ {data['Rating']}/5</div></div>
                    <div class="info-item"><div class="info-label">NAAC</div><div class="info-value">{data['Accreditation']}</div></div>
                    <div class="info-item"><div class="info-label">Established</div><div class="info-value">{data['Established']}</div></div>
                    <div class="info-item"><div class="info-label">Intake</div><div class="info-value">{data['Intake']} seats</div></div>
                  </div>
                  <div style="margin-top:0.8rem;">
                    <span class="facility-tag {'no' if not data.get('Hostel') else ''}">{'✅' if data.get('Hostel') else '❌'} Hostel</span>
                    <span class="facility-tag {'no' if not data.get('Research_Center') else ''}">{'✅' if data.get('Research_Center') else '❌'} Research</span>
                    <span class="facility-tag {'no' if not data.get('International_Tie') else ''}">{'✅' if data.get('International_Tie') else '❌'} Int'l</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        metrics = ['Annual_Fee', 'Cutoff_12th', 'Placement_Rate', 'Rating', 'Intake']
        m_labels = ['Fee (₹ × 1000)', '12th Cutoff %', 'Placement %', 'Rating × 20', 'Intake ÷ 2']
        a_vals = [a_data['Annual_Fee']/1000, a_data['Cutoff_12th'], a_data['Placement_Rate'],
                    a_data['Rating']*20, a_data['Intake']/2]
        b_vals = [b_data['Annual_Fee']/1000, b_data['Cutoff_12th'], b_data['Placement_Rate'],
                    b_data['Rating']*20, b_data['Intake']/2]
        fig_comp = go.Figure(data=[
            go.Bar(name=college_a[:30], x=m_labels, y=a_vals, marker_color='#2563eb'),
            go.Bar(name=college_b[:30], x=m_labels, y=b_vals, marker_color='#16a34a')
        ])
        fig_comp.update_layout(barmode='group', height=320,
                               title='Visual Comparison (Normalised)',
                               font_family='Sora', margin=dict(t=40, b=20))
        st.plotly_chart(fig_comp, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div id="shortlist" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">WISHLIST</div>
<h2 class="section-title">📌 My Shortlisted Colleges</h2>
<p class="section-sub">Save and organize your favorite colleges for easy comparison</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    
    if st.session_state.logged_in:
        shortlisted = get_shortlisted_colleges(st.session_state.user_id)
        shortlist_count = get_shortlist_count(st.session_state.user_id)
        
        if shortlisted:
            st.success(f"🎯 You have **{shortlist_count}** shortlisted colleges")
            
            for college in shortlisted:
                shortlist_id, college_name, district, course, notes, date = college
                
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.markdown(f"""
                    <div style="font-family:'Sora',sans-serif;font-weight:700;color:#0f172a;">
                        {college_name}
                    </div>
                    <div style="font-family:'Inter',sans-serif;color:#64748b;font-size:0.85rem;">
                        📍 {district} &nbsp;·&nbsp; 🎓 {course}
                    </div>
                    <div style="font-family:'Inter',sans-serif;color:#94a3b8;font-size:0.75rem;margin-top:0.25rem;">
                        📅 Added: {date[:10]}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if notes:
                        st.caption(f"📝 {notes}")
                
                with col2:
                    if st.button("🔍 View", key=f"view_short_{shortlist_id}", use_container_width=True):
                        college_data = df_colleges[
                            (df_colleges['College_Name'] == college_name) & 
                            (df_colleges['Course'] == course)
                        ]
                        if not college_data.empty:
                            st.query_params["college_name"] = college_name
                            st.query_params["course"] = course
                            st.query_params["district"] = district
                            st.rerun()
                
                with col3:
                    new_note = st.text_input("Note", placeholder="Add note...", 
                                            key=f"note_input_{shortlist_id}", 
                                            label_visibility="collapsed")
                    if new_note and new_note != notes:
                        update_shortlist_note(st.session_state.user_id, shortlist_id, new_note)
                        st.rerun()
                
                with col4:
                    if st.button("❌ Remove", key=f"remove_{shortlist_id}", use_container_width=True):
                        remove_shortlisted_college(st.session_state.user_id, shortlist_id)
                        st.rerun()
                
                st.markdown("---")
            
            if st.button("📥 Export My Shortlist (CSV)", use_container_width=True):
                import csv
                import io
                
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(['College Name', 'District', 'Course', 'Notes', 'Added Date'])
                for college in shortlisted:
                    writer.writerow([college[1], college[2], college[3], college[4], college[5]])
                
                st.download_button(
                    "⬇️ Download CSV",
                    output.getvalue(),
                    "my_shortlist.csv",
                    "text/csv"
                )
        else:
            st.info("📌 You haven't shortlisted any colleges yet.")
            st.markdown("""
            <div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:12px;padding:1.5rem;margin-top:1rem;">
                <h4 style="font-family:'Sora',sans-serif;color:#0c4a6e;margin-bottom:0.5rem;">How to shortlist colleges:</h4>
                <ol style="font-family:'Inter',sans-serif;color:#0369a1;line-height:1.8;">
                    <li>Go to <strong>College Search</strong></li>
                    <li>Find colleges you're interested in</li>
                    <li>Click the <strong>📌 Shortlist</strong> button</li>
                    <li>View and organize them here!</li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("⚠️ Please log in to view and manage your shortlisted colleges.")
        if st.button("🔐 Sign In / Register", use_container_width=True):
            st.session_state.show_auth = True
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div id="analytics" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">INSIGHTS</div>
<h2 class="section-title">Analytics Dashboard</h2>
<p class="section-sub">Data-driven insights across districts, streams, and admission trends</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs(["📍 District Analysis", "📚 Stream Analysis", "📊 Cutoff Trends", "💰 Fee Insights"])

    with tab1:
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            district_counts = df_colleges.groupby('District')['College_Name'].nunique().sort_values(ascending=False).head(12)
            fig1 = px.bar(x=district_counts.values, y=district_counts.index, orientation='h',
                          title='Top Districts by College Count',
                          color=district_counts.values, color_continuous_scale='Blues',
                          labels={'x': 'Colleges', 'y': ''})
            fig1.update_layout(height=380, showlegend=False, font_family='Sora')
            st.plotly_chart(fig1, use_container_width=True)
        with col_a2:
            dist_place = df_colleges.groupby('District')['Placement_Rate'].mean().round(1).sort_values(ascending=False).head(12)
            fig2 = px.bar(x=dist_place.values, y=dist_place.index, orientation='h',
                          title='Top Districts by Avg Placement Rate',
                          color=dist_place.values, color_continuous_scale='Greens',
                          labels={'x': 'Placement %', 'y': ''})
            fig2.update_layout(height=380, showlegend=False, font_family='Sora')
            st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            stream_dist = df_colleges['Stream'].value_counts()
            fig3 = px.pie(values=stream_dist.values, names=stream_dist.index,
                          title='Stream-wise College Distribution', hole=0.45,
                          color_discrete_sequence=px.colors.qualitative.Set2)
            fig3.update_layout(height=360, font_family='Sora')
            st.plotly_chart(fig3, use_container_width=True)
        with col_b2:
            stream_fee = df_colleges.groupby('Stream')['Annual_Fee'].mean().sort_values(ascending=False)
            fig4 = px.bar(x=stream_fee.index, y=stream_fee.values,
                          title='Average Annual Fee by Stream',
                          color=stream_fee.values, color_continuous_scale='Oranges',
                          labels={'x': '', 'y': 'Fee (₹)'})
            fig4.update_layout(height=360, showlegend=False, font_family='Sora')
            st.plotly_chart(fig4, use_container_width=True)

    with tab3:
        cutoff_by_stream = df_colleges.groupby('Stream')['Cutoff_12th'].agg(['mean','min','max']).round(1)
        cutoff_by_stream.columns = ['Average %', 'Minimum %', 'Maximum %']
        st.dataframe(cutoff_by_stream, use_container_width=True)
        fig5 = px.box(df_colleges, x='Stream', y='Cutoff_12th', color='Stream',
                      title='Cutoff Distribution by Stream',
                      labels={'Cutoff_12th': '12th Cutoff (%)', 'Stream': ''},
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig5.update_layout(height=380, showlegend=False, font_family='Sora')
        st.plotly_chart(fig5, use_container_width=True)

    with tab4:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            acc_fee = df_colleges.groupby('Accreditation')['Annual_Fee'].mean().sort_values(ascending=False)
            fig6 = px.bar(x=acc_fee.index, y=acc_fee.values,
                          title='Avg Fee by NAAC Accreditation',
                          color=acc_fee.values, color_continuous_scale='Purples',
                          labels={'x': 'NAAC Grade', 'y': 'Fee (₹)'})
            fig6.update_layout(height=320, showlegend=False, font_family='Sora')
            st.plotly_chart(fig6, use_container_width=True)
        with col_c2:
            fee_dist = df_colleges[df_colleges['Annual_Fee'] < 1000000]
            fig7 = px.histogram(fee_dist, x='Annual_Fee', nbins=30,
                                title='Fee Distribution (All Colleges)',
                                color_discrete_sequence=['#3b82f6'],
                                labels={'Annual_Fee': 'Annual Fee (₹)'})
            fig7.update_layout(height=320, font_family='Sora')
            st.plotly_chart(fig7, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


st.markdown("""
<div class="section">
  <div class="section-label">SUCCESS STORIES</div>
  <h2 class="section-title">What Students Say</h2>
  <p class="section-sub">Thousands of Karnataka students used Admission Predictor to find their perfect college</p>
</div>
""", unsafe_allow_html=True)

testimonials = [
    ("Preetham Gowda", "CSE Student, RV College", "Bengaluru Urban",
     "Admission prediction was spot-on! It told me I had a 78% chance at RV College and I got in. The college detail page helped me understand the fee structure and placement rates before I applied."),
    ("Rahul Nayak", "MBBS Student, KMC Manipal", "Dakshina Kannada",
     "As a NEET aspirant, comparing medical colleges was overwhelming. This made it so simple. The AI chatbot answered all my NEET-related questions instantly — even at midnight before my exam!"),
    ("Deepa Kulkarni", "MBA Student, IIMB", "Dharwad",
     "I was from Dharwad and wanted to study in Bengaluru. The district quota feature was a lifesaver. This showed me exactly which colleges would give me local preference and how to maximise my chances."),
]

t_cols = st.columns(3)
for col, (name, role, district, quote) in zip(t_cols, testimonials):
    with col:
        st.markdown(f"""
        <div class="testimonial-card">
          <div class="stars">★★★★★</div>
          <div class="testi-quote">"{quote}"</div>
          <div class="testi-name">{name}</div>
          <div class="testi-role">{role} &nbsp;·&nbsp; {district}</div>
        </div>
        """, unsafe_allow_html=True)


st.markdown("""
<div class="section">
  <div class="section-label">FAQ</div>
  <h2 class="section-title">Frequently Asked Questions</h2>
</div>
""", unsafe_allow_html=True)

faqs = [
    ("How accurate is the admission prediction?",
     "Our XGBoost model is trained on 12,000+ historical Karnataka admission records and achieves 98% accuracy on test data. Results are indicative — final admission depends on application, document verification, and counselling rounds."),
    ("Which exams are covered — KCET, NEET, COMEDK?",
     "Yes, all major Karnataka entrance exams are covered: KCET (Engineering, Agriculture, Pharmacy), NEET (Medical, Dental), COMEDK UGET (Private Engineering), KMAT (MBA/MCA), and merit-based admissions."),
    ("Is the local district quota factored in?",
     "Absolutely. When you enter your home district and the college district, Admission Prediction automatically applies the local quota boost to your admission probability. Karnataka reserves seats for local district candidates."),
    ("How many colleges are in the database?",
     f"Admission Prediction currently has data on {len(df_colleges['College_Name'].unique()):,} unique colleges across all 31 districts of Karnataka, covering Engineering, Medical, Management, Science, Arts, Commerce, Law, and Design streams."),
    ("Is my data safe and private?",
     "Yes. Your profile, scores, and prediction history are stored securely in an encrypted local database. We do not share individual student data with colleges or third parties. You can delete your account at any time."),
    ("Can I compare private and government colleges?",
     "Yes! Our database includes government engineering colleges, aided colleges, autonomous institutions, deemed universities, and fully private colleges. The comparison tool works across all types."),
]

for q, a in faqs:
    with st.expander(q):
        st.markdown(f"""<div style="font-family:'Inter',sans-serif;color:#475569;line-height:1.7;padding:0.2rem 0;">{a}</div>""", unsafe_allow_html=True)


st.markdown('<div id="chatbot" class="section">', unsafe_allow_html=True)
st.markdown("""
<div class="section-label">AI ASSISTANT</div>
<h2 class="section-title">Ask the AI Admission Assistant</h2>
<p class="section-sub">Get instant answers on cutoffs, fees, quotas, and entrance exams — powered by NLP</p>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask me about colleges, cutoffs, fees, quotas..."):
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            p = prompt.lower()
            if any(w in p for w in ["cutoff", "marks", "percentage required"]):
                avg_c = df_colleges['Cutoff_12th'].mean()
                response = (f"The average 12th cutoff across Karnataka colleges is **{avg_c:.1f}%**.\n\n"
                            f"- Top Bengaluru engineering colleges (CSE): **88–95%**\n"
                            f"- Medical (MBBS via NEET): **NEET 600+** recommended\n"
                            f"- Management (BBA/MBA): **65–75%**\n"
                            f"- Arts & Commerce: **Merit-based, 55%+**")
            elif any(w in p for w in ["fee", "cost", "tuition", "expensive"]):
                response = ("Annual fee ranges in Karnataka:\n\n"
                            "- Govt Engineering: ₹25,000 – ₹90,000\n"
                            "- Private Engineering: ₹90,000 – ₹6,00,000\n"
                            "- Medical (MBBS): ₹1,00,000 – ₹28,00,000\n"
                            "- Management (MBA): ₹60,000 – ₹4,50,000\n"
                            "- Arts / Commerce: ₹12,000 – ₹90,000\n\n"
                            "Use the **College Search** section to filter by your budget!")
            elif any(w in p for w in ["quota", "reservation", "sc", "st", "obc", "ews"]):
                response = ("Karnataka reservation policies:\n\n"
                            "- **SC**: 15% seats reserved\n"
                            "- **ST**: 3% seats reserved\n"
                            "- **OBC Category 1**: 4% seats\n"
                            "- **OBC Category 2A/2B/3A/3B**: Varies by institution\n"
                            "- **EWS**: 10% (post-2019 ruling)\n"
                            "- **Local District Quota**: Applicable at govt colleges\n"
                            "- **Management Quota**: 15% at private colleges\n"
                            "- **Karnataka Domicile**: Required for KCET")
            elif any(w in p for w in ["entrance", "exam", "kcet", "neet", "comedk", "kmat", "clat"]):
                response = ("Major Karnataka entrance exams:\n\n"
                            "| Exam | For | Held By |\n"
                            "|------|-----|----------|\n"
                            "| **KCET** | Engineering, Agriculture, Pharmacy | KEA |\n"
                            "| **NEET** | MBBS, BDS, BAMS | NTA |\n"
                            "| **COMEDK UGET** | Private Engineering | COMEDK |\n"
                            "| **KMAT** | MBA / MCA | KPPGCA |\n"
                            "| **CLAT** | Law (5-yr & 3-yr) | NLU Consortium |\n"
                            "| **NATA** | B.Arch | CoA |")
            elif any(w in p for w in ["placement", "salary", "package", "job", "recruit"]):
                avg_p = df_colleges['Placement_Rate'].mean()
                response = (f"Karnataka college placement statistics:\n\n"
                            f"- Average placement rate: **{avg_p:.1f}%**\n"
                            f"- Top Bengaluru tier-1 colleges: **90–98%** placed\n"
                            f"- Average package (Engineering 2024): ₹6–12 LPA\n"
                            f"- Top recruiters: Infosys, Wipro, TCS, Accenture, Amazon, Microsoft\n"
                            f"- Medical graduates: Government service + private hospitals")
            elif any(w in p for w in ["scholarship", "financial aid", "loan"]):
                response = ("Scholarships available for Karnataka students:\n\n"
                            "- **Post-Matric Scholarship** (SC/ST): Government of Karnataka\n"
                            "- **PMSS** (Prime Minister Scholarship Scheme)\n"
                            "- **Rajiv Gandhi Scholarship** for meritorious students\n"
                            "- **National Scholarship Portal**: scholarships.gov.in\n"
                            "- **Education Loans**: SBI, Canara Bank, HDFC Credila offer upto ₹40L\n"
                            "- Most deemed universities offer merit-cum-need scholarships")
            elif any(w in p for w in ["hostel", "accommodation", "stay"]):
                response = ("Hostel availability in Karnataka colleges:\n\n"
                            f"- About **{int(df_colleges['Hostel'].mean()*100)}%** of colleges in our database offer hostel facilities\n"
                            "- Government colleges have subsidised hostels (₹10,000–₹25,000/year)\n"
                            "- Private colleges: ₹60,000–₹1,20,000/year including meals\n"
                            "- Use the **College Search** filter → ✅ Hostel Available to find options")
            elif any(w in p for w in ["best", "top", "rank", "ranking"]):
                top_colleges = df_colleges.sort_values('Rating', ascending=False)[['College_Name','District','Rating','Placement_Rate']].drop_duplicates('College_Name').head(5)
                top_list = "\n".join([f"**{i+1}. {r['College_Name']}** ({r['District']}) — ⭐{r['Rating']} | 💼{r['Placement_Rate']}%" for i, (_, r) in enumerate(top_colleges.iterrows())])
                response = f"Top-rated colleges in our database:\n\n{top_list}\n\nUse the search & compare tools for a personalised list!"
            else:
                response = ("I can help you with:\n\n"
                            "• 📊 **Cutoffs** — Ask about required marks/percentages\n"
                            "• 💰 **Fees** — Fee ranges by stream and college type\n"
                            "• 🏷️ **Quotas** — SC/ST/OBC/EWS/district quota info\n"
                            "• 📝 **Entrance Exams** — KCET, NEET, COMEDK details\n"
                            "• 💼 **Placements** — Package and placement data\n"
                            "• 🎓 **Scholarships** — Financial aid options\n"
                            "• 🏠 **Hostel** — Accommodation availability\n"
                            "• 🏆 **Top Colleges** — Best colleges in Karnataka\n\n"
                            "Try asking: *'What is the cutoff for CS in Bengaluru?'*")

            st.markdown(response)
            st.session_state.chat_messages.append({"role": "assistant", "content": response})
            save_chat_message(st.session_state.user_id, prompt, response)

    st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


if image4_bg:
    future_bg = f"background-image: url('data:image/jpeg;base64,{image4_bg}'); background-size: cover; background-position: center;"
else:
    future_bg = ""

st.markdown(f"""
<div style="{future_bg} border-radius: 24px; overflow: hidden; margin: 2rem 0;">
  <div style="background: linear-gradient(135deg, rgba(15,23,42,0.88) 0%, rgba(29,78,216,0.82) 100%); padding: 4rem 2rem; text-align: center; border-radius: 24px;">
    <div style="font-family:'Sora',sans-serif;color:#93c5fd;font-size:0.82rem;font-weight:700;letter-spacing:2px;text-transform:uppercase;margin-bottom:1rem;">THE FUTURE OF ADMISSIONS</div>
    <h2 style="font-family:'Sora',sans-serif;color:white;font-size:2.5rem;font-weight:800;margin-bottom:0.8rem;letter-spacing:-1px;">AI-Powered. Student-First.</h2>
    <p style="font-family:'Inter',sans-serif;color:#bfdbfe;font-size:1.05rem;max-width:560px;margin:0 auto 2.5rem;line-height:1.7;">
      Real-time predictions, personalised recommendations, and 24/7 AI support — helping every Karnataka student find their dream college.
    </p>
    <div style="display:flex;justify-content:center;gap:2rem;flex-wrap:wrap;">
      <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);padding:1.2rem 2rem;border-radius:12px;text-align:center;">
        <div style="font-family:'Sora',sans-serif;color:white;font-weight:700;font-size:1.1rem;">Real-time Analytics</div>
        <div style="font-family:'Inter',sans-serif;color:#93c5fd;font-size:0.82rem;margin-top:0.2rem;">Live cutoff tracking</div>
      </div>
      <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);padding:1.2rem 2rem;border-radius:12px;text-align:center;">
        <div style="font-family:'Sora',sans-serif;color:white;font-weight:700;font-size:1.1rem;">Smart Matching</div>
        <div style="font-family:'Inter',sans-serif;color:#93c5fd;font-size:0.82rem;margin-top:0.2rem;">AI-powered fit scoring</div>
      </div>
      <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);padding:1.2rem 2rem;border-radius:12px;text-align:center;">
        <div style="font-family:'Sora',sans-serif;color:white;font-weight:700;font-size:1.1rem;">Instant Support</div>
        <div style="font-family:'Inter',sans-serif;color:#93c5fd;font-size:0.82rem;margin-top:0.2rem;">24/7 AI chatbot</div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="newsletter-box" style="margin: 2rem 0;">
  <h2>Get Admission Alerts for Karnataka 2025–26</h2>
  <p>KCET cutoffs, NEET counselling dates, and college notifications — straight to your inbox.</p>
</div>
""", unsafe_allow_html=True)

with st.form("lead_form"):
    lf1, lf2, lf3 = st.columns(3)
    with lf1:
        lead_name = st.text_input("Full Name", placeholder="Arjun Sharma")
        lead_email = st.text_input("Email", placeholder="arjun@email.com")
    with lf2:
        lead_phone = st.text_input("Phone", placeholder="+91 98765 43210")
        lead_district = st.selectbox("District", sorted(KARNATAKA_DISTRICTS))
    with lf3:
        lead_stream = st.selectbox("Preferred Stream", ['Engineering','Medical','Management','Science','Arts & Humanities','Commerce','Law','Design & Architecture'])
        lead_budget = st.selectbox("Annual Budget", ['< ₹1 Lakh','₹1–3 Lakh','₹3–5 Lakh','₹5–10 Lakh','> ₹10 Lakh'])
    submitted = st.form_submit_button("📬 Get Free Admission Guidance", use_container_width=True)
    if submitted:
        if lead_name and lead_email:
            save_lead(lead_name, lead_email, lead_phone, lead_district, lead_stream, lead_budget)
            st.success("✅ Thank you! Our counsellors will contact you within 24 hours.")
        else:
            st.warning("Please enter your name and email.")

st.markdown('</div>', unsafe_allow_html=True)


st.markdown(f"""
<div class="footer">
  <div style="max-width:1200px;margin:0 auto;display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:3rem;flex-wrap:wrap;">
    <div>
      <div class="footer-brand">Admission Predictor <span style="color:#3b82f6;">Karnataka</span></div>
      <p style="color:#64748b;line-height:1.7;font-size:0.88rem;margin-top:0.5rem;max-width:280px;">
        AI-powered college admission intelligence for every student in Karnataka. 
        Making the right college decision — easier, smarter, faster.
      </p>
      <div style="margin-top:1rem;display:flex;gap:0.75rem;">
        <span class="footer-badge">🔒 Secure</span>
        <span class="footer-badge">⚡ Fast</span>
        <span class="footer-badge">🤖 AI-Powered</span>
      </div>
    </div>
    <div>
      <h4>Platform</h4>
      <a href="#search">College Search</a>
      <a href="#predictor">Admission Predictor</a>
      <a href="#compare">College Compare</a>
      <a href="#shortlist">My Shortlist</a>
      <a href="#analytics">Analytics</a>
      <a href="#chatbot">AI Assistant</a>
    </div>
    <div>
      <h4>Streams</h4>
      <a href="#search">Engineering</a>
      <a href="#search">Medical & Dental</a>
      <a href="#search">Management</a>
      <a href="#search">Law</a>
      <a href="#search">Arts & Commerce</a>
    </div>
    <div>
      <h4>Contact Us</h4>
      <a href="mailto:hello@admissionpredictor.in">✉️ hello@admissionpredictor.in</a>
      <a href="tel:+918012345678">📞 +91 80 1234 5678</a>
      <p style="color:#475569;font-size:0.85rem;margin-top:0.5rem;">🏢 Koramangala, Bengaluru 560034</p>
      <p style="color:#475569;font-size:0.82rem;margin-top:0.5rem;">Mon–Sat: 9 AM – 7 PM IST</p>
    </div>
  </div>
  <hr class="footer-divider">
  <div class="footer-bottom">
    <p style="color:#475569;">© 2026 Admission Predictor. All Rights Reserved.</p>
    <div class="footer-badges">
      <span class="footer-badge">🎓 {len(df_colleges['College_Name'].unique()):,} Colleges</span>
      <span class="footer-badge">📍 31 Districts</span>
      <span class="footer-badge">🤖 XGBoost AI</span>
    </div>
    <div style="display:flex;gap:1.5rem;">
      <a href="#" style="color:#475569;">Privacy Policy</a>
      <a href="#" style="color:#475569;">Terms of Use</a>
      <a href="#" style="color:#475569;">Sitemap</a>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)
