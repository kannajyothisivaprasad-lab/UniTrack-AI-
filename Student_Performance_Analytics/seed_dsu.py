"""
UniTrack AI - Dhanalakshmi Srinivasan University (DSU) Data & Biometrics Seeder
Populates authentic Tamil Nadu Indian student records, realistic facial biometric portraits,
academic data, marks, and fees in INR for Dhanalakshmi Srinivasan University, Tiruchirappalli, Tamil Nadu.
"""

import os
import sys
import json
import random
import datetime
import sqlite3
import numpy as np
import cv2
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database import db_session, generate_password_hash
from ai_face_engine import ai_face_engine

FACES_DIR = os.path.join(BASE_DIR, 'uploads', 'faces')
os.makedirs(FACES_DIR, exist_ok=True)

# List of genuine Tamil Nadu Indian names
TN_BOYS_NAMES = [
    "K. Karthik Raja", "M. Vigneshwaran", "P. Saravanan", "R. Selvakumar", "K. Aravindhan",
    "V. Manikandan", "R. Dinesh Kumar", "M. Suresh Kannan", "K. Vijay Anand", "P. Harish Kumar",
    "S. Prakash Raj", "N. Gopinath", "T. Balamurugan", "M. Muthukumar", "S. Siva Prakash",
    "A. Loganathan", "G. Santhosh", "V. Mohan Raj", "R. Naveen Kumar", "K. Ajith Kumar",
    "D. Praveen", "C. Vignesh", "S. Ragavan", "P. Senthilnathan", "M. Sivakumar",
    "R. Ashwin", "K. Sudhakar", "T. Gokulnath", "B. Sasikumar", "A. Sakthivel"
]

TN_GIRLS_NAMES = [
    "S. Soundarya", "R. Ananya Devi", "V. Priyadharshini", "T. Abirami", "G. Keerthana",
    "M. Nithya Shree", "S. Meena Kumari", "D. Deepa Lakshmi", "B. Kavitha", "J. Janani",
    "S. Pavithra", "R. Kaviya", "M. Dharshini", "K. Swetha", "T. Subashini",
    "V. Nivetha", "S. Gayathri", "P. Malathi", "R. Suganya", "A. Sneha",
    "K. Harini", "M. Sandhiya", "N. Divya Bharathi", "R. Menaka", "S. Akshaya",
    "P. Monisha", "T. Bhuvaneshwari", "V. Sharmila", "D. Revathi", "K. Gomathi"
]

TN_DISTRICTS = [
    "Tiruchirappalli", "Perambalur", "Thanjavur", "Madurai", "Coimbatore",
    "Salem", "Dindigul", "Karur", "Pudukkottai", "Erode",
    "Tirunelveli", "Vellore", "Cuddalore", "Namakkal", "Theni",
    "Thoothukudi", "Virudhunagar", "Ariyalur", "Nagapattinam", "Chennai"
]

