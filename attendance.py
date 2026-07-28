import csv
import os
from datetime import datetime



def mark_attendance(all_students, recognized_students):

    # Remove duplicates automatically
    recognized_students = set(recognized_students)

    # Remove "Unknown" if it somehow exists
    recognized_students.discard("Unknown")

    # Create attendance folder if it doesn't exist
    os.makedirs("attendance", exist_ok=True)

    # Today's date
    today = datetime.now().strftime("%Y-%m-%d")

    filename = f"attendance/attendance_{today}.csv"

    with open(filename, "w", newline="") as file:

        writer = csv.writer(file)

        # CSV Header
        writer.writerow(["Name", "Date", "Time", "Status"])

        for student in sorted(all_students):

            if student in recognized_students:

                current_time = datetime.now().strftime("%H:%M:%S")

                writer.writerow([
                    student,
                    today,
                    current_time,
                    "Present"
                ])

            else:

                writer.writerow([
                    student,
                    today,
                    "",
                    "Absent"
                ])

    print(f"\nAttendance saved successfully to {filename}")
    csv_file_path = os.path.abspath(filename)

    return csv_file_path