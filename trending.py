
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


def get_trending_news():

    categories = {
        "India": "India news",
        "World": "world news",
        "Science & Technology": "science technology news"
    }

    all_articles = []

    for category, query in categories.items():

        encoded_query = urllib.parse.quote(query)

        url = (
            "https://news.google.com/rss/search?q="
            + encoded_query
            + "+when:1d&hl=en-IN&gl=IN&ceid=IN:en"
        )

        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(request, timeout=15) as response:
                root = ET.fromstring(response.read())

            for item in root.findall(".//item")[:6]:

                source = item.find("source")

                all_articles.append({
                    "category": category,
                    "title": item.findtext("title", "No title"),
                    "publisher": (
                        source.text if source is not None
                        else "Publisher unavailable"
                    ),
                    "date": item.findtext("pubDate", "Date unavailable"),
                    "link": item.findtext("link", "")
                })

        except Exception as e:
            print(f"{category} news error:", repr(e))

    return all_articles