def generate_tn_portrait(name, gender, student_id, filename):
    """Generates a high-quality Tamil Nadu student portrait with Indian features and DSU badge."""
    width, height = 320, 360
    img = Image.new("RGB", (width, height), (225, 235, 245))
    draw = ImageDraw.Draw(img)

    # Studio background gradient (light blue/grey vignette)
    # Seed per student so each background and face has subtle distinct variety
    rand_seed = abs(hash(student_id)) % 10000
    rng = random.Random(rand_seed)

    bg_h = rng.randint(200, 220)
    for y in range(height):
        ratio = y / height
        r = int(bg_h + ratio * 20)
        g = int(bg_h + 10 + ratio * 15)
        b = int(235 - ratio * 15)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Shoulders / College Shirt
    shirt_palette = [
        (25, 65, 130),  # Deep Royal Blue
        (35, 80, 150),  # Classic Blue
        (40, 110, 140), # Teal Blue
        (130, 30, 50),  # Maroon
        (30, 90, 60),   # Forest Green
        (240, 240, 245) # White
    ]
    shirt_color = rng.choice(shirt_palette)
    draw.ellipse([30, 240, 290, 480], fill=shirt_color)

    # Collar / Necktie or Kurta V-neck
    draw.polygon([(135, 240), (160, 290), (185, 240)], fill=(255, 255, 255))
    if gender == "Male":
        tie_color = (180, 20, 30) if shirt_color != (130, 30, 50) else (20, 40, 90)
        draw.polygon([(152, 280), (168, 280), (164, 350), (156, 350)], fill=tie_color) # Tie
    draw.polygon([(145, 210), (175, 210), (165, 255), (155, 255)], fill=(195, 145, 105)) # Neck

    # Indian Skin Tone (warm South Indian wheatish/tan with natural variance)
    skin_base = rng.randint(188, 214)
    skin_tone = (skin_base, int(skin_base * 0.76), int(skin_base * 0.58))
    shadow_skin = (skin_tone[0] - 25, skin_tone[1] - 22, skin_tone[2] - 20)

    # Head / Face oval
    draw.ellipse([85, 80, 235, 250], fill=skin_tone, outline=shadow_skin, width=1)

    # Ears
    draw.ellipse([75, 140, 92, 190], fill=shadow_skin)
    draw.ellipse([78, 145, 90, 185], fill=skin_tone)
    draw.ellipse([228, 140, 245, 190], fill=shadow_skin)
    draw.ellipse([230, 145, 242, 185], fill=skin_tone)

    # Hair (Dark brown/black)
    hair_color = (25, 20, 20)
    if gender == "Male":
        # Neat side part
        draw.ellipse([80, 55, 240, 140], fill=hair_color)
        draw.polygon([(80, 100), (95, 150), (105, 100)], fill=hair_color) # Sideburn left
        draw.polygon([(240, 100), (225, 150), (215, 100)], fill=hair_color) # Sideburn right
    else:
        # Long hair with side drape
        draw.ellipse([75, 50, 245, 150], fill=hair_color)
        draw.ellipse([65, 100, 105, 280], fill=hair_color)
        draw.ellipse([215, 100, 255, 280], fill=hair_color)

    # Eyebrows
    draw.arc([105, 125, 145, 145], 190, 350, fill=(35, 25, 25), width=3)
    draw.arc([175, 125, 215, 145], 190, 350, fill=(35, 25, 25), width=3)

    # Eyes
    draw.ellipse([110, 142, 142, 160], fill=(245, 245, 245), outline=(60, 40, 35))
    draw.ellipse([178, 142, 210, 160], fill=(245, 245, 245), outline=(60, 40, 35))
    # Iris (Deep dark brown)
    draw.ellipse([120, 144, 134, 158], fill=(30, 20, 15))
    draw.ellipse([188, 144, 202, 158], fill=(30, 20, 15))
    # Catchlight
    draw.ellipse([126, 146, 129, 149], fill=(255, 255, 255))
    draw.ellipse([194, 146, 197, 149], fill=(255, 255, 255))

    # Traditional small bindi / pottu for Tamil Nadu female students
    if gender == "Female":
        draw.ellipse([157, 132, 163, 138], fill=(160, 20, 20)) # Small maroon bindi
    else:
        # Small sandalwood / vibhuti / tilak dot
        draw.line([(155, 124), (165, 124)], fill=(235, 225, 210), width=2)
        draw.ellipse([158, 127, 162, 131], fill=(180, 40, 40))

    # Nose
    draw.line([(160, 155), (156, 185), (164, 188)], fill=shadow_skin, width=2)
    draw.arc([150, 180, 170, 192], 20, 160, fill=shadow_skin, width=2)

    # Lips / Gentle Smile
    lip_color = (175, 85, 75) if gender == "Male" else (190, 70, 80)
    draw.arc([140, 200, 180, 218], 15, 165, fill=lip_color, width=3)
    draw.arc([144, 204, 176, 216], 25, 155, fill=(140, 50, 50), width=2)

    # Dhanalakshmi Srinivasan University College ID Card & Lanyard
    # Lanyard straps around neck
    draw.line([(120, 240), (150, 310)], fill=(255, 215, 0), width=5)
    draw.line([(200, 240), (170, 310)], fill=(255, 215, 0), width=5)
    # Lanyard clip
    draw.rectangle([153, 305, 167, 315], fill=(190, 195, 200))

    # University Watermark Banner on bottom
    draw.rectangle([35, 315, 285, 355], fill=(15, 30, 70))
    draw.text((45, 320), "DHANALAKSHMI SRINIVASAN UNIV", fill=(255, 215, 0))
    draw.text((45, 336), f"ID: {student_id} • TRICHY, TAMIL NADU", fill=(200, 225, 255))

    save_path = os.path.join(FACES_DIR, filename)
    img.save(save_path, "JPEG", quality=95)
    return save_path

