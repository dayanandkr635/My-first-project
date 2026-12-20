
import json
import os

FILE_NAME = "attendance_data.json"

# Load saved data
if os.path.exists(FILE_NAME):
    with open(FILE_NAME, "r") as file:
        students = json.load(file)
else:
    students = {}

def save_data():
    with open(FILE_NAME, "w") as file:
        json.dump(students, file, indent=4)

while True:
    print("\n===== ATTENDANCE MANAGER =====")
    print("1. Add Student")
    print("2. View Students")
    print("3. Mark Attendance")
    print("4. View Attendance")
    print("0. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        roll = input("Enter Roll Number: ")
        name = input("Enter Student Name: ")

        if roll in students:
            print("Student already exists!")
        else:
            students[roll] = {
                "name": name,
                "present": 0,
                "total": 0
            }
            save_data()
            print("Student added successfully!")

    elif choice == "2":
        for roll, data in students.items():
            print(roll, "-", data["name"])

    elif choice == "3":
        roll = input("Enter Roll Number: ")

        if roll in students:
            status = input("Present or Absent (P/A): ").upper()

            if status in ["P", "A"]:
                students[roll]["total"] += 1

                if status == "P":
                    students[roll]["present"] += 1

                save_data()
                print("Attendance marked!")
            else:
                print("Invalid status!")
        else:
            print("Student not found!")

    elif choice == "4":
        for roll, data in students.items():
            total = data["total"]
            present = data["present"]

            percentage = (present / total * 100) if total > 0 else 0

            print(roll, data["name"], percentage, "%")

    elif choice == "0":
        print("Goodbye!")
        break

    else:
        print("Invalid choice!")
