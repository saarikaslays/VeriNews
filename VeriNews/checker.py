
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

def check_news(news):

    keywords = [
        "shocking", "breaking", "miracle",
        "secret", "guaranteed", "forward",
        "urgent", "free", "unbelievable",
        "exposed", "100%", "everyone"
    ]

    news_lower = news.lower()

    matches = []

    for word in keywords:
        if word in news_lower:
            matches.append(word)

    match_count = len(matches)

    if match_count >= 4:
        result = "Likely Misleading"
        explanation = "Several sensational or attention-grabbing words were found."
    elif match_count >= 2:
        result = "Needs Verification"
        explanation = "Some suspicious language was found. Check reliable sources."
    else:
        result = "Fewer Warning Signs Found"
        explanation = "Few listed warning words were found, but this does not prove the news is true."

    # Create pie chart
    labels = ["Warning words found", "Other words"]
    values = [match_count, len(keywords) - match_count]

    plt.figure(figsize=(5, 5))
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title("News Analysis")
    plt.savefig("static/chart.png")
    plt.close()

    return result, explanation, matches
