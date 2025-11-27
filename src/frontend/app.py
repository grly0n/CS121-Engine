from flask import Flask, request, render_template
from src.engine.search import single_search

app = Flask(__name__)


@app.route("/", methods=["GET"])
def search_page():
    return render_template("search.html")


@app.route("/results", methods=["POST"])
def results():
    query = request.form.get("query")
    if query:
        result_text = single_search(query)
        return render_template("results.html", results=result_text)
    else:
        return render_template("results.html", result="No results found")


if __name__ == "__main__":
    app.run()
