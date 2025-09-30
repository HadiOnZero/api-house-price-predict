import cv2
import face_recognition
import numpy as np
import pickle
import os
from datetime import datetime
import csv
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

class FaceRecognitionAttendance:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
        self.data_file = "face_data.pkl"
        self.attendance_file = "attendance.csv"
        self.load_face_data()
        
    def load_face_data(self):
        """Load data wajah yang sudah tersimpan"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'rb') as f:
                data = pickle.load(f)
                self.known_faces = data['encodings']
                self.known_names = data['names']
    
    def save_face_data(self):
        """Simpan data wajah"""
        with open(self.data_file, 'wb') as f:
            pickle.dump({
                'encodings': self.known_faces,
                'names': self.known_names
            }, f)
    
    def register_face(self, name):
        """Registrasi wajah karyawan baru"""
        video_capture = cv2.VideoCapture(0)
        face_captured = False
        
        print(f"Registrasi wajah untuk: {name}")
        print("Tekan 'c' untuk capture, 'q' untuk quit")
        
        while True:
            ret, frame = video_capture.read()
            if not ret:
                break
                
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            cv2.putText(frame, "Tekan 'c' untuk capture", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow('Registrasi Wajah', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('c'):
                if len(face_locations) == 1:
                    face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    self.known_faces.append(face_encoding)
                    self.known_names.append(name)
                    self.save_face_data()
                    face_captured = True
                    print(f"Wajah {name} berhasil didaftarkan!")
                    break
                elif len(face_locations) == 0:
                    print("Tidak ada wajah terdeteksi!")
                else:
                    print("Lebih dari satu wajah terdeteksi!")
            
            elif key == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        return face_captured
    
    def mark_attendance(self, name):
        """Catat kehadiran ke file CSV"""
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        file_exists = os.path.exists(self.attendance_file)
        
        # Cek apakah sudah absen hari ini
        if file_exists:
            with open(self.attendance_file, 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) >= 3 and row[0] == name and row[1] == date_str:
                        return False, "Sudah absen hari ini"
        
        with open(self.attendance_file, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['Nama', 'Tanggal', 'Waktu'])
            writer.writerow([name, date_str, time_str])
        
        return True, f"Absensi berhasil: {time_str}"
    
    def run_attendance(self):
        """Jalankan sistem absensi"""
        video_capture = cv2.VideoCapture(0)
        
        print("Sistem Absensi Face Recognition")
        print("Tekan 'q' untuk keluar")
        
        recognized_today = set()
        
        while True:
            ret, frame = video_capture.read()
            if not ret:
                break
            
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=0.5)
                name = "Unknown"
                
                face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = self.known_names[best_match_index]
                        
                        if name not in recognized_today:
                            success, message = self.mark_attendance(name)
                            print(f"{name}: {message}")
                            if success:
                                recognized_today.add(name)
                
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            cv2.imshow('Absensi Face Recognition', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()

class AttendanceGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Absensi Face Recognition")
        self.root.geometry("400x300")
        self.attendance_system = FaceRecognitionAttendance()
        
        title = tk.Label(root, text="Sistem Absensi Face Recognition", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=20)
        
        btn_register = tk.Button(root, text="Registrasi Wajah Baru", 
                                command=self.register_new_face,
                                width=25, height=2, bg="#4CAF50", fg="white",
                                font=("Arial", 10, "bold"))
        btn_register.pack(pady=10)
        
        btn_attendance = tk.Button(root, text="Mulai Absensi", 
                                  command=self.start_attendance,
                                  width=25, height=2, bg="#2196F3", fg="white",
                                  font=("Arial", 10, "bold"))
        btn_attendance.pack(pady=10)
        
        btn_view = tk.Button(root, text="Lihat Data Absensi", 
                            command=self.view_attendance,
                            width=25, height=2, bg="#FF9800", fg="white",
                            font=("Arial", 10, "bold"))
        btn_view.pack(pady=10)
        
        btn_exit = tk.Button(root, text="Keluar", 
                            command=root.quit,
                            width=25, height=2, bg="#f44336", fg="white",
                            font=("Arial", 10, "bold"))
        btn_exit.pack(pady=10)
    
    def register_new_face(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Registrasi Wajah")
        dialog.geometry("300x150")
        
        tk.Label(dialog, text="Masukkan Nama:", font=("Arial", 10)).pack(pady=10)
        name_entry = tk.Entry(dialog, width=30)
        name_entry.pack(pady=10)
        
        def register():
            name = name_entry.get().strip()
            if name:
                dialog.destroy()
                success = self.attendance_system.register_face(name)
                if success:
                    messagebox.showinfo("Sukses", f"Wajah {name} berhasil didaftarkan!")
                else:
                    messagebox.showerror("Gagal", "Registrasi wajah gagal!")
            else:
                messagebox.showwarning("Peringatan", "Nama tidak boleh kosong!")
        
        tk.Button(dialog, text="Registrasi", command=register, 
                 bg="#4CAF50", fg="white", width=15).pack(pady=10)
    
    def start_attendance(self):
        self.root.iconify()
        self.attendance_system.run_attendance()
        self.root.deiconify()
    
    def view_attendance(self):
        if not os.path.exists(self.attendance_system.attendance_file):
            messagebox.showinfo("Info", "Belum ada data absensi")
            return
        
        view_window = tk.Toplevel(self.root)
        view_window.title("Data Absensi")
        view_window.geometry("600x400")
        
        tree = ttk.Treeview(view_window, columns=("Nama", "Tanggal", "Waktu"), show="headings")
        tree.heading("Nama", text="Nama")
        tree.heading("Tanggal", text="Tanggal")
        tree.heading("Waktu", text="Waktu")
        
        scrollbar = ttk.Scrollbar(view_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        with open(self.attendance_system.attendance_file, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 3:
                    tree.insert("", "end", values=row)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceGUI(root)
    root.mainloop()