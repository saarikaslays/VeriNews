
from flask import Flask, render_template, request
from checker import check_news

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    explanation = None
    matches = []
    news = ""

    if request.method == "POST":
        news = request.form.get("news", "")

        if news.strip():
            result, explanation, matches = check_news(news)

    return render_template(
        "index.html",
        result=result,
        explanation=explanation,
        matches=matches,
        news=news
    )
@app.route("/quiz")
def quiz():
    return render_template("quiz.html")
@app.route("/learn")
def learn():
    return render_template("learn.html")
@app.route("/faq")
def faq():
    return render_template("faq.html")
if __name__ == "__main__":
    app.run(debug=True)
