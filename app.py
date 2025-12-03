from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

DATA_FILE = "complaints.json"


# Helper functions
def load_complaints():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_complaints(complaints):
    with open(DATA_FILE, "w") as f:
        json.dump(complaints, f, indent=4)


# Routes
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/complaints")
def complaints():
    data = load_complaints()
    return render_template("complaints.html", complaints=data)


@app.route("/complaint/<int:id>")
def view_complaints(id):
    data = load_complaints()
    comp = next((c for c in data if c["id"] == id), None)
    return render_template("view_complaints.html", complaint=comp)


@app.route("/new", methods=["GET", "POST"])
def new_complaint():
    if request.method == "POST":
        data = load_complaints()

        new_id = 1 if len(data) == 0 else data[-1]["id"] + 1

        complaint = {
            "id": new_id,
            "truck": request.form["truck"],
            "street": request.form["street"],
            "time": request.form["time"],
            "description": request.form["description"],
            "contact": request.form.get("contact", ""),
            "status": "Open",
            "flagged": False,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
}


        data.append(complaint)
        save_complaints(data)
        return redirect(url_for("complaints"))

    return render_template("new_complaint.html")


@app.route("/flag/<int:id>")
def flag_complaint(id):
    data = load_complaints()
    for c in data:
        if c["id"] == id:
            c["flagged"] = True
            c["status"] = "Flagged"

    save_complaints(data)
    return redirect(url_for("view_complaints", id=id))


@app.route("/close/<int:id>")
def close_complaint(id):
    data = load_complaints()
    for c in data:
        if c["id"] == id:
            c["status"] = "Closed"

    save_complaints(data)
    return redirect(url_for("view_complaints", id=id))


if __name__ == "__main__":
    app.run(debug=True)
