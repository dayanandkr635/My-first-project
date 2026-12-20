
import json
import os

FILE_NAME = "attendance_data.json"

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
    print("5. Delete Student")
    print("6. Attendance Report")
    print("7. Attendance Warning")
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
            percentage = present / total * 100 if total else 0

            print(roll, data["name"], round(percentage, 2), "%")

    elif choice == "5":
        roll = input("Enter Roll Number to delete: ")

        if roll in students:
            del students[roll]
            save_data()
            print("Student deleted!")
        else:
            print("Student not found!")

    elif choice == "6":
        total_records = sum(s["total"] for s in students.values())
        total_present = sum(s["present"] for s in students.values())

        average = total_present / total_records * 100 if total_records else 0

        print("Total Students:", len(students))
        print("Average Attendance:", round(average, 2), "%")

    elif choice == "7":
        for roll, data in students.items():
            total = data["total"]
            present = data["present"]
            percentage = present / total * 100 if total else 0

            if total == 0:
                print(data["name"], "- No attendance recorded")
            elif percentage < 75:
                print(data["name"], "- WARNING:", round(percentage, 2), "%")
            else:
                print(data["name"], "- Good:", round(percentage, 2), "%")

    elif choice == "0":
        print("Goodbye!")
        break

    else:
        print("Invalid choice!")


