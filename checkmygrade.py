# ==============================================
# Calvin Truong
# 3/16/2026
# DATA 200
# Lab 1
# ==============================================

import csv
import os
import sys
import time
import getpass
from collections import deque

#Constants
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

LOGIN_CSV = os.path.join(DATA_DIR, 'login.csv')
STUDENTS_CSV = os.path.join(DATA_DIR, 'students.csv')
PROFESSORS_CSV = os.path.join(DATA_DIR, 'professors.csv')
GRADES_CSV = os.path.join(DATA_DIR, 'grades.csv')
COURSES_CSV = os.path.join(DATA_DIR, 'courses.csv')

CAESAR_SHIFT = 3

#Revisit to check the csv and match
LOGIN_FIELDS     = ['User_id', 'Password', 'Role']
STUDENT_FIELDS   = ['email_address', 'First_name', 'Last_name', 'Course_id', 'Grades', 'Marks']
PROFESSOR_FIELDS = ['Professor_id', 'Professor_Name', 'Rank', 'Course_id']
GRADES_FIELDS    = ['Grade_id', 'Grade', 'Marks_range']
COURSE_FIELDS    = ['Course_id', 'Course_name', 'Description', 'Credits']

GRADES_MAP = {
    'A' : (90, 100),
    'B' : (80, 89),
    'C' : (70, 79),
    'D' : (60, 69),
    'F' : (0, 59),
}


