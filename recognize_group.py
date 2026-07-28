import os

import cv2
import pickle


from models.simple_arcface import SimpleArcFace

from utils.attendance import mark_attendance
from utils.reports import generate_report
from datetime import datetime

def recognize_group(img_path):

    data_path="dataset"
    all_students = set()

    for student in os.listdir(data_path):
        if os.path.isdir(os.path.join(data_path, student)):
            all_students.add(student)

    arcf=SimpleArcFace()

    with open("embeddings/embeddings.pkl", "rb") as f:
        data = pickle.load(f)
    arcf.known_names = data["names"]
    arcf.known_embeddings = data["embeddings"]

    img=cv2.imread(img_path)

    if img is None:
        print("Error: Could not read the image.")
        return

    

    boxes, names, scores = arcf.detect_known_faces(img)

    print(f"Detected {len(boxes)} faces")

    recognized_students = set()

    for box, name, score in zip(boxes, names, scores):

        x1, y1, x2, y2 = box
        if name == "Unknown":
            color = (0, 0, 255)      # Red

        elif score >= 0.90:
            color = (0, 255, 0)      # Green

        elif score >= 0.80:
            color = (0, 255, 255)    # Yellow

        elif score >= 0.70:
            color = (0, 165, 255)    # Orange

        else:
            color = (255, 0, 0)      # Blue

        cv2.rectangle(
            img,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            img,
            f"{name} ({score:.2f})",
            (x1, y1-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        print(f"Detected {name} | Similarity {score:.3f}")

        if name != "Unknown":
            recognized_students.add(name)

    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_image_path = f"output/detected_faces_{timestamp}.jpg"
    cv2.imwrite(output_image_path, img)


    csv_file_path = mark_attendance(all_students, recognized_students)
    report_file_path = generate_report(all_students, recognized_students)



    present_students = sorted(recognized_students)
    absent_students = sorted(all_students - recognized_students)

    attendance_percentage = round(
        len(present_students) / len(all_students) * 100,
        2
    ) if all_students else 0

    return {
        "recognized_students": present_students,
        "present_students": present_students,
        "absent_students": absent_students,
        "all_students": sorted(all_students),

        "present_count": len(present_students),
        "absent_count": len(absent_students),
        "total_students": len(all_students),

        "attendance_percentage": attendance_percentage,

        "output_image": output_image_path,
        "csv_file": csv_file_path,
        "report_file": report_file_path
    }