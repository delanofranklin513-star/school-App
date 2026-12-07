import tkinter as tk
from tkinter import messagebox
import datetime
#=================================================
#   CONFIGURE DEFAULT DATA
#=================================================

#1. default passward for each subject
PASSWORDS = {
    "chemistry": "chem123",
    "biology": "bio123", 
    "physics": "physics"
}

#2. Template of five student names that will show on the screen
DEFAULT_STUDENTS = ["Ngono Marie", "Eto'o Samuel", "Biya Jean", "Abena Grace", "Mballa Paul"]

#================================================
#    MAIN APP CLASS
#================================================

class ReportApp:
    def __init__(self, root):
        self.root = root #the root is the main window of the app
        self.root.title("School Report Card System - PC Version")
        self.root.geometry("2000x1000")
        self.root.configure(bg="#f0f4f8")
        self.current_subject = None

        #start with subject selection screen
        self.show_subject_screen()

     #clear everything from windows to show new screen
    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()
#===============================================
#   SCREEN 1: CHOOSE SUBJECT
#===============================================

    def show_subject_screen(self):
        self.clear()
        tk.Label(self.root, text="SCHOOL REPORT CARD SYSTEM", font=("Arial", 18, "bold"), bg="#f0f4f8", fg="#0a3d62").pack(pady=20)
        tk.Label(self.root, text="Choose Subject:", font=("Arial", 12), bg="#f0f4f8").pack()

        for subj in ["chemistry", "biology", "physics"]:
            btn = tk.Button(self.root, text=subj.upper(), font=("Arial", 13, "bold"), width=20, pady=10,
                            bg="#0a3d62", fg="white",
                            command=lambda s=subj: self.show_password_screen(s))
            btn.pack(pady=8)

        tk.Label(self.root, text="Passwords: chem123 | bio123 | phy123", bg="#f0f4f8", fg="gray").pack(pady=20)
#=============================================
#    SCREEN 2: ENTER PASSWARD
#=============================================
    def show_password_screen(self, subject):
        self.clear()
        self.current_subject = subject
        tk.Label(self.root, text=f"Subject: {subject.upper()}", font=("Arial", 16, "bold"), bg="#f0f4f8").pack(pady=20)
        tk.Label(self.root, text=f"Enter Password for {subject}", bg="#f0f4f8").pack()

        pwd_entry = tk.Entry(self.root, show="*", font=("Arial", 12), width=25, justify="center")
        pwd_entry.pack(pady=10)

        msg = tk.Label(self.root, text=f"Hint: {PASSWORDS[subject]}", bg="#f0f4f8", fg="green")
        msg.pack()

        def check():
            if pwd_entry.get() == PASSWORDS[subject]:
                self.show_marks_screen()
            else:
                msg.config(text="WRONG PASSWORD! Try again", fg="red")

        tk.Button(self.root, text="OPEN TEMPLATE", bg="#00b894", fg="white", font=("Arial", 11, "bold"),
                  command=check, width=20).pack(pady=15)
        tk.Button(self.root, text="BACK", command=self.show_subject_screen).pack()
#=============================================
#    SCREEN 3: ENTER MARKS
#=============================================
    def show_marks_screen(self):
        self.clear()
        tk.Label(self.root, text=f"{self.current_subject.upper()} - Enter Marks (1-20)", font=("Arial", 14, "bold"), bg="#f0f4f8").pack(pady=10)
        tk.Label(self.root, text="0 and negative marks are NOT allowed", bg="#f0f4f8", fg="red").pack()

        form = tk.Frame(self.root, bg="#f0f4f8")
        form.pack(pady=10)

        self.entries = []
        tk.Label(form, text="Student Name", font=("Arial", 10, "bold"), bg="#f0f4f8").grid(row=0, column=0, padx=20)
        tk.Label(form, text="Mark /20", font=("Arial", 10, "bold"), bg="#f0f4f8").grid(row=0, column=1)

        for i, name in enumerate(DEFAULT_STUDENTS):
            name_e = tk.Entry(form, font=("Arial", 11), width=25)
            name_e.insert(0, name)
            name_e.grid(row=i+1, column=0, pady=5, padx=10)
            
            mark_e = tk.Entry(form, font=("Arial", 11), width=10, justify="center")
            mark_e.grid(row=i+1, column=1, pady=5)
            self.entries.append((name_e, mark_e))

        status = tk.Label(self.root, text="", bg="#f0f4f8", fg="red")
        status.pack()

        def create_cards():
            students_data = []
            for name_e, mark_e in self.entries:
                name = name_e.get().strip()
                if not name:
                    status.config(text="Name cannot be empty")
                    return
                try:
                    mark = float(mark_e.get())
                except:
                    status.config(text=f"Enter valid number for {name}")
                    return
                # YOUR RULE: reject 0 and negative
                if mark <= 0:
                    status.config(text=f"ERROR: Mark for {name} cannot be 0 or negative!")
                    return
                if mark > 20:
                    status.config(text=f"ERROR: Mark cannot be > 20 for {name}")
                    return
                students_data.append((name, mark))
            
            self.show_report_screen(students_data)

        tk.Button(self.root, text="CREATE REPORT CARDS", bg="#0984e3", fg="white", font=("Arial", 12, "bold"),
                  width=25, pady=8, command=create_cards).pack(pady=15)
        tk.Button(self.root, text="BACK", command=lambda: self.show_password_screen(self.current_subject)).pack()
#============================================
#   SCREEN 4: SHOW FINAL REPORT CARD
#===========================================
    def show_report_screen(self, data):
        self.clear()
        tk.Label(self.root, text=f"REPORT CARDS - {self.current_subject.upper()}", font=("Arial", 14, "bold"), bg="#f0f4f8").pack(pady=10)
        
        text_box = tk.Text(self.root, height=20, width=70, font=("Consolas", 10))
        text_box.pack(pady=10, padx=20)

        report_text = ""
        for name, mark in data:
            if mark >= 16: grade = "A - Excellent"
            elif mark >= 14: grade = "B - Very Good"
            elif mark >= 12: grade = "C - Good"
            elif mark >= 10: grade = "D - Pass"
            else: grade = "F - Fail"

            report_text += f"----------------------------------------\n"
            report_text += f"Student: {name}\n"
            report_text += f"Subject: {self.current_subject.upper()}\n"
            report_text += f"Mark: {mark}/20 | Grade: {grade}\n"
            report_text += f"Date: {datetime.datetime.now().strftime('%d/%m/%Y')}\n"
            report_text += f"----------------------------------------\n\n"

        text_box.insert("1.0", report_text)

        def save_txt():
            filename = f"Report_{self.current_subject}.txt"
            with open(filename, "w") as f:
                f.write(report_text)
            messagebox.showinfo("Saved", f"Saved as {filename} in same folder!")

        btn_frame = tk.Frame(self.root, bg="#f0f4f8")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="SAVE AS TXT FILE", bg="#00b894", fg="white", font=("Arial", 10, "bold"), command=save_txt).pack(side="left", padx=10)
        tk.Button(btn_frame, text="NEW ENTRY", bg="#d63031", fg="white", command=self.show_subject_screen).pack(side="left", padx=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = ReportApp(root)
    root.mainloop()
