#Help received: AI generated code

from pathlib import Path
from flask import Flask, render_template, request

# Locate project directories
BASE_DIR = Path(__file__).resolve().parent.parent

# Initialize Flask
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static")
)


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Demographic Survey
@app.route("/demographics", methods=["GET", "POST"])
def demographics():

    if request.method == "POST":

        # Retrieve the selected age response
        age = request.form.get("age")

        # Define valid responses
        age_ranges = {
            "1": "Younger than 16",
            "2": "Between 16 and 30",
            "3": "Between 30 and 60",
            "4": "Older than 60"
        }

        # Validate the response
        if age not in age_ranges:
            return "Invalid age response.", 400

        # Display the response in the terminal
        print("Demographic response received:")
        print("Age code:", age)
        print("Age range:", age_ranges[age])

        # Temporary confirmation page
        return f"""
            <h1>Demographic Survey Complete!</h1>
            <p>Age response: {age_ranges[age]}</p>
            <p>Response code: {age}</p>
            <p>Conscientiousness Survey - Coming Soon!</p>
            <a href="/">Return Home</a>
        """

    return render_template("demographics.html")


# Run the application
if __name__ == "__main__":
    app.run(debug=True)
