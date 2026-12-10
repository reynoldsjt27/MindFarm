#Help Received: AI Flask tutorial on how to implement 
#Flask to connect the frontend and backend to database

from flask import Flask, render_template, request, redirect, url_for, send_from_directory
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

    #If user completes survey, save results and redirect
    if request.method == "POST":

        age = request.form.get("age")

        print("Age category:", age)
        
        # Add save to database

        return redirect(url_for("questionnaire"))

    return render_template("demographics.html")

# Questionnaire
@app.route("/questionnaire", methods=["GET", "POST"])
def questionnaire():
    
    #If user completes questionnaire, save results and redirect
    if request.method == "POST":
        
        responses = request.form.to_dict()
        
        print("Questionnaire responses: ", responses)
        
        # Add save to database
        
        return redirect(url_for("game"))
    
    return render_template("questionnaire.html")

# Game
@app.route("/game")
def game():
    
    # Add game termination and redirect to results page (If user ends game, save results to database and redirect)
    
    return redirect(url_for("static", filename="game/index.html"))

# Run website
if __name__ == "__main__":
    app.run(debug=True)