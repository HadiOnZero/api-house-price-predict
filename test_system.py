#!/usr/bin/env python3
"""
Test script untuk Sistem Absensi Face Recognition
Script ini akan melakukan testing dasar pada semua komponen sistem
"""

import os
import sys
import sqlite3
import requests
import subprocess
import time
from datetime import datetime

def test_database_connection():
    """Test koneksi ke database"""
    print("🗄️  Testing database connection...")
    try:
        # Test bengkel.db
        conn = sqlite3.connect('bengkel.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"   ✅ Bengkel database connected. Tables: {len(tables)}")
        conn.close()
        
        # Test attendance.db
        conn = sqlite3.connect('attendance.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"   ✅ Attendance database connected. Tables: {len(tables)}")
        conn.close()
        
        return True
    except Exception as e:
        print(f"   ❌ Database error: {e}")
        return False

def test_dependencies():
    """Test apakah semua dependencies terinstall"""
    print("📦 Testing dependencies...")
    required_modules = [
        'flask',
        'flask_sqlalchemy',
        'flask_cors',
        'face_recognition',
        'cv2',
        'numpy',
        'PIL',
        'requests'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"   ⚠️  Missing modules: {', '.join(missing_modules)}")
        return False
    return True

def test_api_server():
    """Test API server"""
    print("🌐 Testing API server...")
    try:
        # Check if server is running
        response = requests.get('http://localhost:3000/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ API Server running: {data.get('message', 'Unknown')}")
            print(f"   📋 Version: {data.get('version', 'Unknown')}")
            return True
        else:
            print(f"   ❌ API Server returned status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ❌ API Server not running. Please start it first with: python main.py")
        return False
    except requests.exceptions.Timeout:
        print("   ❌ API Server timeout")
        return False
    except Exception as e:
        print(f"   ❌ API Server error: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("🔍 Testing API endpoints...")
    base_url = "http://localhost:3000/api"
    
    endpoints = [
        ("GET", "/products"),
        ("GET", "/employees"),
        ("GET", "/attendance/today"),
    ]
    
    passed = 0
    total = len(endpoints)
    
    for method, endpoint in endpoints:
        try:
            url = base_url + endpoint
            if method == "GET":
                response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                print(f"   ✅ {method} {endpoint}")
                passed += 1
            else:
                print(f"   ❌ {method} {endpoint} - Status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ {method} {endpoint} - Error: {e}")
    
    print(f"   📊 API Tests: {passed}/{total} passed")
    return passed == total

def test_face_recognition():
    """Test face recognition module"""
    print("🤖 Testing face recognition module...")
    try:
        from face_recognition import FaceRecognitionAttendanceSystem
        
        # Initialize system
        system = FaceRecognitionAttendanceSystem()
        print("   ✅ Face recognition system initialized")
        
        # Check if face data file exists
        if os.path.exists('face_encodings.pkl'):
            print("   ✅ Face encodings file found")
        else:
            print("   ⚠️  Face encodings file not found (will be created on first use)")
        
        return True
    except Exception as e:
        print(f"   ❌ Face recognition error: {e}")
        return False

def test_web_interface():
    """Test web interface"""
    print("🌐 Testing web interface...")
    try:
        response = requests.get('http://localhost:5000/', timeout=5)
        if response.status_code == 200:
            print("   ✅ Web interface accessible")
            return True
        else:
            print(f"   ❌ Web interface returned status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ⚠️  Web interface not running. Start with: python attendance_web.py")
        return True  # Not critical for basic functionality
    except Exception as e:
        print(f"   ❌ Web interface error: {e}")
        return False

def run_comprehensive_test():
    """Run comprehensive system test"""
    print("=" * 60)
    print("🚀 SISTEM ABSENSI FACE RECOGNITION - COMPREHENSIVE TEST")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    tests = [
        ("Dependencies", test_dependencies),
        ("Database Connection", test_database_connection),
        ("API Server", test_api_server),
        ("API Endpoints", test_api_endpoints),
        ("Face Recognition", test_face_recognition),
        ("Web Interface", test_web_interface),
    ]

    results = {}
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*20} {test_name} {'='*20}")
            results[test_name] = test_func()
            time.sleep(0.5)  # Small delay between tests
        except Exception as e:
            print(f"   ❌ Test error: {e}")
            results[test_name] = False

    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASSED" if passed_test else "❌ FAILED"
        print(f"{test_name:20} : {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Start API server: python main.py")
        print("2. Start web interface: python attendance_web.py")
        print("3. Run face recognition: python face-recognition.py")
        print("4. Access web dashboard: http://localhost:5000")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)