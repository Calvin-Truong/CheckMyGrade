# ==============================================
# Calvin Truong
# 3/16/2026
# DATA 200
# Lab 1
# ==============================================

import unittest
import csv
import os
import shutil
import time
import importlib.util

#load checkmygrade from the same folder
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cm", os.path.join(HERE, "checkmygrade.py"))
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)

def make_student(i):
    marks = 50 + (i % 51)  #cycles inbetween 50-100
    return {
        "email_address": f"student{i:04d}@sjsu.edu",
        "First_name": "Student",
        "Last_name": f"Num{i}",
        "Course_id": ["DATA200", "DATA202"][i % 3],
        "Grades": cm.Grades("", "", "").get_grade_from_marks(str(marks)),
        "Marks": str(marks),
    }

#writes 1000 students into the real students.csv
def seed_1000_students():
    rows = [make_student(i) for i in range(1000)]
    with open(cm.STUDENTS_CSV, "w", newline="", encoding = "utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cm.STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    cm.reset_students()
    cm.load_students()

#restores students.csv back to the original
def restore_original_students():
    original = [
        {"email_address": "sam@sjsu.edu", "First_name": "Sam", "Last_name": "Carpenter", "Course_id": "DATA200", "Grades": "A", "Marks": "96"},
        {"email_address": "jane@sjsu.edu", "First_name": "Jane", "Last_name": "Smith", "Course_id": "DATA202", "Grades": "B", "Marks": "82"},
        {"email_address": "mark@sjsu.edu", "First_name": "Mark", "Last_name": "Blaze", "Course_id": "DATA200", "Grades": "B", "Marks": "80"},
        {"email_address": "michael@sjsu.edu", "First_name": "Michael", "Last_name": "Chen", "Course_id": "DATA200", "Grades": "A", "Marks": "100"},
        {"email_address": "manny@sjsu.edu", "First_name": "Manny", "Last_name": "Jeans", "Course_id": "DATA202", "Grades": "D", "Marks": "64"},
        {"email_address": "emily@sjsu.edu", "First_name": "Emily", "Last_name": "Chou", "Course_id": "DATA202", "Grades": "C", "Marks": "78"},
    ]
    with open(cm.STUDENTS_CSV, "w", newline = "", encoding = "utf-8") as f:
        writer = csv.DictWriter(f, fieldnames = cm.STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(original)
    cm.reset_students()
    cm.load_students()

class TestStudentRecords(unittest.TestCase):
    def test_1_load_1000_students(self):
        seed_1000_students()
        count = len(cm.student_list)
        self.assertEqual(count, 1000)
        print(f"\n1000 students are loaded")
        restore_original_students()

    def test_2_add_student(self):
        cm.reset_students()
        cm.load_students()

        s = cm.Student("newJeff@sjsu.edu", "New", "Jeff", "DATA200", "", "89")
        result = s.add_new_student()
        self.assertTrue(result)

        cm.reset_students()
        cm.load_students()
        found = cm.student_list.find("newJeff@sjsu.edu")
        self.assertIsNotNone(found)
        self.assertEqual(found.grades, "B")
        print(f"\nAdded newJeff@sjsu.edu. His grade is {found.grades}")

        #clean up
        cm.Student("newJeff@sjsu.edu", "", "", "", "", "").delete_new_student()

    def test_3_delete_student(self):
        cm.reset_students()
        cm.load_students()

        #add one first so we can delete it
        cm.Student("delete@sjsu.edu", "To", "Delete", "DATA200", "", "75").add_new_student()
        cm.reset_students()
        cm.load_students()

        result = cm.Student("delete@sjsu.edu", "", "", "", "", "").delete_new_student()
        self.assertTrue(result)

        cm.reset_students()
        cm.load_students()
        self.assertIsNone(cm.student_list.find("delete@sjsu.edu"))
        print(f"\nDeleted delete@sjsu.edu.")

    def test_4_modify_student(self):
        cm.reset_students()
        cm.load_students()

        cm.Student("sam@sjsu.edu", "", "", "", "", "").update_student_record(new_marks = "99")

        cm.reset_students()
        cm.load_students()
        found = cm.student_list.find("sam@sjsu.edu")
        self.assertEqual(found.marks, "99")
        self.assertEqual(found.grades, "A")
        print(f"\nUpdated Sam's marks to 99, grade is {found.grades}")

        #put sam back
        cm.Student("sam@sjsu.edu", "", "", "", "", "").update_student_record(new_marks = "96")

    #timed search on 1000 records
    def test_5_timed_search(self):
        seed_1000_students()
        gr = cm.GradeReport()

        print()
        for email in ["student0100@sjsu.edu", "student0500@sjsu.edu", "student0999@sjsu.edu"]:
            result, elapsed = gr.timed_search(email)
            self.assertIsNotNone(result)
            self.assertLess(elapsed, 1.0)
            print(f"Search '{email}' in {elapsed:.6f}s")

        restore_original_students()

    def test_6_sort_by_marks(self):
        seed_1000_students()
        gr = cm.GradeReport()
        students, elapsed = gr.timed_sort(sort_by = "marks", ascending = True)

        for i in range(len(students) - 1):
            self.assertLessEqual(float(students[i].marks), float(students[i+1].marks))

        print(f"\nSort by marks ASC: {elapsed:.6f}s | lowest = {students[0].marks} highest = {students[-1].marks}")
        restore_original_students()

    #def test_7_sort_by_email(self):
    #    seed_1000_students()
    #    gr = cm.GradeReport()
    #    students, elapsed = gr.timed_sort(sort_by = "email_address", ascending = True)


class TestCourseRecords(unittest.TestCase):

    def test_1_add_course(self):
        result = cm.Courses("DATA300", "Deep Learning", "Neural networks", "3").add_new_course()
        self.assertTrue(result)
        row = cm.FileManager(cm.COURSES_CSV).find_row("Course_id", "DATA300")
        self.assertIsNotNone(row)
        print(f"\nAdded DATA300 called {row['Course_name']}")

        #clean up
        cm.Courses("DATA300", "", "", "").delete_new_course()

    def test_2_delete_course(self):
        #add one to delete so we don't lose a real course
        cm.Courses("TEMP101", "Temp Course", "Will be deleted", "1").add_new_course()

        result = cm.Courses("TEMP101", "", "", "").delete_new_course()
        self.assertTrue(result)
        row = cm.FileManager(cm.COURSES_CSV).find_row("Course_id", "TEMP101")
        self.assertIsNone(row)
        print(f"\nDeleted TEMP101.")

    def test_3_modify_course_description(self):
        c = cm.Courses("", "", "", "").get_course("DATA202")
        c.modify_course(new_desc="Probability and Inference")
        row = cm.FileManager(cm.COURSES_CSV).find_row("Course_id", "DATA202")
        self.assertEqual(row["Description"], "Probability and Inference")
        print(f"\nUpdated DATA202 description")

        c.modify_course(new_desc="Statistics and Linear Algebra")


class TestProfessorRecords(unittest.TestCase):

    def test_1_add_professor(self):
        result = cm.Professor("dr.brand@sjsu.edu", "Dr. Brand", "Lecturer", "DATA200").add_new_professor()
        self.assertTrue(result)
        row = cm.FileManager(cm.PROFESSORS_CSV).find_row("Professor_id", "dr.brand@sjsu.edu")
        self.assertIsNotNone(row)
        print(f"\nAdded dr.brand@sjsu.edu")

        #clean up
        cm.Professor("dr.brand@sjsu.edu", "", "", "").delete_professor()

    def test_2_delete_professor(self):
        #add a temp one to delete
        cm.Professor("temp.prof@sjsu.edu", "Temp Prof", "Lecturer", "DATA200").add_new_professor()

        result = cm.Professor("temp.prof@sjsu.edu", "", "", "").delete_professor()
        self.assertTrue(result)
        row = cm.FileManager(cm.PROFESSORS_CSV).find_row("Professor_id", "temp.prof@sjsu.edu")
        self.assertIsNone(row)
        print(f"\nDeleted Professor.")

    def test_3_modify_professor_rank(self):
        p = cm.Professor("", "", "", "").get_professor("dr.jones@sjsu.edu")
        p.modify_professor_details(new_rank="Professor")
        row = cm.FileManager(cm.PROFESSORS_CSV).find_row("Professor_id", "dr.jones@sjsu.edu")
        self.assertEqual(row["Rank"], "Professor")
        print(f"\nPromoted dr.jones to Professor")

        #put it back
        p.modify_professor_details(new_rank="Associate Professor")

    def test_4_modify_professor_course(self):
        p = cm.Professor("", "", "", "").get_professor("dr.jones@sjsu.edu")
        p.modify_professor_details(new_course_id = "DATA200")
        row = cm.FileManager(cm.PROFESSORS_CSV).find_row("Professor_id", "dr.jones@sjsu.edu")
        self.assertEqual(row["Course_id"], "DATA200")
        print(f"\nReassigned dr.jones to DATA200")

        p.modify_professor_details(new_course_id = "DATA202")


if __name__ == "__main__":
    unittest.main(verbosity = 2)