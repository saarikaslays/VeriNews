
from flask import Flask, render_template, request
from checker import check_news
from trending import get_trending_news
from comparison import compare_claims

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    explanation = None
    news = ""
    ai_analysis = None
    sources = []

    if request.method == "POST":
        news = request.form.get("news", "")

        if news.strip():
            result, explanation, matches, ai_analysis, sources = check_news(news)

            print("VERDICT:", result, flush=True)
            print("AI ANALYSIS:", ai_analysis, flush=True)

    return render_template(
        "index.html",
        result=result,
        explanation=explanation,
        news=news,
        ai_analysis=ai_analysis,
        sources=sources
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


@app.route("/trending")
def trending():
    articles = get_trending_news()
    return render_template("trending.html", articles=articles)


@app.route("/comparison", methods=["GET", "POST"])
def comparison():

    result = None
    report_one = ""
    report_two = ""

    if request.method == "POST":
        report_one = request.form.get("report_one", "").strip()
        report_two = request.form.get("report_two", "").strip()

        if report_one and report_two:
            result = compare_claims(report_one, report_two)

    return render_template(
        "comparison.html",
        result=result,
        report_one=report_one,
        report_two=report_two
    )


if __name__ == "__main__":
    app.run(debug=True)
