import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os


# =====================================================
# 1. DATABASE CONNECTION
# =====================================================

conn = sqlite3.connect("school.db")
cursor = conn.cursor()


# =====================================================
# 2. PASSWORD HASHING
# =====================================================

def hash_password(password):

    salt = os.urandom(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    )

    return salt.hex() + ":" + hashed.hex()


def verify_password(password, stored):

    try:

        salt_hex, hash_hex = stored.split(":")

        salt = bytes.fromhex(salt_hex)

        hashed = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            200000
        )

        return hashed.hex() == hash_hex

    except ValueError:
        return False


# =====================================================
# 3. CREATE DATABASE TABLES
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password TEXT
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    student_class TEXT NOT NULL
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT UNIQUE NOT NULL,
    teacher_id INTEGER,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    mark REAL NOT NULL,

    UNIQUE(student_id, subject_id),

    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
)
""")

conn.commit()


# Create default administrator if one doesn't exist

cursor.execute("SELECT * FROM admin")

if cursor.fetchone() is None:

    cursor.execute(
        "INSERT INTO admin (username, password) VALUES (?, ?)",
        ("admin", hash_password("admin123"))
    )

    conn.commit()


# =====================================================
# 4. MAIN WINDOW
# =====================================================

root = tk.Tk()

root.title("School Management System")

root.geometry("1050x650")

root.configure(bg="#eaf0f6")


# =====================================================
# 5. GENERAL FUNCTIONS
# =====================================================

def clear_window():

    for widget in root.winfo_children():
        widget.destroy()


def create_title(parent, text):

    tk.Label(
        parent,
        text=text,
        font=("Arial", 20, "bold"),
        bg="#eaf0f6",
        fg="#163a63"
    ).pack(pady=15)


def create_table(parent, columns):

    frame = tk.Frame(parent)

    frame.pack(fill="both", expand=True, padx=15, pady=10)

    table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings"
    )

    for column in columns:

        table.heading(column, text=column)

        table.column(
            column,
            width=140,
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)

    scrollbar.pack(side="right", fill="y")

    return table


def create_button(parent, text, command):

    return tk.Button(
        parent,
        text=text,
        command=command,
        width=16,
        bg="#1769aa",
        fg="white",
        font=("Arial", 10, "bold"),
        padx=5,
        pady=5
    )


# =====================================================
# 6. LOGIN SYSTEM
# =====================================================

def login():

    username = username_entry.get().strip()

    password = password_entry.get()

    if not username or not password:

        messagebox.showerror(
            "Error",
            "Enter your username and password"
        )

        return

    # Check administrator

    cursor.execute(
        "SELECT password FROM admin WHERE username=?",
        (username,)
    )

    admin = cursor.fetchone()

    if admin and verify_password(password, admin[0]):

        admin_dashboard()

        return

    # Check teacher

    cursor.execute(
        "SELECT id, name, password FROM teachers WHERE username=?",
        (username,)
    )

    teacher = cursor.fetchone()

    if teacher and verify_password(password, teacher[2]):

        teacher_dashboard(teacher[0], teacher[1])

        return

    messagebox.showerror(
        "Login Failed",
        "Invalid username or password"
    )


# =====================================================
# 7. LOGIN PAGE
# =====================================================

def login_page():

    clear_window()

    create_title(root, "SCHOOL MANAGEMENT SYSTEM")

    frame = tk.Frame(
        root,
        bg="white",
        padx=40,
        pady=30
    )

    frame.place(
        relx=0.5,
        rely=0.5,
        anchor="center"
    )

    tk.Label(
        frame,
        text="LOGIN",
        font=("Arial", 18, "bold"),
        bg="white"
    ).pack(pady=15)

    tk.Label(
        frame,
        text="Username",
        bg="white"
    ).pack()

    global username_entry

    username_entry = tk.Entry(frame, width=30)

    username_entry.pack(pady=8)

    tk.Label(
        frame,
        text="Password",
        bg="white"
    ).pack()

    global password_entry

    password_entry = tk.Entry(
        frame,
        width=30,
        show="*"
    )

    password_entry.pack(pady=8)

    tk.Button(
        frame,
        text="LOGIN",
        command=login,
        width=20,
        bg="#1769aa",
        fg="white"
    ).pack(pady=15)

    password_entry.bind(
        "<Return>",
        lambda event: login()
    )


# =====================================================
# 8. ADMIN DASHBOARD
# =====================================================

def admin_dashboard():

    clear_window()

    create_title(root, "ADMINISTRATOR DASHBOARD")

    notebook = ttk.Notebook(root)

    notebook.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    students_tab = tk.Frame(notebook, bg="#eaf0f6")

    teachers_tab = tk.Frame(notebook, bg="#eaf0f6")

    subjects_tab = tk.Frame(notebook, bg="#eaf0f6")

    marks_tab = tk.Frame(notebook, bg="#eaf0f6")

    notebook.add(students_tab, text="Students")

    notebook.add(teachers_tab, text="Teachers")

    notebook.add(subjects_tab, text="Subjects")

    notebook.add(marks_tab, text="Marks")

    # Build the different sections

    student_management(students_tab)

    teacher_management(teachers_tab)

    subject_management(subjects_tab)

    admin_marks_management(marks_tab)

    tk.Button(
        root,
        text="LOGOUT",
        command=login_page,
        bg="#c62828",
        fg="white"
    ).pack(pady=8)


# =====================================================
# 9. STUDENT MANAGEMENT
# =====================================================

def student_management(parent):

    global student_table

    form = tk.Frame(parent, bg="#eaf0f6")

    form.pack(pady=15)

    tk.Label(
        form,
        text="Student Name",
        bg="#eaf0f6"
    ).grid(row=0, column=0)

    name = tk.Entry(form, width=25)

    name.grid(row=0, column=1, padx=5)

    tk.Label(
        form,
        text="Age",
        bg="#eaf0f6"
    ).grid(row=0, column=2)

    age = tk.Entry(form, width=10)

    age.grid(row=0, column=3, padx=5)

    tk.Label(
        form,
        text="Class",
        bg="#eaf0f6"
    ).grid(row=0, column=4)

    student_class = tk.Entry(form, width=15)

    student_class.grid(row=0, column=5, padx=5)

    def refresh():

        for item in student_table.get_children():
            student_table.delete(item)

        cursor.execute("SELECT * FROM students")

        for row in cursor.fetchall():
            student_table.insert("", tk.END, values=row)

    def add_student():

        try:

            student_age = int(age.get())

            if not name.get().strip() or not student_class.get().strip():
                raise ValueError

            cursor.execute("""
            INSERT INTO students (name, age, student_class)
            VALUES (?, ?, ?)
            """, (
                name.get().strip(),
                student_age,
                student_class.get().strip()
            ))

            conn.commit()

            messagebox.showinfo("Success", "Student registered")

            name.delete(0, tk.END)

            age.delete(0, tk.END)

            student_class.delete(0, tk.END)

            refresh()

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter valid student details"
            )

        except sqlite3.IntegrityError:

            messagebox.showerror("Error", "Could not register student")

    def delete_student():

        selected = student_table.selection()

        if not selected:
            messagebox.showerror("Error", "Select a student")
            return

        data = student_table.item(selected[0])["values"]

        confirm = messagebox.askyesno(
            "Confirm",
            "Delete this student and their marks?"
        )

        if confirm:

            cursor.execute(
                "DELETE FROM marks WHERE student_id=?",
                (data[0],)
            )

            cursor.execute(
                "DELETE FROM students WHERE id=?",
                (data[0],)
            )

            conn.commit()

            refresh()

    create_button(
        form,
        "Add Student",
        add_student
    ).grid(row=1, column=1, pady=10)

    create_button(
        form,
        "Delete Student",
        delete_student
    ).grid(row=1, column=3, pady=10)

    student_table = create_table(
        parent,
        ("ID", "Name", "Age", "Class")
    )

    refresh()


# =====================================================
# 10. TEACHER MANAGEMENT
# =====================================================

def teacher_management(parent):

    global teacher_table

    form = tk.Frame(parent, bg="#eaf0f6")

    form.pack(pady=15)

    tk.Label(form, text="Teacher Name", bg="#eaf0f6").grid(
        row=0, column=0
    )

    name = tk.Entry(form, width=20)

    name.grid(row=0, column=1, padx=5)

    tk.Label(form, text="Username", bg="#eaf0f6").grid(
        row=0, column=2
    )

    username = tk.Entry(form, width=20)

    username.grid(row=0, column=3, padx=5)

    tk.Label(form, text="Password", bg="#eaf0f6").grid(
        row=0, column=4
    )

    password = tk.Entry(form, width=20, show="*")

    password.grid(row=0, column=5, padx=5)

    def refresh():

        for item in teacher_table.get_children():
            teacher_table.delete(item)

        cursor.execute(
            "SELECT id, name, username FROM teachers"
        )

        for row in cursor.fetchall():
            teacher_table.insert("", tk.END, values=row)

    def add_teacher():

        if not name.get().strip() or not username.get().strip() or not password.get():
            messagebox.showerror("Error", "Complete all fields")
            return

        try:

            cursor.execute("""
            INSERT INTO teachers (name, username, password)
            VALUES (?, ?, ?)
            """, (
                name.get().strip(),
                username.get().strip(),
                hash_password(password.get())
            ))

            conn.commit()

            messagebox.showinfo("Success", "Teacher registered")

            name.delete(0, tk.END)

            username.delete(0, tk.END)

            password.delete(0, tk.END)

            refresh()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Error",
                "Username already exists"
            )

    def delete_teacher():

        selected = teacher_table.selection()

        if not selected:
            messagebox.showerror("Error", "Select a teacher")
            return

        data = teacher_table.item(selected[0])["values"]

        confirm = messagebox.askyesno(
            "Confirm",
            "Delete this teacher and their subject assignments?"
        )

        if confirm:

            cursor.execute("""
            UPDATE subjects
            SET teacher_id=NULL
            WHERE teacher_id=?
            """, (data[0],))

            cursor.execute(
                "DELETE FROM teachers WHERE id=?",
                (data[0],)
            )

            conn.commit()

            refresh()

    create_button(
        form,
        "Register Teacher",
        add_teacher
    ).grid(row=1, column=2, pady=10)

    create_button(
        form,
        "Delete Teacher",
        delete_teacher
    ).grid(row=1, column=4, pady=10)

    teacher_table = create_table(
        parent,
        ("ID", "Teacher Name", "Username")
    )

    refresh()


# =====================================================
# 11. SUBJECT MANAGEMENT
# =====================================================

def subject_management(parent):

    global subject_table

    form = tk.Frame(parent, bg="#eaf0f6")

    form.pack(pady=15)

    tk.Label(
        form,
        text="Subject Name",
        bg="#eaf0f6"
    ).grid(row=0, column=0)

    subject_name = tk.Entry(form, width=25)

    subject_name.grid(row=0, column=1, padx=5)

    tk.Label(
        form,
        text="Assign Teacher",
        bg="#eaf0f6"
    ).grid(row=0, column=2)

    teacher_combo = ttk.Combobox(
        form,
        width=25,
        state="readonly"
    )

    teacher_combo.grid(row=0, column=3, padx=5)

    teacher_ids = {}

    def load_teachers():

        cursor.execute(
            "SELECT id, name FROM teachers"
        )

        teachers = cursor.fetchall()

        teacher_ids.clear()

        teacher_combo["values"] = [
            f"{teacher[1]} (ID: {teacher[0]})"
            for teacher in teachers
        ]

        for teacher in teachers:

            teacher_ids[
                f"{teacher[1]} (ID: {teacher[0]})"
            ] = teacher[0]

    def refresh():

        for item in subject_table.get_children():
            subject_table.delete(item)

        cursor.execute("""
        SELECT subjects.id,
               subjects.subject_name,
               teachers.name

        FROM subjects

        LEFT JOIN teachers
        ON subjects.teacher_id = teachers.id
        """)

        for row in cursor.fetchall():

            subject_table.insert(
                "",
                tk.END,
                values=(row[0], row[1], row[2] or "Not Assigned")
            )

    def add_subject():

        subject = subject_name.get().strip()

        if not subject:
            messagebox.showerror("Error", "Enter subject name")
            return

        teacher = teacher_ids.get(teacher_combo.get())

        try:

            cursor.execute("""
            INSERT INTO subjects (subject_name, teacher_id)
            VALUES (?, ?)
            """, (subject, teacher))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Subject registered successfully"
            )

            subject_name.delete(0, tk.END)

            refresh()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Error",
                "Subject already exists"
            )

    def delete_subject():

        selected = subject_table.selection()

        if not selected:
            messagebox.showerror("Error", "Select a subject")
            return

        data = subject_table.item(selected[0])["values"]

        confirm = messagebox.askyesno(
            "Confirm",
            "Delete this subject and its marks?"
        )

        if confirm:

            cursor.execute(
                "DELETE FROM marks WHERE subject_id=?",
                (data[0],)
            )

            cursor.execute(
                "DELETE FROM subjects WHERE id=?",
                (data[0],)
            )

            conn.commit()

            refresh()

    create_button(
        form,
        "Add Subject",
        add_subject
    ).grid(row=1, column=1, pady=10)

    create_button(
        form,
        "Refresh Teachers",
        load_teachers
    ).grid(row=1, column=3, pady=10)

    create_button(
        form,
        "Delete Subject",
        delete_subject
    ).grid(row=2, column=1, pady=5)

    subject_table = create_table(
        parent,
        ("ID", "Subject", "Assigned Teacher")
    )

    load_teachers()

    refresh()


# =====================================================
# 12. TEACHER MARKS ENTRY
# =====================================================

def teacher_dashboard(teacher_id, teacher_name):

    clear_window()

    create_title(
        root,
        f"TEACHER DASHBOARD - {teacher_name}"
    )

    tk.Label(
        root,
        text="Select your assigned subject",
        font=("Arial", 12),
        bg="#eaf0f6"
    ).pack(pady=10)

    subject_combo = ttk.Combobox(
        root,
        width=40,
        state="readonly"
    )

    subject_combo.pack(pady=5)

    subject_ids = {}

    def load_subjects():

        cursor.execute("""
        SELECT id, subject_name
        FROM subjects
        WHERE teacher_id=?
        """, (teacher_id,))

        subjects = cursor.fetchall()

        subject_ids.clear()

        subject_combo["values"] = [
            subject[1] for subject in subjects
        ]

        for subject in subjects:
            subject_ids[subject[1]] = subject[0]

        if subjects:
            subject_combo.current(0)
            load_students()

        else:
            messagebox.showinfo(
                "Information",
                "No subjects have been assigned to you yet."
            )

    # Student marks table

    table = create_table(
        root,
        ("Student ID", "Student Name", "Class", "Mark")
    )

    def load_students():

        for item in table.get_children():
            table.delete(item)

        subject_id = subject_ids.get(subject_combo.get())

        if subject_id is None:
            return

        cursor.execute("""
        SELECT students.id,
               students.name,
               students.student_class,
               marks.mark

        FROM students

        LEFT JOIN marks
        ON students.id = marks.student_id
        AND marks.subject_id=?

        ORDER BY students.name
        """, (subject_id,))

        for row in cursor.fetchall():

            table.insert(
                "",
                tk.END,
                values=(
                    row[0],
                    row[1],
                    row[2],
                    "" if row[3] is None else row[3]
                )
            )

    subject_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: load_students()
    )

    # Mark entry section

    entry_frame = tk.Frame(root, bg="#eaf0f6")

    entry_frame.pack(pady=15)

    tk.Label(
        entry_frame,
        text="Enter Mark (0 - 100):",
        bg="#eaf0f6"
    ).grid(row=0, column=0, padx=5)

    mark_entry = tk.Entry(entry_frame, width=15)

    mark_entry.grid(row=0, column=1, padx=5)

    selected_student = {"id": None}

    def select_row(event):

        selected = table.selection()

        if not selected:
            return

        data = table.item(selected[0])["values"]

        selected_student["id"] = data[0]

        mark_entry.delete(0, tk.END)

        mark_entry.insert(0, data[3])

    table.bind(
        "<<TreeviewSelect>>",
        select_row
    )

    def save_mark():

        student_id = selected_student["id"]

        subject_id = subject_ids.get(subject_combo.get())

        if student_id is None or subject_id is None:

            messagebox.showerror(
                "Error",
                "Select a student and subject"
            )

            return

        try:

            mark = float(mark_entry.get())

            if not 0 <= mark <= 100:
                raise ValueError

            # Verify teacher assignment again

            cursor.execute("""
            SELECT id FROM subjects
            WHERE id=? AND teacher_id=?
            """, (subject_id, teacher_id))

            if cursor.fetchone() is None:

                messagebox.showerror(
                    "Access Denied",
                    "You are not assigned to this subject"
                )

                return

            # Insert or update marks

            cursor.execute("""
            INSERT INTO marks (student_id, subject_id, mark)

            VALUES (?, ?, ?)

            ON CONFLICT(student_id, subject_id)

            DO UPDATE SET mark=excluded.mark
            """, (student_id, subject_id, mark))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Student mark saved successfully"
            )

            mark_entry.delete(0, tk.END)

            selected_student["id"] = None

            load_students()

        except ValueError:

            messagebox.showerror(
                "Invalid Mark",
                "Enter a valid mark between 0 and 100"
            )

    create_button(
        entry_frame,
        "Save Mark",
        save_mark
    ).grid(row=0, column=2, padx=10)

    tk.Button(
        root,
        text="LOGOUT",
        command=login_page,
        bg="#c62828",
        fg="white",
        width=15
    ).pack(pady=10)

    load_subjects()


# =====================================================
# 13. ADMIN VIEW OF ALL MARKS
# =====================================================

def admin_marks_management(parent):

    table = create_table(
        parent,
        ("Student", "Class", "Subject", "Teacher", "Mark")
    )

    def refresh():

        for item in table.get_children():
            table.delete(item)

        cursor.execute("""
        SELECT students.name,
               students.student_class,
               subjects.subject_name,
               teachers.name,
               marks.mark

        FROM marks

        JOIN students
        ON marks.student_id=students.id

        JOIN subjects
        ON marks.subject_id=subjects.id

        LEFT JOIN teachers
        ON subjects.teacher_id=teachers.id

        ORDER BY students.name
        """)

        for row in cursor.fetchall():
            table.insert("", tk.END, values=row)

    create_button(
        parent,
        "Refresh Marks",
        refresh
    ).pack(pady=10)

    refresh()


# =====================================================
# 14. START APPLICATION
# =====================================================

login_page()


def close_application():

    conn.close()

    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)

root.mainloop()