
from pathlib import Path
from flask import Flask, render_template

# Locate the project directories
BASE_DIR = Path(__file__).resolve().parent.parent

# Initialize Flask with our frontend directories
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static")
)


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Start Assessment placeholder
@app.route("/demographics")
def demographics():
    return "<h1>Demographics Form - Coming Soon!</h1>"


if __name__ == "__main__":
    app.run(debug=True)
