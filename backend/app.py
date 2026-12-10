from flask import Flask, render_template, request, redirect, url_for
from pathlib import Path

# Locate frontend directory
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Initialize Flask
app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static")
)

# Homepage
@app.route("/")
def home():
    return render_template("index.html")

# About Us
@app.route("/about")
def about():
    return render_template("about.html")

# Demographic Survey
@app.route("/demographics", methods=["GET", "POST"])
def demographics():

    if request.method == "POST":

        age = request.form.get("age")

        print("Age category:", age)

        return redirect(url_for("questionnaire"))

    return render_template("demographics.html")

# Questionnaire
@app.route("/questionnaire")
def questionnaire():
    return render_template("questionnaire.html")

# Run website
if __name__ == "__main__":
    app.run(debug=True)