class FileManager:
    def __init__(self, filepath):
        self.filepath = filepath
        
    def read_csv(self):
        rows = []
        if not os.path.exists(self.filepath):
            return rows
        with open(self.filepath, newline='', encoding = 'utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(dict(row))
        return rows
    
    def write_csv(self, fieldnames, rows):
        with open(self.filepath, 'w', newline='', encoding = 'utf-8') as f:
            writer = csv.DictWriter(f, fieldnames = fieldnames)
            writer.writeheader()
            writer.writerows(rows)
            
    def append_row(self, fieldnames, rows):
        file_exists = os.path.exists(self.filepath)
        with open(self.filepath, 'a', newline = '', encoding = 'utf-8') as f:
            writer = csv.DictWriter(f, fieldnames = fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(rows)
            
    #kf = key field and kv = key value        
    def delete_row(self, fieldnames, kf, kv):
        rows = self.read_csv()
        new_rows = [r for r in rows if r.get(kf) != kv]
        if len(new_rows) == len(rows):
            return False
        self.write_csv(fieldnames, new_rows)
        return True
    
    def update_row(self, fieldnames, kf, kv, updated_rows):
        rows = self.read_csv()
        updated = False
        for i, row in enumerate(rows):
            if row.get(kf) == kv:
                rows[i] = updated_rows
                updated = True
                break
        if updated:
            self.write_csv(fieldnames, rows)
        return updated
    
    def find_row(self, kf, kv):
        for row in self.read_csv():
            if row.get(kf) == kv:
                return row
        return None
    
    def row_exists(self, kf, kv):
        return self.find_row(kf, kv) is not None

    
class LoginUser:
    def __init__(self, email_id, password):
        self.email_id = email_id
        self.password = password
        self._fm = FileManager(LOGIN_CSV)
        
    def encrypt_password(self, plain_text):
        encrypted = ""
        for ch in plain_text:
            if ch.isalpha():
                if ch.isupper():
                    encrypted += chr((ord(ch) - ord('A') + CAESAR_SHIFT) % 26 + ord('A'))
                else: 
                    encrypted += chr((ord(ch) - ord('a') + CAESAR_SHIFT) % 26 + ord('a'))
            else:
                encrypted += ch
        return encrypted
    
    def decrypt_password(self, plain_text):
        decrypted = ""
        for ch in plain_text:
            if ch.isalpha():
                if ch.isupper():
                    decrypted += chr((ord(ch) - ord('A') - CAESAR_SHIFT) % 26 + ord('A'))
                else: 
                    decrypted += chr((ord(ch) - ord('a') - CAESAR_SHIFT) % 26 + ord('a'))
            else:
                decrypted += ch
        return decrypted
    
    def login(self):
        row = self._fm.find_row('User_id', self.email_id)
        if row is None:
            return False, None, None
        if self.password == self.decrypt_password(row['Password']):
            return True, row['User_id'], row['Role']
        return False, None, None
    
    def logout(self):
        return "logged_out"
    
    def change_password(self):
        #Prompt for new password, encrypt and add to login.csv
        row = self._fm.find_row('User_id', self.email_id)
        if row is None: 
            print("User isn't found.")
            return False
        
        current = getpass.getpass("Enter current password: ")
        if self.decrypt_password(row['Password']) != current:
            print("Incorrect current password.")
            return False
        
        new_pass = getpass.getpass("Enter new password: ")
        confirm = getpass.getpass("Confirm new password: ")
        if new_pass != confirm:
            print("Passwords do not match. Please try again.")
            return False
        
        updated = {'User_id': self.email_id, 'Password': self.encrypt_password(new_pass), 'Role': row['Role']}
        self._fm.update_row(LOGIN_FIELDS, 'User_id', self.email_id, updated)
        print("Password update success!")
        return True
    
    #def add_login_user(self, user_id, plain_password, role):
    def add_login_user(self, user_id, password, role):
        #admin feature: create new login entry with encrypted password.
        if self._fm.row_exists('User_id', user_id):
            print(f"Login user '{user_id}' already exists.")
            return False
        row = {'User_id': user_id, 'Password': self.encrypt_password(password), 'Role': role}
        self._fm.append_row(LOGIN_FIELDS, row)
        return True
        
    def delete_login_user(self, user_id):
        #admin feature: remove login entry.
        deleted = self._fm.delete_row(LOGIN_FIELDS, 'User_id', user_id)
        if not deleted:
            print(f"Login user '{user_id}' is not found.")
        return deleted
    

class Grades:
    def __init__(self, grade_id, grade, marks_range):
        self.grade_id = grade_id
        self.grade = grade
        self.marks_range = marks_range
        self._fm = FileManager(GRADES_CSV)
        
    def get_grade_from_marks(self, marks):
        try: 
            m = float(marks)
        except:
            return 'F'
        
        if m >= 90:
            return 'A'
        elif m >= 80:
            return 'B'
        elif m >= 70:
            return 'C'
        elif m >= 60:
            return 'D'
        else:
            return 'F'
    
    def display_grade_report(self):
        rows = FileManager(GRADES_CSV).read_csv()
        if not rows:
            print("No grades found.")
            return
        #display output format
        print(f"\n{'Grade_id':<12} {'Grade':<8} Marks_range")
        print("-" * 35)
        for r in rows:
            print(f"{r['Grade_id']:<12} {r['Grade']:<8} {r['Marks_range']}")
            
    def add_grade(self):
        if self._fm.row_exists('Grade_id', self.grade_id):
            print(f"Grade '{self.grade_id}' exists.")
            return False
        self._fm.append_row(GRADES_FIELDS, {'Grade_id': self.grade_id, 'Grade': self.grade, 'Marks_range': self.marks_range})
        return True
    
    def delete_grade(self):
        deleted = self._fm.delete_row(GRADES_FIELDS, 'Grade_id', self.grade_id)
        if not deleted:
            print(f"Grade '{self.grade_id}' not found.")
        return deleted
    
    def modify_grade(self, new_grade = None, new_marks_range = None):
        if new_grade:
            self.grade = new_grade
        if new_marks_range:
            self.marks_range = new_marks_range
        updated = {'Grade_id': self.grade_id, 'Grade': self.grade, 'Marks_range': self.marks_range}
        result = self._fm.update_row(GRADES_FIELDS, 'Grade_id', self.grade_id, updated)
        
        if not result:
            print(f"Grade '{self.grade_id}' cannot be found.")
        return result
    
        #g = Grades('', '', '')
        #self.grades = g.get_grade_from_marks(self.marks)
        
class Courses: 
    def __init__(self, course_id, course_name, description, credits):
        self.course_id = course_id
        self.course_name = course_name
        self.description = description
        self.credits = credits
        self._fm = FileManager(COURSES_CSV)
        
    def add_new_course(self):
        #check if course doesn't already exist
        if self._fm.row_exists('Course_id', self.course_id):
            print(f"Course '{self.course_id}' exists.")
            return False
        self._fm.append_row(COURSE_FIELDS, {'Course_id': self.course_id, 'Course_name': self.course_name, 'Description': self.description, 'Credits': self.credits})
        print(f"Course '{self.course_id}' added.")
        return True
    
    def delete_new_course(self):
        deleted = self._fm.delete_row(COURSE_FIELDS, 'Course_id', self.course_id)
        if deleted:
            print(f"Course '{self.course_id}' has been deleted.")
        else: 
            print(f"Course '{self.course_id}' cannot be found.")
        return deleted
    
    def modify_course(self, new_name = None, new_desc = None, new_credits = None):
        if new_name != None:
            self.course_name = new_name
        if new_desc != None:
            self.description = new_desc
        if new_credits != None:
            self.credits = new_credits
            
        updated_row = {'Course_id': self.course_id, 'Course_name': self.course_name, 'Description': self.description, 'Credits': self.credits}
        result = self._fm.update_row(COURSE_FIELDS, 'Course_id', self.course_id, updated_row)
        
        if result:
            print(f"Course '{self.course_id}' is now updated.")
        else:
            print(f"Course '{self.course_id}' not found.")
        return result
    
    def display_courses(self):
        rows = self._fm.read_csv()
        if not rows:
            print("No courses found.")
            return
        print(f"\n{'Course_id':<12} {'Course_name':<20} {'Credits':<8} Description")
        print("-" * 80)
        for r in rows:
            print(f"{r['Course_id']:<12} {r['Course_name']:<20} "
                f"{r['Credits']:<8} {r['Description']}")
    
    def get_course(self, course_id):
        row = self._fm.find_row('Course_id', course_id)
        if row:
            return Courses(row['Course_id'], row['Course_name'], row['Description'], row['Credits'])
        
        return None
    
    #Course("", "", "", "").display_courses()
    #c = Course("", "", "", "").get_course("CS101")
        
        
class Professor:
    def __init__(self, professor_id, professor_name, rank, course_id):
        self.professor_id = professor_id
        self.professor_name = professor_name
        self.rank = rank
        self.course_id = course_id
        self._fm = FileManager(PROFESSORS_CSV)
        
    def add_new_professor(self):
        if self._fm.row_exists('Professor_id', self.professor_id):
            print(f"Professor '{self.professor_id}' already exists.")
            return False
        self._fm.append_row(PROFESSOR_FIELDS, {'Professor_id': self.professor_id, 'Professor_Name': self.professor_name, 'Rank': self.rank, 'Course_id': self.course_id})
        print(f"Added Professor: '{self.professor_id}'")
        return True
    
    def delete_professor(self):
        deleted = self._fm.delete_row(PROFESSOR_FIELDS, 'Professor_id', self.professor_id)
        if deleted:
            print(f"Professor '{self.professor_id}' is now deleted.")
        else:
            print(f"Professor '{self.professor_id}' is not found.")
        return deleted
    
    def modify_professor_details(self, new_name = None,new_rank = None, new_course_id = None):
        if new_name != None:
            self.professor_name = new_name
        if new_rank != None:
            self.rank = new_rank
        if new_course_id != None:
            self.course_id = new_course_id
        
        updated_row = {'Professor_id': self.professor_id, 'Professor_Name': self.professor_name, 'Rank': self.rank, 'Course_id': self.course_id}
        result = self._fm.update_row(PROFESSOR_FIELDS, 'Professor_id', self.professor_id, updated_row)
        if result:
            print(f"Professor '{self.professor_id}' is now updated.")
        else:
            print(f"Professor '{self.professor_id}' is not found")
            
        return result
    
    def show_course_details_by_professor(self):
        all_students = FileManager(STUDENTS_CSV).read_csv()
        course_students = []
        for s in all_students:
            if s['Course_id'] == self.course_id:
                course_students.append(s)
                
        if not course_students:
            print(f"No students were in this course '{self.course_id}'.")
            return
        
        print(f"\nStudents in '{self.course_id}' "
            f"(Professor: {self.professor_name}):")
        
        #diplay in output format similar to Courses
        print(f"{'Email':<28} {'First':<12} {'Last':<12} {'Grade':<7} Marks")
        print("-" * 80)
        for r in course_students:
            print(f"{r['email_address']:<28} {r['First_name']:<12} "
                f"{r['Last_name']:<12} {r['Grades']:<7} {r['Marks']}")
            
    def professors_details(self):
        rows = self._fm.read_csv()
        if not rows:
            print("No professors found.")
            return
        
        print(f"\n{'Professor_id':<28} {'Name':<22} {'Rank':<22} Course_id")
        print("-" * 95)
        for r in rows:
            print(f"{r['Professor_id']:<28} {r['Professor_Name']:<22} "
                f"{r['Rank']:<22} {r['Course_id']}")
        
    def get_professor(self, professor_id):
        row = self._fm.find_row('Professor_id', professor_id)
        if row:
            return Professor(row['Professor_id'], row['Professor_Name'], row['Rank'], row['Course_id'])
        
        return None
        
        #display all professors
        #Professor("", "", "", "").professors_details()

        #look up a specific professor
        #p = Professor("", "", "", "").get_professor("prof1@sjsu.edu")
        
class StudentNode:
    def __init__(self, student):
        self.student = student
        self.next = None
        

class StudentLL:
    def __init__(self):
        self.head = None
        self.size = 0
        self._index = {} #create dict for hash table
        
    #def _append_node(self, student):
    def append_node(self, student):
        node = StudentNode(student)
        if self.head is None:
            self.head = node
        else:
            current = self.head
            while current.next != None:
                current = current.next
            current.next = node
        self._index[student.email_address] = student
        self.size += 1
        
    def add(self, student):
        if student.email_address in self._index:
            return False
        self.append_node(student)
        
        return True
    
    def delete(self, email):
        if self.head == None:
            return False
        if self.head.student.email_address == email:
            self.head = self.head.next
            del self._index[email]
            self.size -= 1
            return True
        
        current = self.head
        while current.next != None:
            if current.next.student.email_address == email:
                current.next = current.next.next
                del self._index[email]
                self.size -= 1
                return True
            current = current.next
        
        return False
    
    def find(self, email):
        if email in self._index:
            return self._index[email] #use hashtable for lookup
        return None
    
    def to_list(self):
        result = []
        current = self.head
        while current != None:
            result.append(current.student)
            current = current.next
        return result
    
    def load_from_csv(self):
        rows = FileManager(STUDENTS_CSV).read_csv()
        for row in rows:
            s = Student(row['email_address'], row['First_name'], row['Last_name'], row['Course_id'], row['Grades'], row['Marks'])
            self.append_node(s)
            
    def __len__(self):
        return self.size
    
#global linked list for all Student classes    
student_list = StudentLL()
students_loaded = False

def load_students():
    global student_list, students_loaded
    if students_loaded == False:
        student_list = StudentLL()
        rows = FileManager(STUDENTS_CSV).read_csv()
        for row in rows:
            s = Student(row['email_address'], row['First_name'], row['Last_name'], row['Course_id'], row['Grades'], row['Marks'])
            student_list.append_node(s)
        students_loaded = True
        
def reset_students():
    global student_list, students_loaded
    student_list = StudentLL()
    students_loaded = False


class Student:
    def __init__(self, email_address, first_name, last_name, course_id, grades, marks):
        self.email_address = email_address
        self.first_name = first_name
        self.last_name = last_name
        self.course_id = course_id
        self.grades = grades
        self.marks = marks
        self._fm = FileManager(STUDENTS_CSV)
    
    def __str__(self):
        return f"{self.email_address} | {self.first_name} {self.last_name} | Course: {self.course_id} | Grade: {self.grades} | Marks: {self.marks}"
    
    def add_new_student(self):
        if self.email_address == '' or self.course_id == '':
            print("Email and Course_id required.")
            return False
        
        self.grades = Grades('', '', '').get_grade_from_marks(self.marks)
        if student_list.add(self) == False:
            print(f"Student '{self.email_address}' already exists.")
            return False
        self._fm.append_row(STUDENT_FIELDS,{'email_address': self.email_address, 'First_name': self.first_name, 'Last_name': self.last_name, 'Course_id': self.course_id, 'Grades': self.grades, 'Marks': self.marks})
        print(f"Student '{self.email_address}' added successfully.")
        return True
    
    def delete_new_student(self):
        result = student_list.delete(self.email_address)
        if result == False:
            print(f"Student '{self.email_address}' is not found.")
            return False
        self._fm.delete_row(STUDENT_FIELDS, 'email_address', self.email_address)
        print(f"Student '{self.email_address}' is now deleted.")
        return True
    
    def update_student_record(self, new_fn = None, new_ln = None, new_course = None, new_marks = None):
        existing = student_list.find(self.email_address)
        if existing == None:
            print(f"Student '{self.email_address}' is not found.")
            return False
        if new_fn != None:
            existing.first_name = new_fn
        if new_ln != None:
            existing.last_name = new_ln
        if new_course != None:
            existing.course_id = new_course
        if new_marks != None:
            existing.marks  = new_marks
            existing.grades = Grades('', '', '').get_grade_from_marks(new_marks)
            
        updated_row = {'email_address': existing.email_address, 'First_name': existing.first_name,'Last_name': existing.last_name,'Course_id': existing.course_id,'Grades': existing.grades,'Marks': existing.marks}
        self._fm.update_row(STUDENT_FIELDS, 'email_address', self.email_address, updated_row)
        print(f"Student's '{self.email_address}' is now updated.")
        return True
    
    def check_my_grades(self):
        load_students()
        s = student_list.find(self.email_address)
        if s == None:
            print("Student record not found.")
            return
        
        print(f"\nGrade report for {s.first_name} {s.last_name}:")
        print(f"Course: {s.course_id}")
        print(f"Grade: {s.grades}")
        print(f"Marks: {s.marks}")
        
    def check_my_marks(self):
        self.check_my_grades()
        
    def search_student(self, email):
        load_students()
        return student_list.find(email)
    
    def get_all_students(self):
        load_students()
        return student_list.to_list()
    
    def display_records(self, sort_by = 'email_address', ascending = True):
        load_students()
        students = student_list.to_list()
        
        if not students:
            print("No student records were found.")
            return
        
        #bubble sort by marks
        if sort_by == 'marks':
            n = len(students)
            for i in range(n):
                for j in range(0, n - i - 1):
                    try:
                        a = float(students[j].marks)
                        b = float(students[j+1].marks)
                    except:
                        a, b = 0, 0
                    if ascending and a > b:
                        students[j], students[j+1] = students[j+1], students[j]
                    elif not ascending and a < b:
                        students[j], students[j+1] = students[j+1], students[j]
                        
        else: #bubble sort by email
            n = len(students)
            for i in range(n):
                for j in range(0, n - i - 1):
                    a = students[j].email_address.lower()
                    b = students[j+1].email_address.lower()
                    if ascending and a > b:
                        students[j], students[j+1] = students[j+1], students[j]
                    elif not ascending and a < b:
                        students[j], students[j+1] = students[j+1], students[j]
                        
        print(f"\n{'Email':<28} {'First':<12} {'Last':<12} {'Grade':<7} Marks")
        print("-" * 80)
        for s in students:
            print(f"{s.email_address:<28} {s.first_name:<12} {s.last_name:<12} {s.grades:<7} {s.marks}")
            
    #Student("", "", "", "", "", "").display_records(sort_by = 'marks', ascending = True)
    #search
    #result = Student("", "", "", "", "", "").search_student("sam@sjsu.edu")

    #get all
    #all_students = Student("", "", "", "", "", "").get_all_students()
        
        
        
class GradeReport:
    #includes statistics, reports, timed search/sort, queue, and undo stack.
    
    def __init__(self):
        self.update_queue = deque()
        self.undo_stack = []
        
    def marks_for_course(self, course_id):
        marks = []
        for r in FileManager(STUDENTS_CSV).read_csv():
            if r.get('Course_id') == course_id:
                try:
                    marks.append(float(r['Marks']))
                except (ValueError, TypeError):
                    pass
        return marks
    
    def calc_average(self, course_id):
        marks = self.marks_for_course(course_id)
        return sum(marks) / len(marks) if marks else None
    
    def calc_median(self, course_id):
        marks = sorted(self.marks_for_course(course_id))
        n = len(marks)
        if n == 0:
            return None
        mid = n // 2
        return marks[mid] if n % 2 != 0 else (marks[mid - 1] + marks[mid]) / 2
    
    def timed_search(self, email):
        #use hash table
        load_students()
        start = time.perf_counter()
        result = student_list.find(email)
        elapsed = time.perf_counter() - start
        print(f"Search completed in {elapsed:.6f} seconds.")
        return result, elapsed
    
    def timed_sort(self, sort_by = 'email_address', ascending = True):
        load_students()
        students = student_list.to_list()
        n = len(students)
        
        start = time.perf_counter()
        
        #bubble sort by marks
        if sort_by == 'marks':
            for i in range(n):
                for j in range(0, n - i - 1):
                    try:
                        a = float(students[j].marks)
                        b = float(students[j+1].marks)
                    except:
                        a, b = 0, 0
                    if ascending and a > b:
                        students[j], students[j+1] = students[j+1], students[j]
                    elif not ascending and a < b:
                        students[j], students[j+1] = students[j+1], students[j]
        
        else: #bubble sort by email
            for i in range(n):
                for j in range(0, n - i - 1):
                    a = students[j].email_address.lower()
                    b = students[j+1].email_address.lower()
                    if ascending and a > b:
                        students[j], students[j+1] = students[j+1], students[j]
                    elif not ascending and a < b:
                        students[j], students[j+1] = students[j+1], students[j]
                        
        elapsed = time.perf_counter() - start
        order = "ascending" if ascending else "descending"
        print(f"Sort by '{sort_by}' ({order}) - " 
            f"{len(students)} records in {elapsed:.6f}s")
        
        return students, elapsed
    
    def report_by_course(self, course_id):
        all_rows = FileManager(STUDENTS_CSV).read_csv()
        course_rows = []
        for r in all_rows:
            if r['Course_id'] == course_id:
                course_rows.append(r)
                
        print(f"\n--- Report: Course '{course_id}' ---")
        print(f"{'Email':<28} {'Name':<22} {'Grade':<8} Marks")
        print("-" * 70)
        for r in course_rows:
            name = r['First_name'] + ' ' + r['Last_name']
            print(f"{r['email_address']:<28} {name:<22} {r['Grades']:<8} {r['Marks']}")
            
        avg = self.calc_average(course_id)
        median = self.calc_median(course_id)
        
        print(f"\nStudents: {len(course_rows)}")
        if avg != None:
            print(f"Average: {avg:.2f}")
        else:
            print("Average: N/A")
        if median != None:
            print(f"Median: {median:.2f}")
        else:
            print("Median: N/A")
            
    def report_by_professor(self, professor_id):
        fm = FileManager(PROFESSORS_CSV)
        prof = fm.find_row('Professor_id', professor_id)
        if prof == None:
            print(f"Professor '{professor_id}' is not found.")
            return
        print(f"\n--- Report: Professor '{prof['Professor_Name']}' ---")
        self.report_by_course(prof['Course_id'])
        
    def report_by_student(self, email):
        fm  = FileManager(STUDENTS_CSV)
        row = fm.find_row('email_address', email)
        print(f"\n--- Report: Student '{email}' ---")
        if row == None:
            print("Student not found.")
            return
        print(f"Name: {row['First_name']} {row['Last_name']}")
        print(f"Course: {row['Course_id']}")
        print(f"Grade: {row['Grades']}")
        print(f"Marks: {row['Marks']}")
        
    def enqueue_grade_update(self, email, new_marks):
        self.update_queue.append((email, new_marks))
        print(f"Grade update queue for '{email}'.")
    

    def process_grade_updates(self):
        if len(self.update_queue) == 0:
            print("No pending grades")
            return
        load_students()
        while len(self.update_queue) > 0:
            email, new_marks = self.update_queue.popleft()
            s = Student(email, '', '', '', '', '')
            if s.update_student_record(new_marks = new_marks):
                print(f"New Score': {new_marks}")
                
    def push_undo(self, description, undo_fn):
        self.undo_stack.append((description, undo_fn))
        
    def undo_last(self):
        if len(self.undo_stack) == 0:
            print("Cannot undo.")
            return False
        description, fn = self.undo_stack.pop()
        print(f"Undoing: {description}")
        fn()
        return True
    
report = GradeReport()

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')
    
def pause():
    input("\nPaused. Press enter to continue.")
    
def divider(title = ""):
    print("\n" + "=" * 55)
    if title:
        print(f"  {title}")
    print("=" * 55)
    
#Admin Menu
def admin_student_menu():
    while True:
        divider("Admin > Students")
        print("1. Display students")
        print("2. Add student")
        print("3. Delete student")
        print("4. Update student")
        print("5. Search student")
        print("6. Sort students")
        print("0. Back")
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            by = input("Sort by [email/marks]: ").strip()
            od = input("Order [asc/desc]: ").strip().lower()
            s  = Student("", "", "", "", "", "")
            s.display_records(sort_by = 'marks' if by == 'marks' else 'email_address', ascending = (od != 'desc'))
            
        elif choice == '2':
            email = input("Email: ").strip()
            first = input("First name: ").strip()
            last = input("Last name: ").strip()
            course = input("Course ID: ").strip()
            marks = input("Marks: ").strip()
            if email == '' or course == '':
                print("Email and Course ID needed.")
            else:
                load_students()
                s = Student(email, first, last, course, '', marks)
                if s.add_new_student():
                    undo_fn = lambda e = email: Student(e, '', '', '', '', '').delete_new_student()
                    report.push_undo(f"add student {email}", undo_fn)
                    
        elif choice == '3':
            email = input("Student email to delete: ").strip()
            load_students()
            found = student_list.find(email)
            if found != None:
                snap = {'email': found.email_address, 'first': found.first_name, 'last': found.last_name, 'course': found.course_id, 'marks': found.marks}
                deleted = Student(email, '', '', '', '', '').delete_new_student()
                
                if deleted:
                    def undo_delete(d = snap):
                        s = Student(d['email'], d['first'], d['last'], d['course'], '', d['marks'])
                        s.add_new_student()
                        
                    report.push_undo(f"delete {email}", undo_delete)
            else:
                print("Student not found.")
                
                    
        elif choice == '4':
            email = input("Student email to update: ").strip()
            load_students()
            if student_list.find(email) == None:
                print("Student not found.")
            else:
                first = input("New first name: ").strip()
                last   = input("New last name: ").strip()
                course = input("New Course ID: ").strip()
                marks  = input("New Marks: ").strip()

                Student(email, '', '', '', '', '').update_student_record(
                    new_fn = first if first != '' else None,
                    new_ln = last if last != '' else None,
                    new_course = course if course != '' else None,
                    new_marks = marks if marks != '' else None
                    )
        
        elif choice == '5':
            email = input("Email to search: ").strip()
            result, elapsed = report.timed_search(email)
            if result != None:
                print(f"Found: {result}")
            else:
                print("Student not found.")
                
        elif choice == '6':
            by = input("Sort by [email/marks]: ").strip()
            od = input("Order [asc/desc]: ").strip().lower()
            students, elapsed = report.timed_sort(
                sort_by='marks' if by == 'marks' else 'email_address',
                ascending=(od != 'desc'))
            print(f"\n{'Email':<28} {'Name':<22} {'Grade':<7} Marks")
            print("-" * 68)
            for s in students:
                name = s.first_name + ' ' + s.last_name
                print(f"{s.email_address:<28} {name:<22} {s.grades:<7} {s.marks}")
                
        elif choice == '0':
            break
        pause()
        
        
def admin_course_menu():
    while True:
        divider("Admin > Courses")
        print("1. Display courses")
        print("2. Add course")
        print("3. Delete course")
        print("4. Modify course")
        print("0. Back")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            Courses("", "", "", "").display_courses()

        elif choice == '2':
            cid = input("Course ID : ").strip()
            name = input("Course name : ").strip()
            desc = input("Description : ").strip()
            creds = input("Credits : ").strip()
            if cid == '':
                print("Course ID is required.")
            else:
                Courses(cid, name, desc, creds).add_new_course()

        elif choice == '3':
            cid = input("Course ID to delete: ").strip()
            Courses(cid, '', '', '').delete_new_course()

        elif choice == '4':
            cid = input("Course ID to modify: ").strip()
            c = Courses("", "", "", "").get_course(cid)
            if c == None:
                print("Course not found.")
            else:
                name = input(f"New name [{c.course_name}]: ").strip()
                desc = input(f"New desc [{c.description}]: ").strip()
                creds = input(f"New credits [{c.credits}]: ").strip()
                c.modify_course(
                    new_name = name if name != '' else None,
                    new_desc = desc if desc != '' else None,
                    new_credits = creds if creds != '' else None)

        elif choice == '0':
            break
        pause()


def admin_professor_menu():
    while True:
        divider("Admin > Professors")
        print("1. Display professors")
        print("2. Add professor")
        print("3. Delete professor")
        print("4. Modify professor")
        print("0. Back")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            Professor("", "", "", "").professors_details()

        elif choice == '2':
            pid = input("Professor email: ").strip()
            name = input("Name: ").strip()
            rank = input("Rank: ").strip()
            cid = input("Course ID: ").strip()
            if pid == '' or cid == '':
                print("Professor ID and Course ID are required.")
            else:
                Professor(pid, name, rank, cid).add_new_professor()

        elif choice == '3':
            pid = input("Professor ID to delete: ").strip()
            Professor(pid, '', '', '').delete_professor()

        elif choice == '4':
            pid = input("Professor ID to modify: ").strip()
            p = Professor("", "", "", "").get_professor(pid)
            if p == None:
                print("Professor not found.")
            else:
                name = input(f"New name [{p.professor_name}]: ").strip()
                rank = input(f"New rank [{p.rank}]: ").strip()
                cid  = input(f"New course [{p.course_id}]: ").strip()
                p.modify_professor_details(
                    new_name = name if name != '' else None,
                    new_rank = rank if rank != '' else None,
                    new_course_id = cid if cid != '' else None)

        elif choice == '0':
            break
        pause()


def admin_reports_menu():
    while True:
        divider("Admin > Reports")
        print("1. Report by course")
        print("2. Report by professor")
        print("3. Report by student")
        print("4. View grade definitions")
        print("0. Back")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            report.report_by_course(input("Course ID: ").strip())
        elif choice == '2':
            report.report_by_professor(input("Professor ID: ").strip())
        elif choice == '3':
            report.report_by_student(input("Student email: ").strip())
        elif choice == '4':
            Grades('', '', '').display_grade_report()
        elif choice == '0':
            break
        pause()


def admin_menu(user_id):
    while True:
        divider(f"Admin Menu  [{user_id}]")
        print("1. Students")
        print("2. Courses")
        print("3. Professors")
        print("4. Reports")
        print("5. Undo last operation")
        print("6. Process queued grade updates")
        print("0. Logout")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            admin_student_menu()
        elif choice == '2':
            admin_course_menu()
        elif choice == '3':
            admin_professor_menu()
        elif choice == '4':
            admin_reports_menu()
        elif choice == '5':
            report.undo_last()
            pause()
        elif choice == '6':
            report.process_grade_updates()
            pause()
        elif choice == '0':
            LoginUser(user_id, '').logout()
            print("Logged out.")
            break
        
def professor_menu(user_id):
    prof = Professor("", "", "", "").get_professor(user_id)
    while True:
        divider(f"Professor Menu  [{user_id}]")
        print("1. View my course students")
        print("2. Grade report for my course")
        print("3. Update a student grade")
        print("4. Change my password")
        print("0. Logout")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            if prof != None:
                prof.show_course_details_by_professor()
            else:
                print("Professor record not found.")

        elif choice == '2':
            if prof != None:
                report.report_by_course(prof.course_id)
            else:
                print("Professor record not found.")

        elif choice == '3':
            email = input("Student email: ").strip()
            new_marks = input("New marks: ").strip()
            report.enqueue_grade_update(email, new_marks)
            report.process_grade_updates()

        elif choice == '4':
            LoginUser(user_id, '').change_password()

        elif choice == '0':
            print("Logged out.")
            break
        pause()
        
def student_menu(user_id):
    while True:
        divider(f"Student Menu  [{user_id}]")
        print("  1. View my grades")
        print("  2. View my marks")
        print("  3. Change my password")
        print("  0. Logout")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            load_students()
            s = student_list.find(user_id)
            if s != None:
                s.check_my_grades()
            else:
                print("Student record not found.")

        elif choice == '2':
            load_students()
            s = student_list.find(user_id)
            if s != None:
                s.check_my_marks()
            else:
                print("Student record not found.")

        elif choice == '3':
            LoginUser(user_id, '').change_password()

        elif choice == '0':
            print("Logged out.")
            break
        pause()
        
        
def login_screen():
    divider("CheckMyGrade — Login")
    email = input("Email: ").strip()
    password = getpass.getpass("Password: ")
    lu = LoginUser(email, password)
    success, uid, role = lu.login()
    if success == False:
        print("Invalid email or password.")
        return None, None
    print(f"\nWelcome, {uid}!  Role: {role}")
    return uid, role


def main():
    load_students()
    while True:
        clear()
        print("Welcome to CheckMyGrade")
        print("1. Login")
        print("0. Exit")
        choice = input("\nChoice: ").strip()

        if choice == '1':
            uid, role = login_screen()
            if uid != None and role != None:
                if role == 'admin':
                    admin_menu(uid)
                elif role == 'professor':
                    professor_menu(uid)
                elif role == 'student':
                    student_menu(uid)
                else:
                    print(f"Unknown role '{role}'.")
            reset_students()
            load_students()

        elif choice == '0':
            print("Goodbye!")
            sys.exit(0)

if __name__ == '__main__':
    main()