# LAN Face Attendance System

A classroom attendance system where students use their own smartphones to mark attendance through a local network (LAN). The teacher runs the server application on their laptop, and students connect to the teacher's hotspot/Wi-Fi to access the web application. The system verifies student identity using facial recognition and records attendance automatically.

---

## Technical Stack
* **Backend**: FastAPI, Uvicorn, SQLAlchemy (SQLite in WAL mode)
* **Frontend**: HTML5, Jinja2, CSS3 (Glassmorphism design, vanilla CSS)
* **Face Recognition**: dlib, face_recognition, OpenCV

---

## Installation & Setup

### 1. Prerequisites
Make sure your system has C++ build tools installed (required to compile `dlib`):
```bash
# On Ubuntu/Debian/Pop!_OS:
sudo apt update
sudo apt install -y build-essential cmake libboost-all-dev
```

### 2. Virtual Environment Setup
Clone the repository and set up a Python virtual environment:
```bash
git clone https://github.com/yared-Habtamu/ml_attendance_system.git
cd ml_attendance_system

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries inside the activated virtual environment:
```bash
# Downgrade setuptools first to ensure pkg_resources is compatible
pip install "setuptools<70"

# Install remaining libraries
pip install fastapi==0.115.0 uvicorn[standard]==0.32.0 SQLAlchemy==2.0.36 alembic==1.13.2 Jinja2==3.1.4 MarkupSafe==3.0.2 python-multipart==0.0.12 numpy==2.2.0 opencv-python-headless==4.10.0.84 face_recognition==1.3.0 Pillow==10.4.0 tqdm==4.66.5 loguru==0.7.2
```

---

## How to Run

Start the FastAPI application on your laptop:
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
* **Teacher Access (Local)**: Open `http://127.0.0.1:8000` in your web browser.
* **Student Access (LAN)**: Open `http://<TEACHER_LAPTOP_LAN_IP>:8000` from mobile devices.

---

## Step-by-Step Usage Flow

### 1. Start the Hotspot / Connect to the Same Network
* **Teacher**: Turn on a Wi-Fi hotspot on your laptop (or connect to the same classroom router).
* **Students**: Connect their smartphones to the teacher's hotspot/Wi-Fi network.

### 2. Import Student List
* Open the Teacher Dashboard (`http://127.0.0.1:8000`).
* Under **Import Student List**, upload a CSV file with the following headers:
  ```csv
  StudentID,Name,Department,Section
  ```
  *(A sample `students.csv` is provided in the repository root for testing).*

### 3. Register Student Faces (Day 1)
* Instruct students to open `http://<TEACHER_IP>:8000/attendance/register` on their mobile phones.
* Students select their name/ID, align their face with the on-screen camera stream, and capture three angles (Center, Left, Right).
* Submit registration to save the face profile encodings.

### 4. Create and Start a Session
* On the Teacher Dashboard, select a course, set the session duration (e.g. 50 minutes), and click **Start Session**.
* A dynamic join link and QR Code will be displayed for the students.

### 5. Mark Attendance
* Students navigate to `http://<TEACHER_IP>:8000/attendance/` (or scan the QR Code).
* Students select their name, take a quick selfie verification, and submit.
* The system checks the facial encoding against the registered Day 1 profile. If matched, attendance is recorded as **Present** or **Late** (based on arrival time).

### 6. View & Export Reports
* The teacher monitors live check-ins in real-time from the dashboard.
* Go to the **Reports** page to view summary statistics and download detailed session sheets in CSV format.