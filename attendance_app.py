import tkinter as tk
from tkinter import messagebox, simpledialog
import cv2
import face_recognition
import os
import csv
from datetime import datetime
import pyttsx3
import numpy as np
import threading
from PIL import Image, ImageTk

USERNAME = "admin"
PASSWORD = "1234"

# ================= VOICE =================
def speak(name):
    def run():
        try:
            engine = pyttsx3.init()
            engine.say(f"{name}, your attendance has been marked")
            engine.runAndWait()
        except:
            pass
    threading.Thread(target=run).start()

# ================= LOGIN =================
def login():
    if username_entry.get() == USERNAME and password_entry.get() == PASSWORD:
        login_window.destroy()
        main_menu()
    else:
        messagebox.showerror("Error", "Invalid Login")

# ================= REGISTER =================
def register_student():
    student_id = simpledialog.askstring("Student ID", "Enter Student ID")
    name = simpledialog.askstring("Student Name", "Enter Student Name")

    if not student_id or not name:
        return

    folder = f"images/{student_id}_{name}"
    os.makedirs(folder, exist_ok=True)

    cap = cv2.VideoCapture(0)
    count = 0

    messagebox.showinfo("Info", "Capturing 30 images")

    while count < 30:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("Register Student", frame)
        cv2.imwrite(f"{folder}/img{count}.jpg", frame)
        count += 1
        cv2.waitKey(200)

    cap.release()
    cv2.destroyAllWindows()

    messagebox.showinfo("Done", "Student Registered Successfully")

# ================= ATTENDANCE =================
def start_attendance():

    if not os.path.exists("images"):
        messagebox.showerror("Error", "No students registered")
        return

    known_encodings = []
    known_names = []
    known_ids = []

    for folder in os.listdir("images"):

        path = os.path.join("images", folder)

        if os.path.isdir(path):

            parts = folder.split("_")

            if len(parts) != 2:
                continue

            student_id, name = parts

            for img in os.listdir(path):

                img_path = os.path.join(path, img)
                image = cv2.imread(img_path)

                if image is None:
                    continue

                rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                enc = face_recognition.face_encodings(rgb)

                if len(enc) > 0:
                    known_encodings.append(enc[0])
                    known_names.append(name)
                    known_ids.append(student_id)

    attendance = {}
    cap = cv2.VideoCapture(0)

    while True:

        ret, frame = cap.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        for (top, right, bottom, left), face_encoding in zip(locations, encodings):

            name = "Unknown"
            student_id = ""
            color = (0, 0, 255)

            if len(known_encodings) > 0:

                matches = face_recognition.compare_faces(
                    known_encodings,
                    face_encoding,
                    tolerance=0.55
                )

                distances = face_recognition.face_distance(
                    known_encodings,
                    face_encoding
                )

                best_index = np.argmin(distances)

                if matches[best_index] and distances[best_index] < 0.55:

                    name = known_names[best_index]
                    student_id = known_ids[best_index]
                    color = (0, 255, 0)

                    key = f"{student_id}_{name}"

                    if key not in attendance:

                        current_time = datetime.now().strftime("%H-%M-%S")
                        attendance[key] = current_time

                        speak(name)

                        os.makedirs("attendance_photos", exist_ok=True)
                        photo_name = f"attendance_photos/{name}_{current_time}.jpg"
                        cv2.imwrite(photo_name, frame)

            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            cv2.putText(frame, name, (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9, color, 2)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    # ================= CSV SAVE =================
    today = datetime.now().strftime("%d-%m-%Y")

    all_students = []

    for folder in os.listdir("images"):
        parts = folder.split("_")
        if len(parts) == 2:
            student_id, name = parts
            all_students.append((student_id, name))

    with open("attendance.csv", "a", newline="") as f:

        writer = csv.writer(f)

        if os.stat("attendance.csv").st_size == 0:
            writer.writerow(["ID", "Name", "Date", "Time", "Status"])

        for student_id, name in all_students:

            key = f"{student_id}_{name}"

            if key in attendance:
                writer.writerow([
                    student_id,
                    name,
                    today,
                    attendance[key],
                    "Present"
                ])
            else:
                writer.writerow([
                    student_id,
                    name,
                    today,
                    "-",
                    "Absent"
                ])

    messagebox.showinfo("Done", "Attendance Saved Successfully")

# ================= MAIN MENU =================
def main_menu():

    menu = tk.Tk()
    menu.title("Face Attendance System")
    menu.state("zoomed")

    if os.path.exists("bg_main.jpg"):
        bg = Image.open("bg_main.jpg")
        bg = bg.resize((menu.winfo_screenwidth(),
                        menu.winfo_screenheight()))
        bg_img = ImageTk.PhotoImage(bg)

        bg_label = tk.Label(menu, image=bg_img)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        bg_label.image = bg_img
        bg_label.lower()

    def exit_app():
        os._exit(0)

    tk.Label(menu,
             text="FACE ATTENDANCE SYSTEM",
             font=("Arial", 40, "bold"),
             bg="black",
             fg="white").pack(pady=60)

    tk.Button(menu,
              text="Start Attendance",
              font=("Arial", 20),
              width=20,
              bg="#4CAF50",
              fg="white",
              command=start_attendance).pack(pady=20)

    tk.Button(menu,
              text="Register Student",
              font=("Arial", 20),
              width=20,
              bg="#2196F3",
              fg="white",
              command=register_student).pack(pady=20)

    tk.Button(menu,
              text="Exit",
              font=("Arial", 14, "bold"),
              bg="red",
              fg="white",
              command=exit_app).place(relx=0.95, rely=0.02, anchor="ne")

    menu.mainloop()

# ================= LOGIN WINDOW =================
login_window = tk.Tk()
login_window.title("Login")
login_window.state("zoomed")

if os.path.exists("bg.jpg"):
    bg = Image.open("bg.jpg")
    bg = bg.resize((login_window.winfo_screenwidth(),
                    login_window.winfo_screenheight()))
    bg_img = ImageTk.PhotoImage(bg)

    bg_label = tk.Label(login_window, image=bg_img)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    bg_label.lower()

frame = tk.Frame(login_window, bg="white", bd=5)
frame.place(relx=0.5, rely=0.5, anchor="center")

tk.Label(frame, text="Login",
         font=("Arial", 24, "bold"),
         bg="white").pack(pady=20)

tk.Label(frame, text="Username", bg="white").pack()
username_entry = tk.Entry(frame, font=("Arial", 14))
username_entry.pack(pady=10)

tk.Label(frame, text="Password", bg="white").pack()
password_entry = tk.Entry(frame, show="*", font=("Arial", 14))
password_entry.pack(pady=10)

tk.Button(frame, text="Login",
          font=("Arial", 16, "bold"),
          bg="#4CAF50",
          fg="white",
          width=15,
          height=2,
          command=login).pack(pady=20)

username_entry.focus()

login_window.mainloop()