import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


# =====================================
# 1. DATABASE CONNECTION
# =====================================
connection = sqlite3.connect("students.db") #create a storage db in the hard drive
cursor = connection.cursor()


# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    course TEXT NOT NULL,
    phone TEXT
)
""")

connection.commit()


# =====================================
# 2. MAIN WINDOW
# =====================================

root = tk.Tk()

root.title("Student Management System")
root.geometry("900x600")
root.configure(bg="#e8eef5")


# =====================================
# 3. FUNCTIONS
# =====================================

# Add student
def add_student():

    name = name_entry.get()
    age = age_entry.get()
    gender = gender_combo.get()
    course = course_entry.get()
    phone = phone_entry.get()

    if not name or not age or not gender or not course:
        messagebox.showerror("Error", "Please fill in all required fields")
        return

    try:
        age = int(age)

        cursor.execute("""
        INSERT INTO students (name, age, gender, course, phone)
        VALUES (?, ?, ?, ?, ?)
        """, (name, age, gender, course, phone))

        connection.commit()

        messagebox.showinfo("Success", "Student added successfully!")

        clear_fields()
        display_students()

    except ValueError:
        messagebox.showerror("Error", "Age must be a number")


# Display students
def display_students():

    for item in student_table.get_children():
        student_table.delete(item)

    cursor.execute("SELECT * FROM students")

    records = cursor.fetchall()

    for record in records:
        student_table.insert("", tk.END, values=record)


# Clear input fields
def clear_fields():

    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    gender_combo.set("")
    course_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)


# Search student
def search_student():

    search = search_entry.get()

    for item in student_table.get_children():
        student_table.delete(item)

    cursor.execute("""
    SELECT * FROM students
    WHERE name LIKE ? OR course LIKE ?
    """, ('%' + search + '%', '%' + search + '%'))

    records = cursor.fetchall()

    for record in records:
        student_table.insert("", tk.END, values=record)


# Select student
def select_student(event):

    selected = student_table.focus()

    if selected:

        data = student_table.item(selected, "values")

        clear_fields()

        name_entry.insert(0, data[1])
        age_entry.insert(0, data[2])
        gender_combo.set(data[3])
        course_entry.insert(0, data[4])
        phone_entry.insert(0, data[5])


# Update student
def update_student():

    selected = student_table.focus()

    if not selected:
        messagebox.showerror("Error", "Select a student first")
        return

    data = student_table.item(selected, "values")

    student_id = data[0]

    name = name_entry.get()
    age = age_entry.get()
    gender = gender_combo.get()
    course = course_entry.get()
    phone = phone_entry.get()

    if not name or not age or not gender or not course:
        messagebox.showerror("Error", "Complete all required fields")
        return

    try:
        age = int(age)

        cursor.execute("""
        UPDATE students
        SET name=?, age=?, gender=?, course=?, phone=?
        WHERE id=?
        """, (name, age, gender, course, phone, student_id))

        connection.commit()

        messagebox.showinfo("Success", "Student updated successfully")

        clear_fields()
        display_students()

    except ValueError:
        messagebox.showerror("Error", "Age must be a number")


# Delete student
def delete_student():

    selected = student_table.focus()

    if not selected:
        messagebox.showerror("Error", "Select a student first")
        return

    data = student_table.item(selected, "values")

    student_id = data[0]

    confirm = messagebox.askyesno(
        "Confirm",
        "Are you sure you want to delete this student?"
    )

    if confirm:

        cursor.execute(
            "DELETE FROM students WHERE id=?",
            (student_id,)
        )

        connection.commit()

        messagebox.showinfo("Success", "Student deleted successfully")

        clear_fields()
        display_students()


# =====================================
# 4. APPLICATION TITLE
# =====================================

title = tk.Label(
    root,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#e8eef5",
    fg="#163a63"
)

title.pack(pady=15)


# =====================================
# 5. INPUT FRAME
# =====================================

input_frame = tk.LabelFrame(
    root,
    text="Student Information",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=15,
    bg="#e8eef5"
)

input_frame.pack(fill="x", padx=20)


# Student Name
tk.Label(input_frame, text="Full Name:", bg="#e8eef5").grid(
    row=0, column=0, padx=10, pady=8, sticky="w"
)

name_entry = tk.Entry(input_frame, width=30)
name_entry.grid(row=0, column=1, padx=10)


# Age
tk.Label(input_frame, text="Age:", bg="#e8eef5").grid(
    row=0, column=2, padx=10, pady=8, sticky="w"
)

age_entry = tk.Entry(input_frame, width=25)
age_entry.grid(row=0, column=3, padx=10)


# Gender
tk.Label(input_frame, text="Gender:", bg="#e8eef5").grid(
    row=1, column=0, padx=10, pady=8, sticky="w"
)

gender_combo = ttk.Combobox(
    input_frame,
    values=["Male", "Female"],
    state="readonly",
    width=27
)

gender_combo.grid(row=1, column=1, padx=10)


# Course
tk.Label(input_frame, text="Course:", bg="#e8eef5").grid(
    row=1, column=2, padx=10, pady=8, sticky="w"
)

course_entry = tk.Entry(input_frame, width=25)
course_entry.grid(row=1, column=3, padx=10)


# Phone
tk.Label(input_frame, text="Phone:", bg="#e8eef5").grid(
    row=2, column=0, padx=10, pady=8, sticky="w"
)

phone_entry = tk.Entry(input_frame, width=30)
phone_entry.grid(row=2, column=1, padx=10)


# =====================================
# 6. BUTTON FRAME
# =====================================

button_frame = tk.Frame(root, bg="#e8eef5")
button_frame.pack(pady=15)


tk.Button(
    button_frame,
    text="Add Student",
    width=15,
    bg="#16803c",
    fg="white",
    command=add_student
).grid(row=0, column=0, padx=5)


tk.Button(
    button_frame,
    text="Update Student",
    width=15,
    bg="#1769aa",
    fg="white",
    command=update_student
).grid(row=0, column=1, padx=5)


tk.Button(
    button_frame,
    text="Delete Student",
    width=15,
    bg="#c62828",
    fg="white",
    command=delete_student
).grid(row=0, column=2, padx=5)


tk.Button(
    button_frame,
    text="Clear Fields",
    width=15,
    command=clear_fields
).grid(row=0, column=3, padx=5)


# =====================================
# 7. SEARCH FRAME
# =====================================

search_frame = tk.Frame(root, bg="#e8eef5")
search_frame.pack(pady=10)


tk.Label(
    search_frame,
    text="Search Student:",
    bg="#e8eef5",
    font=("Arial", 11)
).pack(side="left", padx=5)


search_entry = tk.Entry(search_frame, width=35)
search_entry.pack(side="left", padx=5)


tk.Button(
    search_frame,
    text="Search",
    command=search_student
).pack(side="left", padx=5)


tk.Button(
    search_frame,
    text="Show All",
    command=display_students
).pack(side="left", padx=5)


# =====================================
# 8. STUDENT TABLE
# =====================================

table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)


columns = (
    "ID",
    "Name",
    "Age",
    "Gender",
    "Course",
    "Phone"
)


student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)


for column in columns:

    student_table.heading(column, text=column)

    student_table.column(
        column,
        width=120,
        anchor="center"
    )


student_table.pack(fill="both", expand=True)


# Select a student by clicking a row
student_table.bind(
    "<ButtonRelease-1>",
    select_student
)


# =====================================
# 9. LOAD EXISTING RECORDS
# =====================================

display_students()


# =====================================
# 10. RUN APPLICATION
# =====================================

def close_application():

    connection.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)

root.mainloop()