def seed_dsu():
    print("=" * 80)
    print("Seeding Dhanalakshmi Srinivasan University (DSU) & Tamil Nadu Indian Students")
    print("=" * 80)

    uni_id = 'UNI-DSU'
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    today = datetime.date.today().strftime('%Y-%m-%d')

    with db_session() as conn:
        cursor = conn.cursor()

        # 1. Check if already fully seeded
        cursor.execute("SELECT COUNT(*) FROM students WHERE university_id = ?", (uni_id,))
        if cursor.fetchone()[0] >= 50:
            return  # Already populated, fast return

        cursor.execute("SELECT id FROM universities WHERE id = ?", (uni_id,))
        existing_uni = cursor.fetchone()

        if not existing_uni:
            cursor.execute('''
                INSERT INTO universities (id, name, email, address, status, subscription_plan, approved_at, approved_by)
                VALUES (?, 'Dhanalakshmi Srinivasan University', 'contact@dsuniversity.ac.in',
                        'NH-45, Trichy-Chennai Highway, Samayapuram, Tiruchirappalli, Tamil Nadu - 621112',
                        'active', 'Enterprise', ?, 'Platform Super Administrator')
            ''', (uni_id, now))
            print("[+] Added University: Dhanalakshmi Srinivasan University (UNI-DSU)")
        else:
            print("[*] Dhanalakshmi Srinivasan University already exists, refreshing departments & students...")

        # 2. Add Users (University Admin, HODs, Faculty)
        dsu_admin_pass = generate_password_hash("DSUAdmin@123")
        cursor.execute("SELECT id FROM users WHERE email = 'admin@dsuniversity.ac.in'")
        if not cursor.fetchone():
            cursor.execute('''
                INSERT INTO users (university_id, email, password_hash, full_name, role, permissions)
                VALUES (?, 'admin@dsuniversity.ac.in', ?, 'Dr. A. Srinivasan (Chancellor)', 'university_admin', '["all"]')
            ''', (uni_id, dsu_admin_pass))
            print("[+] Created University Admin: admin@dsuniversity.ac.in")

        staff_pass = generate_password_hash("Staff@123")
        staff_accounts = [
            ('hod.cse@dsuniversity.ac.in', 'Prof. K. Murugan (HOD - CSE)', 'Computer Science & Engineering', '["all"]'),
            ('hod.it@dsuniversity.ac.in', 'Dr. S. Meenakshi (HOD - IT & AI)', 'Information Technology', '["all"]'),
            ('hod.ece@dsuniversity.ac.in', 'Dr. P. Thangaraj (HOD - ECE)', 'Electronics & Communication', '["students", "attendance", "marks", "assignments"]'),
            ('hod.eee@dsuniversity.ac.in', 'Prof. R. Senthil Nathan (HOD - EEE)', 'Electrical & Electronics', '["students", "attendance", "marks", "assignments"]'),
            ('staff.cse@dsuniversity.ac.in', 'Dr. V. Anandha Krishnan', 'Computer Science & Engineering', '["students", "attendance", "marks", "assignments"]')
        ]
        for em, fn, dept_name, perms in staff_accounts:
            cursor.execute("SELECT id FROM users WHERE email = ?", (em,))
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO users (university_id, email, password_hash, full_name, role, department, permissions)
                    VALUES (?, ?, ?, ?, 'staff', ?, ?)
                ''', (uni_id, em, staff_pass, fn, dept_name, perms))
                print(f"[+] Created Faculty Account: {em} ({fn})")

        # 3. Add Departments
        depts_data = [
            ('CSE', 'Computer Science & Engineering', 'Prof. K. Murugan'),
            ('AIDS', 'Artificial Intelligence & Data Science', 'Dr. S. Meenakshi'),
            ('IT', 'Information Technology', 'Dr. S. Meenakshi'),
            ('ECE', 'Electronics & Communication Engineering', 'Dr. P. Thangaraj'),
            ('EEE', 'Electrical & Electronics Engineering', 'Prof. R. Senthil Nathan'),
            ('MECH', 'Mechanical & Robotics Engineering', 'Dr. S. Rajendran')
        ]
        dept_ids = {}
        for code, name, hod in depts_data:
            cursor.execute("SELECT id FROM departments WHERE university_id = ? AND code = ?", (uni_id, code))
            r = cursor.fetchone()
            if r:
                dept_ids[code] = r[0]
            else:
                cursor.execute("INSERT INTO departments (university_id, code, name, head_of_dept) VALUES (?, ?, ?, ?)",
                               (uni_id, code, name, hod))
                dept_ids[code] = cursor.lastrowid
                print(f"[+] Created Department: {name} ({code})")

        # 4. Add Courses
        courses_data = [
            ('CSE', 'B.Tech Computer Science and Engineering', 'Core Computer Science, Algorithms, Operating Systems and Cloud Computing.', 180, dept_ids['CSE']),
            ('AIDS', 'B.Tech Artificial Intelligence and Data Science', 'Machine Learning, Deep Neural Networks, Big Data and Generative AI.', 120, dept_ids['AIDS']),
            ('IT', 'B.Tech Information Technology', 'Enterprise Full Stack Web Development, Cloud Services and Database Engineering.', 120, dept_ids['IT']),
            ('ECE', 'B.Tech Electronics and Communication Engineering', 'VLSI, Embedded Systems, IoT, Robotics and Signal Processing.', 120, dept_ids['ECE']),
            ('EEE', 'B.Tech Electrical and Electronics Engineering', 'Power Systems, Renewable Energy, EV Technology and Drives.', 60, dept_ids['EEE']),
            ('CYBER', 'B.Tech Cyber Security & Digital Forensics', 'Network Defense, Ethical Hacking, Cryptography and Security Auditing.', 60, dept_ids['CSE'])
        ]
        course_ids = {}
        for code, name, desc, intake, d_id in courses_data:
            cursor.execute("SELECT id FROM courses WHERE university_id = ? AND code = ?", (uni_id, code))
            r = cursor.fetchone()
            if r:
                course_ids[code] = r[0]
            else:
                cursor.execute("""
                    INSERT INTO courses (university_id, code, name, description, intake_capacity, department_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (uni_id, code, name, desc, intake, d_id))
                course_ids[code] = cursor.lastrowid
                print(f"[+] Created Course: {name}")

        # 5. Add Batches & Academic Years
        batches_data = [
            ('2023-2027', 2023, 2027),
            ('2024-2028', 2024, 2028),
            ('2025-2029', 2025, 2029),
            ('2026-2030', 2026, 2030)
        ]
        batch_ids = {}
        for bname, sy, ey in batches_data:
            cursor.execute("SELECT id FROM batches WHERE university_id = ? AND name = ?", (uni_id, bname))
            r = cursor.fetchone()
            if r:
                batch_ids[bname] = r[0]
            else:
                cursor.execute("INSERT INTO batches (university_id, name, start_year, end_year) VALUES (?, ?, ?, ?)",
                               (uni_id, bname, sy, ey))
                batch_ids[bname] = cursor.lastrowid

        ay_data = [('2023-2024', 0), ('2024-2025', 1), ('2025-2026', 0)]
        for ay_name, is_curr in ay_data:
            cursor.execute("SELECT id FROM academic_years WHERE university_id = ? AND name = ?", (uni_id, ay_name))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO academic_years (university_id, name, is_current) VALUES (?, ?, ?)",
                               (uni_id, ay_name, is_curr))

        # 6. Add Sections
        sec_ids = {}
        for c_code, d_id in [('CSE', dept_ids['CSE']), ('IT', dept_ids['IT']), ('ECE', dept_ids['ECE']), ('EEE', dept_ids['EEE'])]:
            for sec_name in ['Section A', 'Section B']:
                cursor.execute("SELECT id FROM sections WHERE university_id = ? AND department_id = ? AND name = ?",
                               (uni_id, d_id, sec_name))
                r = cursor.fetchone()
                key = f"{c_code}_{sec_name}"
                if r:
                    sec_ids[key] = r[0]
                else:
                    cursor.execute("INSERT INTO sections (university_id, department_id, name, academic_year) VALUES (?, ?, ?, '2024-2025')",
                                   (uni_id, d_id, sec_name))
                    sec_ids[key] = cursor.lastrowid

        # 7. Add Subjects & Examination
        sub_data = [
            (dept_ids['CSE'], 'CS301', 'Data Structures & Algorithms', 4, 3),
            (dept_ids['CSE'], 'CS302', 'Database Management Systems', 4, 3),
            (dept_ids['AIDS'], 'AI301', 'Machine Learning & Neural Networks', 4, 3),
            (dept_ids['IT'], 'IT201', 'Full Stack Web & Cloud Services', 3, 3),
            (dept_ids['ECE'], 'EC301', 'Digital Signal Processing', 4, 3),
            (dept_ids['EEE'], 'EE301', 'Power Electronics & Drives', 4, 3),
        ]
        sub_ids = {}
        for d_id, scode, sname, cred, sem in sub_data:
            cursor.execute("SELECT id FROM subjects WHERE university_id = ? AND code = ?", (uni_id, scode))
            r = cursor.fetchone()
            if r:
                sub_ids[scode] = r[0]
            else:
                cursor.execute("INSERT INTO subjects (university_id, department_id, code, name, credits, semester) VALUES (?, ?, ?, ?, ?, ?)",
                               (uni_id, d_id, scode, sname, cred, sem))
                sub_ids[scode] = cursor.lastrowid

        cursor.execute("SELECT id FROM examinations WHERE university_id = ? AND name LIKE '%Midterm%'", (uni_id,))
        exam_row = cursor.fetchone()
        if exam_row:
            exam_midterm_id = exam_row[0]
        else:
            cursor.execute("""
                INSERT INTO examinations (university_id, name, exam_type, academic_year, semester, exam_date)
                VALUES (?, 'DSU Fall Midterm Examinations 2024', 'Midterm', '2024-2025', 3, '2024-10-22')
            """, (uni_id,))
            exam_midterm_id = cursor.lastrowid

        # 8. Import Students from dataset CSV
        csv_path = os.path.join(BASE_DIR, 'data', 'student_performance_2500.csv')
        if not os.path.exists(csv_path):
            print("[-] CSV dataset not found at", csv_path)
            return

        with open(csv_path, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip()]

        headers = lines[0].split(',')
        data_rows = lines[1:]

        student_pwd = generate_password_hash("Student@123")

        # We will populate the first 60 students with authentic Tamil Nadu names, portraits, and full records
        print(f"[*] Parsing {len(data_rows)} dataset records for Dhanalakshmi Srinivasan University...")

        seeded_count = 0
        b_idx = 0
        g_idx = 0

        for idx, row_str in enumerate(data_rows[:60]):
            parts = row_str.split(',')
            stu_id_raw = parts[0] # e.g. STU1000
            age = int(parts[1]) if parts[1].isdigit() else 20
            gender = parts[2].strip()
            course_raw = parts[3].strip().upper() # CSE, IT, ECE, EEE
            if course_raw == 'CSE':
                c_key = 'CSE'
                c_full = 'B.Tech Computer Science and Engineering'
                d_id = dept_ids['CSE']
            elif course_raw == 'IT':
                c_key = 'IT'
                c_full = 'B.Tech Information Technology'
                d_id = dept_ids['IT']
            elif course_raw == 'ECE':
                c_key = 'ECE'
                c_full = 'B.Tech Electronics and Communication Engineering'
                d_id = dept_ids['ECE']
            else:
                c_key = 'EEE'
                c_full = 'B.Tech Electrical and Electronics Engineering'
                d_id = dept_ids['EEE']

            # Pick authentic Tamil Nadu name
            if gender == 'Male':
                full_name = TN_BOYS_NAMES[b_idx % len(TN_BOYS_NAMES)]
                b_idx += 1
            else:
                full_name = TN_GIRLS_NAMES[g_idx % len(TN_GIRLS_NAMES)]
                g_idx += 1

            tn_district = TN_DISTRICTS[idx % len(TN_DISTRICTS)]
            clean_email = f"{full_name.split()[-1].lower()}.{stu_id_raw.lower()}@dsuniversity.ac.in"
            clean_phone = f"+91 {98000 + (idx * 37) % 1999} {(10000 + (idx * 137) % 89999)}"

            sec_choice = sec_ids.get(f"{c_key}_Section A", list(sec_ids.values())[0])
            b_choice = batch_ids['2024-2028']
            c_choice_id = course_ids.get(c_key, list(course_ids.values())[0])

            logins = int(parts[4]) if parts[4].isdigit() else 120
            content_reads = int(parts[5]) if parts[5].isdigit() else 250
            forum_posts = int(parts[6]) if parts[6].isdigit() else 25
            quiz_reviews = int(parts[7]) if parts[7].isdigit() else 5

            risk_score = float(parts[13]) if len(parts) > 13 else 45.0
            risk_level = parts[14].strip() if len(parts) > 14 else 'Medium Risk'
            suggestion = parts[16].strip(' "') if len(parts) > 16 else 'Maintain academic performance.'

            # Check if student exists
            cursor.execute("SELECT id FROM students WHERE university_id = ? AND student_id = ?", (uni_id, stu_id_raw))
            st_existing = cursor.fetchone()

            filename = f"{uni_id}_{stu_id_raw}.jpg"
            rel_photo_path = f"uploads/faces/{filename}"

            # Generate Tamil Nadu Face Image
            img_path = generate_tn_portrait(full_name, gender, stu_id_raw, filename)

            if st_existing:
                st_pk = st_existing[0]
                cursor.execute("""
                    UPDATE students
                    SET full_name = ?, email = ?, phone = ?, department_id = ?, section_id = ?,
                        course_id = ?, course_name = ?, batch_id = ?, batch_name = ?,
                        profile_photo = ?, logins = ?, content_reads = ?, forum_posts = ?, quiz_reviews = ?
                    WHERE id = ?
                """, (full_name, clean_email, clean_phone, d_id, sec_choice,
                      c_choice_id, c_full, b_choice, '2024-2028',
                      rel_photo_path, logins, content_reads, forum_posts, quiz_reviews, st_pk))
            else:
                cursor.execute('''
                    INSERT INTO students (university_id, student_id, full_name, email, phone, profile_photo,
                                          department_id, section_id, academic_year, semester, enrollment_date,
                                          enrollment_status, gender, age, logins, content_reads, forum_posts,
                                          quiz_reviews, course_id, course_name, batch_id, batch_name,
                                          admission_date, password_hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, '2024-2025', 3, '2024-08-01', 'Active', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '2024-08-01', ?)
                ''', (uni_id, stu_id_raw, full_name, clean_email, clean_phone, rel_photo_path,
                      d_id, sec_choice, gender, age, logins, content_reads, forum_posts, quiz_reviews,
                      c_choice_id, c_full, b_choice, '2024-2028', student_pwd))
                st_pk = cursor.lastrowid

            # Extract biometric vector from portrait and store in face_encodings
            bgr = cv2.imread(img_path)
            if bgr is not None:
                vec, box, _ = ai_face_engine.extract_face_vector(bgr)
                if vec:
                    cursor.execute("""
                        INSERT INTO face_encodings (university_id, student_id, student_code, encoding_vector, photo_path)
                        VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT(university_id, student_id) DO UPDATE SET
                            encoding_vector = excluded.encoding_vector,
                            photo_path = excluded.photo_path,
                            registered_at = CURRENT_TIMESTAMP
                    """, (uni_id, st_pk, stu_id_raw, json.dumps(vec), rel_photo_path))

            # Fee Record in INR (₹1,25,000 Total Tuition Fee)
            total_fee = 125000
            paid_fee = 125000 if risk_level == 'Low Risk' else (85000 if risk_level == 'Medium Risk' else 25000)
            pending_fee = total_fee - paid_fee
            pay_status = 'Paid' if pending_fee == 0 else ('Partial' if paid_fee > 0 else 'Pending')

            cursor.execute("SELECT id FROM fee_records WHERE university_id = ? AND student_id = ?", (uni_id, st_pk))
            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO fee_records (university_id, student_id, academic_year, total_fee, paid_amount, pending_amount, due_date, payment_status)
                    VALUES (?, ?, '2024-2025', ?, ?, ?, '2024-11-30', ?)
                """, (uni_id, st_pk, total_fee, paid_fee, pending_fee, pay_status))
                fee_id = cursor.lastrowid

                if paid_fee > 0:
                    cursor.execute("""
                        INSERT INTO fee_payments (university_id, fee_record_id, amount, payment_date, payment_method, receipt_reference, notes)
                        VALUES (?, ?, ?, '2024-08-10', 'Net Banking / UPI', ?, 'First semester tuition & laboratory fee')
                    """, (uni_id, fee_id, paid_fee, f"REC-DSU-2024-{stu_id_raw}"))

            # Risk Predictions
            cursor.execute("SELECT id FROM risk_predictions WHERE university_id = ? AND student_id = ?", (uni_id, st_pk))
            if not cursor.fetchone():
                reasons = [
                    f"Tamil Nadu District: {tn_district}",
                    f"Portal logins: {logins} sessions",
                    f"Course reads: {content_reads} articles",
                    f"Forum engagement: {forum_posts} interactions"
                ]
                cursor.execute("""
                    INSERT INTO risk_predictions (university_id, student_id, risk_level, risk_score, reasons, recommended_action)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (uni_id, st_pk, risk_level, risk_score, json.dumps(reasons), suggestion))

            # Marks Record
            chosen_sub_code = 'CS301' if c_key == 'CSE' else ('IT201' if c_key == 'IT' else ('EC301' if c_key == 'ECE' else 'EE301'))
            sub_id = sub_ids.get(chosen_sub_code, list(sub_ids.values())[0])

            int_mark = 28 if risk_level == 'Low Risk' else (22 if risk_level == 'Medium Risk' else 14)
            ext_mark = 64 if risk_level == 'Low Risk' else (48 if risk_level == 'Medium Risk' else 24)
            tot_mark = int_mark + ext_mark
            pct = float(tot_mark)
            grade = 'A+' if pct >= 85 else ('B+' if pct >= 70 else ('C' if pct >= 50 else 'F'))
            is_pass = 1 if pct >= 40 else 0

            cursor.execute("SELECT id FROM marks WHERE university_id = ? AND student_id = ? AND subject_id = ?",
                           (uni_id, st_pk, sub_id))
            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO marks (university_id, student_id, subject_id, examination_id, internal_marks,
                                       external_marks, total_marks, max_marks, pass_marks, percentage, grade, is_pass)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 100.0, 40.0, ?, ?, ?)
                """, (uni_id, st_pk, sub_id, exam_midterm_id, int_mark, ext_mark, tot_mark, pct, grade, is_pass))

            # Attendance Record (Last 3 days)
            for day_offset in [1, 2, 3]:
                att_date = (datetime.date.today() - datetime.timedelta(days=day_offset)).strftime('%Y-%m-%d')
                att_stat = 'Present' if (risk_level != 'High Risk' or day_offset == 1) else 'Absent'
                cursor.execute("SELECT id FROM attendance WHERE university_id = ? AND student_id = ? AND date = ?",
                               (uni_id, st_pk, att_date))
                if not cursor.fetchone():
                    cursor.execute("""
                        INSERT INTO attendance (university_id, student_id, department_id, section_id, date, status, method)
                        VALUES (?, ?, ?, ?, ?, ?, 'face_recognition')
                    """, (uni_id, st_pk, d_id, sec_choice, att_date, att_stat))

            seeded_count += 1

        print(f"[+] Successfully seeded {seeded_count} Tamil Nadu students for Dhanalakshmi Srinivasan University!")

        # 9. Initial Audit Log
        cursor.execute('''
            INSERT INTO audit_logs (university_id, user_id, action, details, ip_address)
            VALUES (?, 1, 'DSU_INITIALIZATION', 'Dhanalakshmi Srinivasan University & Tamil Nadu student biometric datasets seeded.', '127.0.0.1')
        ''', (uni_id,))

    print("=" * 80)
    print("Dhanalakshmi Srinivasan University Seeding Completed Successfully!")
    print("Admin: admin@dsuniversity.ac.in | Password: DSUAdmin@123")
    print("=" * 80)

if __name__ == '__main__':
    seed_dsu()
