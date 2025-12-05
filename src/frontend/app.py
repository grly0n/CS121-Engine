from flask import Flask, request, render_template, redirect, url_for, session
from src.engine.search import single_search
from pathlib import Path
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
DOC_MAP_PATH = ROOT_PATH / "map.pkl"

with open(DOC_MAP_PATH, "rb") as f:
    mappings = dict(pickle.load(f))

app = Flask(__name__)
app.secret_key = "12345"


@app.route("/", methods=["GET"])
def search_page():
    return render_template("search.html")


@app.route("/results", methods=["POST"])
def results_post():
    query = request.form.get("query")
    if query:
        session["results"] = single_search(query)
        return redirect(url_for("results_get"))
    return redirect("/")


@app.route("/results", methods=["GET"])
def results_get():
    results = session.get("results")
    return render_template("results.html", results=results)


if __name__ == "__main__":
    app.run(debug=True)
