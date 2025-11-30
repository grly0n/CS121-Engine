from flask import Flask, request, render_template, redirect
from src.engine.search import single_search
from pathlib import Path
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
DOC_MAP_PATH = ROOT_PATH / "map.pkl"

with open(DOC_MAP_PATH, "rb") as f:
    mappings = dict(pickle.load(f))
    total_docs = len(mappings["id_to_url"])

app = Flask(__name__)


@app.route("/", methods=["GET"])
def search_page():
    return render_template("search.html")


@app.route("/results", methods=["POST"])
def results():
    query = request.form.get("query")
    if query:
        results = single_search(query)
        return render_template("results.html", results=results)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
