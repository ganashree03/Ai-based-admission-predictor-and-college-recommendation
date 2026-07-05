import sqlite3
import re

# The exact list from your app.py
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

def generate_image_path(college_name):
    # Remove suffix like " – Bagalkote" if present
    clean = college_name.split('–')[0].strip()
    # Replace spaces with underscores, remove special chars
    clean = re.sub(r'[^\w\s]', '', clean)
    clean = clean.replace(' ', '_')
    return f"{clean}.jpg"

def insert_college_details():
    conn = sqlite3.connect('admission_predictor.db')
    c = conn.cursor()
    
    for name in REAL_COLLEGE_NAMES:
        # Check if already exists
        c.execute('SELECT detail_id FROM college_details WHERE college_name = ?', (name,))
        if c.fetchone():
            print(f"Skipping {name} (already exists)")
            continue
        
        # Generate realistic data
        # Description template
        if "Engineering" in name or "Institute of Technology" in name or "VTU" in name:
            stream_desc = "engineering and technology"
            achievements_default = "NAAC A+ Grade, NBA Accredited, Excellent Placements"
            facilities = "Library, Hostel, Sports Complex, Labs, WiFi, Cafeteria"
        elif "Medical" in name or "College of Medical" in name or "MBBS" in name:
            stream_desc = "medical and health sciences"
            achievements_default = "NMC Approved, Top Medical College in Karnataka"
            facilities = "Hospital, Library, Hostel, Labs, Sports Facilities"
        elif "University" in name:
            stream_desc = "multidisciplinary higher education"
            achievements_default = "UGC Recognized, NAAC A+ Grade, Research Excellence"
            facilities = "Library, Hostel, Sports Complex, WiFi, Auditorium, Cafeteria"
        elif "Law" in name:
            stream_desc = "legal education"
            achievements_default = "BCI Approved, Top Law School in Bengaluru"
            facilities = "Moot Court Hall, Library, Hostel, Sports"
        elif "Commerce" in name or "Business" in name:
            stream_desc = "commerce and business management"
            achievements_default = "AICTE Approved, High Placements"
            facilities = "Library, Computer Labs, Hostel, Cafeteria"
        else:
            stream_desc = "arts, science, and commerce"
            achievements_default = "NAAC Accredited, Recognized by UGC"
            facilities = "Library, Sports Facilities, Computer Labs, Hostel"
        
        description = f"{name} is a premier institution in Karnataka offering high-quality education in {stream_desc}. The college is known for its experienced faculty, modern infrastructure, and strong industry connections. Students benefit from a vibrant campus life and excellent placement opportunities."
        
        # Website: convert name to lowercase, remove spaces, add .edu or .ac.in
        web_name = name.lower().replace(' ', '').replace('&', 'and')
        if "university" in web_name:
            website = f"https://www.{web_name}.edu"
        else:
            website = f"https://www.{web_name}.edu.in"
        
        email = f"admissions@{web_name}.edu.in"
        phone = "+91-80-XXXXXXX"  # placeholder
        address = f"{name.split()[-2] if len(name.split())>1 else 'Bengaluru'}, Karnataka, India"
        
        achievements = achievements_default
        image_path = generate_image_path(name)
        
        c.execute('''
            INSERT INTO college_details 
            (college_name, description, website, email, phone, address, facilities, achievements, image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, description, website, email, phone, address, facilities, achievements, image_path))
        print(f"Inserted {name} with image path {image_path}")
    
    conn.commit()
    conn.close()
    print("Done! All colleges have been inserted into college_details.")

if __name__ == "__main__":
    insert_college_details()