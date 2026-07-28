import os

from flask import Flask, render_template, request, redirect, url_for, flash
from train_embeddings import train_embeddings
from recognize_group import recognize_group
from flask import session, send_file
from datetime import datetime
from flask import send_from_directory


app = Flask(__name__)
app.secret_key="AttendanceAppSecretKey"


DATASET_FOLDER = "dataset"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        student_name = request.form["student_name"].strip()
        if not student_name:
            flash("Student name cannot be empty.", "error")
            return redirect(url_for("register"))
        
        images = request.files.getlist("student_images")
        if not images or images[0].filename == "":
            flash("Please upload at least one image.", "error")
            return redirect(url_for("register"))

        student_folder = os.path.join(DATASET_FOLDER, student_name)

        os.makedirs(student_folder, exist_ok=True)

        existing_images = [
            f for f in os.listdir(student_folder)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        start_index = len(existing_images) + 1

        allowable_extensions = {"jpg", "jpeg", "png"}

        for index, image in enumerate(images, start=start_index):
            extension = image.filename.rsplit(".", 1)[1].lower()
            if extension not in allowable_extensions:
                flash(f"Invalid file type for {image.filename}. Only JPG, JPEG, and PNG are allowed.", "error")
                return redirect(url_for("register"))
            
            filename = f"{student_name}_{index}.{extension}"
            image.save(os.path.join(student_folder, filename))
        
        try:
            train_embeddings()   
            flash(f"Successfully registered {student_name} with {len(images)} images and trained embeddings updated.", "success")

        except Exception as e:
            flash(f"Error while training embeddings: {str(e)}", "error")
            return redirect(url_for("register"))

        return redirect(url_for("home"))


    return render_template("register.html")

@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    if request.method == "POST":

        image = request.files.get("classroom_image")

        if image is None or image.filename == "":
            flash("Please upload a classroom image.", "error")
            return redirect(url_for("attendance"))

        os.makedirs("classroom", exist_ok=True)

        extension = image.filename.rsplit(".", 1)[1].lower()
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        image_path = os.path.join(
            "classroom",
            f"classroom_{timestamp}.{extension}"
        )

        image.save(image_path)

        try:

            result = recognize_group(image_path)
            session["attendance_result"] = result

            flash("Attendance marked successfully!", "success")

            return redirect(url_for("report"))

        except Exception as e:

            flash(str(e), "error")

            return redirect(url_for("attendance"))

    return render_template("attendance.html")

@app.route("/report")
def report():

    result = session.get("attendance_result")

    if result is None:

        flash("No attendance report found.", "error")

        return redirect(url_for("attendance"))

    return render_template(
        "report.html",
        result=result
    )

@app.route("/download/csv")
def download_csv():

    result = session.get("attendance_result")

    if not result:
        return redirect(url_for("report"))

    return send_file(
        result["csv_file"],
        as_attachment=True
    )


@app.route("/download/report")
def download_report():

    result = session.get("attendance_result")

    if not result:
        return redirect(url_for("report"))

    return send_file(
        result["report_file"],
        as_attachment=True
    )


@app.route("/download/image")
def download_image():

    result = session.get("attendance_result")

    if not result:
        return redirect(url_for("report"))

    return send_file(
        result["output_image"],
        as_attachment=True
    )


@app.route("/output/<filename>")
def output_image(filename):
    return send_from_directory("output", filename)


if __name__ == "__main__":
    app.run(debug=True)