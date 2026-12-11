#Help Received: AI Flask tutorial on how to implement 
#Flask to connect the frontend and backend to database

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify
)

from pathlib import Path
import os
from dotenv import load_dotenv

from database import (
    initialize_database,
    create_participant,
    create_session,
    save_questionnaire,
    end_game,
    get_results
)

# Locate frontend directory
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Initialize Flask
app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static")
)

# add secret key
app.secret_key = os.environ["FLASK_SECRET_KEY"]

# Initialize db
initialize_database()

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

        # retrieve demographic data from HTML form
        age = request.form.get("age")

        # validate data
        if not age:
            return "Age range is required", 400
        
        # create participant in database
        participant_id = create_participant(age)
        
        # create game session for participant
        session_id = create_session(participant_id)
        
        # store identifiers in Flask session
        session.clear()
        session["participant_id"] = participant_id
        session["session_id"] = session_id
        
        # sample output for debugging reference
        print("Participant ID: ", participant_id)
        print("Session ID: ", session_id)

        # redirect to questionnaire page once complete
        return redirect(url_for("questionnaire"))

    return render_template("demographics.html")

# Questionnaire
@app.route("/questionnaire", methods=["GET", "POST"])
def questionnaire():
    
    # get current session id
    session_id = session.get("session_id")
    
    # check if demographic survey is complete
    if session_id is None:
        return redirect(url_for("demographics"))
    
    # if user completes questionnaire, post results and redirect
    if request.method == "POST":
        
        # get questionnaire responses from HTML form
        responses = request.form.to_dict()
        
        # validate responses
        if not responses:
            return "Questionnaire responses are required", 400
        
        # save questionnaire responses to db
        success = save_questionnaire(session_id, responses)
        
        if not success:
            return "Unable to save questionnaire", 400
        
        # if responses saved successfully, launch game
        return redirect(url_for("game"))
    
    return render_template("questionnaire.html")

# Launch Godot game
@app.route("/game")
def game():

    session_id = session.get("session_id")

    if session_id is None:
        return redirect(url_for("demographics"))

    return redirect(
        url_for("static", filename="game/index.html")
    )
    
# Receive exported game data from Godot
@app.route("/api/game-results", methods=["POST"])
def game_results():

    session_id = session.get("session_id")

    if session_id is None:
        return jsonify({"error": "No active session"}), 401

    # Retrieve JSON export
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid game data"}), 400

    # Extract exported variables
    time_start = data.get("time_start")
    time_end = data.get("time_end")
    play_time = data.get("play_time")
    game_data = data.get("game_data")

    # Validate required variables
    if (
        not time_start
        or not time_end
        or not isinstance(play_time, (int, float))
        or play_time < 0
        or not isinstance(game_data, dict)
    ):
        return jsonify({"error": "Invalid export data"}), 400

    # Include gameplay duration in JSON storage
    game_data["play_time"] = play_time

    # Save exported data
    success = end_game(
        session_id,
        time_start,
        time_end,
        game_data
    )

    if not success:
        return jsonify({"error": "Unable to save game"}), 400

    return jsonify({
        "success": True,
        "redirect": url_for("results")
    }), 200
        
@app.route("/results")
def results():
    
    # get current session ID
    session_id = session.get("session_id")
    
    if session_id is None:
        return redirect(url_for("demographics"))
    
    # get all results from db by joining participant and game_session tables and convert JSON back into Python objects
    results = get_results(session_id)
    
    if results is None:
        return "Results not found", 404
    
    if results["time_end"] is None:
        return "Game session is incomplete", 400
    
    # display results
    return render_template(
        "results.html",
        results=results
    )
    
# run Flask application
if __name__ == "__main__":
    app.run(debug=True)