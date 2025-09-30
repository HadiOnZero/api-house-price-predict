#!/usr/bin/env python3
"""
Setup script untuk Sistem Absensi Face Recognition
Automated installation and configuration
"""

import os
import sys
import subprocess
import platform
import sqlite3
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"🔧 {text}")
    print("="*60)

def print_status(status, message):
    """Print status message"""
    icon = "✅" if status else "❌"
    print(f"{icon} {message}")

def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print_status(True, f"Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print_status(False, f"Python {version.major}.{version.minor}.{version.micro} detected. Requires Python 3.7+")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print_header("Installing Python Dependencies")
    
    try:
        # Upgrade pip first
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        print_status(True, "Upgraded pip")
        
        # Install requirements
        if os.path.exists("requirements.txt"):
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print_status(True, "Installed requirements from requirements.txt")
        else:
            print_status(False, "requirements.txt not found")
            return False
            
        return True
    except subprocess.CalledProcessError as e:
        print_status(False, f"Failed to install dependencies: {e}")
        return False

def install_dlib():
    """Install dlib (face recognition dependency)"""
    print_header("Installing dlib (Face Recognition Dependency)")
    
    system = platform.system()
    
    try:
        if system == "Windows":
            # For Windows, install pre-compiled wheel
            print("Installing dlib for Windows...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "https://pypi.org/simple/dlib/", 
                "dlib==19.24.2"
            ])
        else:
            # For Linux/Mac, install from source
            print("Installing dlib for Linux/Mac...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "dlib"
            ])
        
        print_status(True, "dlib installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print_status(False, f"Failed to install dlib: {e}")
        print("⚠️  You may need to install dlib manually. See README for instructions.")
        return False

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directory Structure")
    
    directories = [
        "templates",
        "static",
        "logs",
        "exports",
        "face_data"
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print_status(True, f"Created directory: {directory}")
        except Exception as e:
            print_status(False, f"Failed to create {directory}: {e}")
    
    return True

def initialize_databases():
    """Initialize SQLite databases"""
    print_header("Initializing Databases")
    
    try:
        # Initialize bengkel.db
        if not os.path.exists("bengkel.db"):
            conn = sqlite3.connect("bengkel.db")
            conn.close()
            print_status(True, "Created bengkel.db")
        else:
            print_status(True, "bengkel.db already exists")
        
        # Initialize attendance.db
        if not os.path.exists("attendance.db"):
            conn = sqlite3.connect("attendance.db")
            
            # Create tables
            cursor = conn.cursor()
            
            # Employees table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    department TEXT,
                    position TEXT,
                    email TEXT,
                    phone TEXT,
                    face_encoding TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Attendance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    date DATE NOT NULL,
                    check_in_time TIME,
                    check_out_time TIME,
                    status TEXT DEFAULT 'hadir',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            print_status(True, "Created attendance.db with tables")
        else:
            print_status(True, "attendance.db already exists")
        
        return True
    except Exception as e:
        print_status(False, f"Database initialization error: {e}")
        return False

def create_sample_data():
    """Create sample data for testing"""
    print_header("Creating Sample Data")
    
    try:
        # Connect to attendance database
        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        
        # Sample employees
        sample_employees = [
            ('EMP001', 'Budi Santoso', 'Teknik', 'Mekanik Senior', 'budi@bengkel.com', '081234567890'),
            ('EMP002', 'Siti Nurhaliza', 'Administrasi', 'Admin', 'siti@bengkel.com', '081234567891'),
            ('EMP003', 'Ahmad Rahman', 'Teknik', 'Mekanik', 'ahmad@bengkel.com', '081234567892'),
        ]
        
        for emp in sample_employees:
            cursor.execute('''
                INSERT OR IGNORE INTO employees (employee_id, name, department, position, email, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', emp)
        
        conn.commit()
        conn.close()
        
        print_status(True, "Created sample employee data")
        return True
    except Exception as e:
        print_status(False, f"Sample data creation error: {e}")
        return False

def create_configuration_files():
    """Create configuration files"""
    print_header("Creating Configuration Files")
    
    try:
        # Create .env file
        env_content = """# Sistem Absensi Face Recognition Configuration

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=3000

# Database Configuration
DATABASE_URL=sqlite:///bengkel.db
ATTENDANCE_DB_URL=sqlite:///attendance.db

# Face Recognition Configuration
FACE_ENCODING_FILE=face_encodings.pkl
FACE_TOLERANCE=0.5
MIN_FACE_SIZE=100

# Security Configuration
SECRET_KEY=your-secret-key-here-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-here

# Camera Configuration
CAMERA_INDEX=0
CAMERA_WIDTH=640
CAMERA_HEIGHT=480

# Attendance Configuration
CHECK_IN_TIME=09:00
CHECK_OUT_TIME=17:00
LATE_THRESHOLD=09:15
"""
        
        with open(".env", "w") as f:
            f.write(env_content)
        
        print_status(True, "Created .env configuration file")
        
        # Create .gitignore
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/

# Database
*.db
*.sqlite
*.sqlite3

# Face recognition data
face_encodings.pkl
face_data/
*.pkl

# Logs
logs/
*.log

# Exports
exports/
*.csv
*.xlsx
*.pdf

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Temporary files
tmp/
temp/
*.tmp
"""
        
        with open(".gitignore", "w") as f:
            f.write(gitignore_content)
        
        print_status(True, "Created .gitignore file")
        return True
    except Exception as e:
        print_status(False, f"Configuration file creation error: {e}")
        return False

def create_startup_script():
    """Create startup script"""
    print_header("Creating Startup Scripts")
    
    try:
        # Create start.sh for Unix/Linux/Mac
        start_sh = """#!/bin/bash

# Sistem Absensi Face Recognition - Startup Script

echo "🚀 Starting Sistem Absensi Face Recognition..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Start API server in background
echo "📡 Starting API server..."
python3 main.py &
API_PID=$!

# Wait for API server to start
sleep 3

# Start web interface in background
echo "🌐 Starting web interface..."
python3 attendance_web.py &
WEB_PID=$!

echo "✅ System started successfully!"
echo "📊 API Server: http://localhost:3000"
echo "🌐 Web Interface: http://localhost:5000"
echo ""
echo "To stop the system, run: ./stop.sh"
echo "Process IDs: API=$API_PID, Web=$WEB_PID"

# Save PIDs for stop script
echo "$API_PID $WEB_PID" > .pids

"""
        
        with open("start.sh", "w") as f:
            f.write(start_sh)
        
        # Make executable
        os.chmod("start.sh", 0o755)
        print_status(True, "Created start.sh script")
        
        # Create stop.sh
        stop_sh = """#!/bin/bash

# Sistem Absensi Face Recognition - Stop Script

if [ -f .pids ]; then
    read API_PID WEB_PID < .pids
    echo "🛑 Stopping system processes..."
    
    if [ ! -z "$API_PID" ]; then
        kill $API_PID 2>/dev/null
        echo "✅ Stopped API server (PID: $API_PID)"
    fi
    
    if [ ! -z "$WEB_PID" ]; then
        kill $WEB_PID 2>/dev/null
        echo "✅ Stopped web interface (PID: $WEB_PID)"
    fi
    
    rm -f .pids
    echo "✅ System stopped successfully!"
else
    echo "⚠️  No running processes found"
fi

"""
        
        with open("stop.sh", "w") as f:
            f.write(stop_sh)
        
        os.chmod("stop.sh", 0o755)
        print_status(True, "Created stop.sh script")
        
        # Create Windows batch files
        start_bat = """@echo off
echo 🚀 Starting Sistem Absensi Face Recognition...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    exit /b 1
)

REM Start API server
echo 📡 Starting API server...
start python main.py

REM Wait for API server to start
timeout /t 3 /nobreak >nul

REM Start web interface
echo 🌐 Starting web interface...
start python attendance_web.py

echo ✅ System started successfully!
echo 📊 API Server: http://localhost:3000
echo 🌐 Web Interface: http://localhost:5000
echo.
echo To stop the system, close the command windows or run stop.bat
"""
        
        with open("start.bat", "w") as f:
            f.write(start_bat)
        
        print_status(True, "Created start.bat script")
        
        return True
    except Exception as e:
        print_status(False, f"Startup script creation error: {e}")
        return False

def main():
    """Main setup function"""
    print_header("SISTEM ABSENSI FACE RECOGNITION - SETUP")
    print("This script will help you set up the Face Recognition Attendance System")
    print("Make sure you have Python 3.7+ installed before proceeding.")
    print()
    
    steps = [
        ("Python Version Check", check_python_version),
        ("Install Dependencies", install_dependencies),
        ("Install dlib", install_dlib),
        ("Create Directories", create_directories),
        ("Initialize Databases", initialize_databases),
        ("Create Sample Data", create_sample_data),
        ("Create Configuration", create_configuration_files),
        ("Create Startup Scripts", create_startup_script),
    ]
    
    results = {}
    
    for step_name, step_func in steps:
        try:
            results[step_name] = step_func()
            if not results[step_name] and step_name == "Install dlib":
                print("⚠️  dlib installation failed, but system can still work without face recognition")
                results[step_name] = True  # Don't fail the entire setup
        except Exception as e:
            print_status(False, f"Setup error in {step_name}: {e}")
            results[step_name] = False
    
    # Final summary
    print_header("SETUP COMPLETE")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"Setup completed: {passed}/{total} steps successful")
    print()
    
    if passed == total:
        print("🎉 Setup completed successfully!")
        print()
        print("📋 Next steps:")
        print("1. Review .env file and update configuration if needed")
        print("2. Run the system:")
        if platform.system() == "Windows":
            print("   - Windows: start.bat")
        else:
            print("   - Linux/Mac: ./start.sh")
        print("3. Access the web interface: http://localhost:5000")
        print("4. API documentation: http://localhost:3000")
        print()
        print("📖 For more information, see README.md")
        print("🧪 Run tests: python test_system.py")
    else:
        print(f"⚠️  Setup completed with {total - passed} errors.")
        print("Please check the error messages above and try again.")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed: {e}")
        sys.exit(1)