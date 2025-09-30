import cv2
import face_recognition
import numpy as np
import pickle
import os
from datetime import datetime, timedelta
import sqlite3
import json
from typing import List, Dict, Optional, Tuple
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FaceRecognitionAttendanceSystem:
    """
    Enhanced Face Recognition Attendance System with database integration
    """
    
    def __init__(self, db_path: str = "attendance.db"):
        self.db_path = db_path
        self.known_faces = []
        self.known_names = []
        self.known_ids = []
        self.face_data_file = "face_encodings.pkl"
        self.init_database()
        self.load_face_data()
        
    def init_database(self):
        """Initialize SQLite database for attendance records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create employees table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                department TEXT,
                position TEXT,
                email TEXT,
                phone TEXT,
                face_encoding BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create attendance table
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
                FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
            )
        ''')
        
        # Create attendance summary table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                month_year TEXT NOT NULL,
                total_days INTEGER DEFAULT 0,
                present_days INTEGER DEFAULT 0,
                late_days INTEGER DEFAULT 0,
                absent_days INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def load_face_data(self):
        """Load face encodings from pickle file and database"""
        try:
            if os.path.exists(self.face_data_file):
                with open(self.face_data_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_faces = data['encodings']
                    self.known_names = data['names']
                    self.known_ids = data.get('ids', [])
                logger.info(f"Loaded {len(self.known_faces)} face encodings from pickle file")
            
            # Load from database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT employee_id, name, face_encoding FROM employees WHERE face_encoding IS NOT NULL')
            employees = cursor.fetchall()
            
            for emp in employees:
                emp_id, name, face_encoding_blob = emp
                if face_encoding_blob:
                    face_encoding = pickle.loads(face_encoding_blob)
                    if emp_id not in self.known_ids:
                        self.known_faces.append(face_encoding)
                        self.known_names.append(name)
                        self.known_ids.append(emp_id)
            
            conn.close()
            logger.info(f"Total loaded faces: {len(self.known_faces)}")
            
        except Exception as e:
            logger.error(f"Error loading face data: {e}")
    
    def save_face_data(self):
        """Save face encodings to pickle file"""
        try:
            with open(self.face_data_file, 'wb') as f:
                pickle.dump({
                    'encodings': self.known_faces,
                    'names': self.known_names,
                    'ids': self.known_ids
                }, f)
            logger.info("Face data saved successfully")
        except Exception as e:
            logger.error(f"Error saving face data: {e}")
    
    def register_employee(self, employee_id: str, name: str, department: str = "", 
                         position: str = "", email: str = "", phone: str = "") -> bool:
        """Register new employee in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO employees (employee_id, name, department, position, email, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (employee_id, name, department, position, email, phone))
            
            conn.commit()
            conn.close()
            logger.info(f"Employee {name} ({employee_id}) registered successfully")
            return True
            
        except sqlite3.IntegrityError:
            logger.error(f"Employee ID {employee_id} already exists")
            return False
        except Exception as e:
            logger.error(f"Error registering employee: {e}")
            return False
    
    def capture_face_encoding(self, employee_id: str) -> bool:
        """Capture face encoding for employee"""
        video_capture = cv2.VideoCapture(0)
        face_captured = False
        
        print(f"\nMengambil foto wajah untuk employee ID: {employee_id}")
        print("Petunjuk:")
        print("- Posisikan wajah Anda di depan kamera")
        print("- Tekan 'c' untuk capture foto")
        print("- Tekan 'q' untuk keluar")
        
        captured_encodings = []
        
        while True:
            ret, frame = video_capture.read()
            if not ret:
                break
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            # Draw rectangles around faces
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Add instructions on frame
            cv2.putText(frame, f"Wajah terdeteksi: {len(face_locations)}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Tekan 'c' untuk capture, 'q' untuk keluar", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow('Face Registration', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('c'):
                if len(face_locations) == 1:
                    face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    captured_encodings.append(face_encoding)
                    
                    # Take multiple samples for better accuracy
                    if len(captured_encodings) >= 3:
                        # Average the encodings
                        avg_encoding = np.mean(captured_encodings, axis=0)
                        
                        # Save to database
                        if self._save_face_encoding_to_db(employee_id, avg_encoding):
                            # Add to current session
                            conn = sqlite3.connect(self.db_path)
                            cursor = conn.cursor()
                            cursor.execute('SELECT name FROM employees WHERE employee_id = ?', (employee_id,))
                            result = cursor.fetchone()
                            conn.close()
                            
                            if result:
                                name = result[0]
                                self.known_faces.append(avg_encoding)
                                self.known_names.append(name)
                                self.known_ids.append(employee_id)
                                self.save_face_data()
                                
                                face_captured = True
                                print(f"✓ Wajah berhasil diambil untuk {name}!")
                                break
                        
                elif len(face_locations) == 0:
                    print("⚠ Tidak ada wajah terdeteksi!")
                else:
                    print("⚠ Lebih dari satu wajah terdeteksi!")
            
            elif key == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        if not face_captured:
            print("✗ Gagal mengambil foto wajah")
        
        return face_captured
    
    def _save_face_encoding_to_db(self, employee_id: str, face_encoding: np.ndarray) -> bool:
        """Save face encoding to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            encoding_blob = pickle.dumps(face_encoding)
            
            cursor.execute('''
                UPDATE employees 
                SET face_encoding = ?, updated_at = CURRENT_TIMESTAMP
                WHERE employee_id = ?
            ''', (encoding_blob, employee_id))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Error saving face encoding to database: {e}")
            return False
    
    def mark_attendance(self, employee_id: str, name: str) -> Tuple[bool, str]:
        """Mark attendance for employee"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            now = datetime.now()
            today = now.date()
            current_time = now.time()
            
            # Check if already checked in today
            cursor.execute('''
                SELECT id, check_in_time FROM attendance 
                WHERE employee_id = ? AND date = ?
            ''', (employee_id, today))
            
            existing_record = cursor.fetchone()
            
            if existing_record:
                record_id, check_in_time = existing_record
                
                # Update check-out time
                cursor.execute('''
                    UPDATE attendance 
                    SET check_out_time = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (current_time, record_id))
                
                message = f"Check-out berhasil: {current_time.strftime('%H:%M:%S')}"
            else:
                # New check-in
                cursor.execute('''
                    INSERT INTO attendance (employee_id, name, date, check_in_time)
                    VALUES (?, ?, ?, ?)
                ''', (employee_id, name, today, current_time))
                
                message = f"Check-in berhasil: {current_time.strftime('%H:%M:%S')}"
            
            conn.commit()
            conn.close()
            
            logger.info(f"Attendance marked for {name} ({employee_id}): {message}")
            return True, message
            
        except Exception as e:
            logger.error(f"Error marking attendance: {e}")
            return False, f"Error: {str(e)}"
    
    def recognize_and_mark_attendance(self) -> Dict[str, any]:
        """Run face recognition and mark attendance"""
        video_capture = cv2.VideoCapture(0)
        
        print("\n=== SISTEM ABSENSI FACE RECOGNITION ===")
        print("Petunjuk:")
        print("- Posisikan wajah Anda di depan kamera")
        print("- Sistem akan otomatis mengenali wajah Anda")
        print("- Tekan 'q' untuk keluar")
        
        recognized_today = set()
        attendance_results = []
        
        while True:
            ret, frame = video_capture.read()
            if not ret:
                break
            
            # Optimize for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=0.5)
                name = "Unknown"
                employee_id = None
                
                # Find best match
                face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = self.known_names[best_match_index]
                        employee_id = self.known_ids[best_match_index]
                
                # Scale back up to original size
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Draw rectangle and name
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                # Mark attendance if recognized
                if employee_id and name != "Unknown" and employee_id not in recognized_today:
                    success, message = self.mark_attendance(employee_id, name)
                    if success:
                        recognized_today.add(employee_id)
                        attendance_results.append({
                            'employee_id': employee_id,
                            'name': name,
                            'message': message,
                            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
                        print(f"✓ {name}: {message}")
            
            # Show status
            cv2.putText(frame, f"Terkenali hari ini: {len(recognized_today)}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Tekan 'q' untuk keluar", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow('Face Recognition Attendance', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        return {
            'success': True,
            'attendance_count': len(attendance_results),
            'results': attendance_results
        }
    
    def get_attendance_report(self, start_date: str = None, end_date: str = None, 
                            employee_id: str = None) -> List[Dict]:
        """Get attendance report"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = '''
                SELECT a.employee_id, e.name, a.date, a.check_in_time, 
                       a.check_out_time, a.status
                FROM attendance a
                JOIN employees e ON a.employee_id = e.employee_id
                WHERE 1=1
            '''
            params = []
            
            if start_date:
                query += ' AND a.date >= ?'
                params.append(start_date)
            
            if end_date:
                query += ' AND a.date <= ?'
                params.append(end_date)
            
            if employee_id:
                query += ' AND a.employee_id = ?'
                params.append(employee_id)
            
            query += ' ORDER BY a.date DESC, a.check_in_time DESC'
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            attendance_data = []
            for row in results:
                attendance_data.append({
                    'employee_id': row[0],
                    'name': row[1],
                    'date': row[2],
                    'check_in_time': row[3],
                    'check_out_time': row[4],
                    'status': row[5],
                    'work_duration': self._calculate_work_duration(row[3], row[4])
                })
            
            conn.close()
            return attendance_data
            
        except Exception as e:
            logger.error(f"Error getting attendance report: {e}")
            return []
    
    def _calculate_work_duration(self, check_in: str, check_out: str) -> str:
        """Calculate work duration"""
        if not check_in or not check_out:
            return "-"
        
        try:
            check_in_time = datetime.strptime(check_in, '%H:%M:%S')
            check_out_time = datetime.strptime(check_out, '%H:%M:%S')
            duration = check_out_time - check_in_time
            
            hours = duration.seconds // 3600
            minutes = (duration.seconds % 3600) // 60
            
            return f"{hours}h {minutes}m"
        except:
            return "-"
    
    def get_employee_stats(self, employee_id: str) -> Dict:
        """Get employee attendance statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current month stats
            current_month = datetime.now().strftime('%Y-%m')
            
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_days,
                    COUNT(CASE WHEN check_in_time IS NOT NULL THEN 1 END) as present_days,
                    COUNT(CASE WHEN check_in_time > '09:00:00' THEN 1 END) as late_days
                FROM attendance
                WHERE employee_id = ? AND strftime('%Y-%m', date) = ?
            ''', (employee_id, current_month))
            
            stats = cursor.fetchone()
            
            # Get employee info
            cursor.execute('SELECT name, department, position FROM employees WHERE employee_id = ?', (employee_id,))
            employee_info = cursor.fetchone()
            
            conn.close()
            
            if employee_info:
                return {
                    'employee_id': employee_id,
                    'name': employee_info[0],
                    'department': employee_info[1],
                    'position': employee_info[2],
                    'total_working_days': stats[0],
                    'present_days': stats[1],
                    'late_days': stats[2],
                    'attendance_rate': round((stats[1] / stats[0] * 100), 1) if stats[0] > 0 else 0
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"Error getting employee stats: {e}")
            return {}
    
    def export_attendance_to_csv(self, filename: str = None) -> bool:
        """Export attendance data to CSV"""
        if not filename:
            filename = f"attendance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            attendance_data = self.get_attendance_report()
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['employee_id', 'name', 'date', 'check_in_time', 
                             'check_out_time', 'work_duration', 'status']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for record in attendance_data:
                    writer.writerow(record)
            
            logger.info(f"Attendance data exported to {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting attendance data: {e}")
            return False

def main():
    """Main function for testing"""
    system = FaceRecognitionAttendanceSystem()
    
    while True:
        print("\n=== FACE RECOGNITION ATTENDANCE SYSTEM ===")
        print("1. Register New Employee")
        print("2. Capture Face Encoding")
        print("3. Run Attendance System")
        print("4. View Attendance Report")
        print("5. Export Attendance to CSV")
        print("6. Exit")
        
        choice = input("\nPilih menu (1-6): ")
        
        if choice == '1':
            employee_id = input("Employee ID: ")
            name = input("Name: ")
            department = input("Department (optional): ")
            position = input("Position (optional): ")
            
            if system.register_employee(employee_id, name, department, position):
                print(f"✓ Employee {name} registered successfully!")
            else:
                print("✗ Failed to register employee")
        
        elif choice == '2':
            employee_id = input("Employee ID: ")
            if system.capture_face_encoding(employee_id):
                print("✓ Face encoding captured successfully!")
            else:
                print("✗ Failed to capture face encoding")
        
        elif choice == '3':
            result = system.recognize_and_mark_attendance()
            print(f"\nAttendance completed. {result['attendance_count']} records processed.")
        
        elif choice == '4':
            employee_id = input("Employee ID (leave blank for all): ")
            start_date = input("Start date (YYYY-MM-DD, leave blank for all): ")
            end_date = input("End date (YYYY-MM-DD, leave blank for all): ")
            
            report = system.get_attendance_report(
                start_date if start_date else None,
                end_date if end_date else None,
                employee_id if employee_id else None
            )
            
            print(f"\nAttendance Report ({len(report)} records):")
            print("-" * 80)
            for record in report[:10]:  # Show first 10 records
                print(f"{record['date']} | {record['employee_id']} | {record['name']} | "
                      f"In: {record['check_in_time']} | Out: {record['check_out_time']} | "
                      f"Duration: {record['work_duration']}")
            
            if len(report) > 10:
                print(f"... and {len(report) - 10} more records")
        
        elif choice == '5':
            filename = input("Filename (leave blank for auto-generated): ")
            if system.export_attendance_to_csv(filename if filename else None):
                print("✓ Attendance data exported successfully!")
            else:
                print("✗ Failed to export attendance data")
        
        elif choice == '6':
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()