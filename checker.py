
import os
import re
import html
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv()

# ==========================================
# GEMINI: PRIMARY AI PROVIDER
# ==========================================

API_KEY = os.getenv("FACT_CHECK_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None


# ==========================================
# OPENROUTER: BACKUP AI PROVIDER
# ==========================================

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

backup_client = (
    OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        timeout=30.0,
        max_retries=0
    )
    if OPENROUTER_API_KEY
    else None
)


# ==========================================
# GOOGLE NEWS SEARCH
# ==========================================

def search_news(news):
    """Retrieve recent articles from Google News RSS."""

    query = urllib.parse.quote(news)

    url = (
        "https://news.google.com/rss/search?q="
        + query
        + "&hl=en-IN&gl=IN&ceid=IN:en"
    )

    articles = []

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=15) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)

        for item in root.findall(".//item")[:6]:

            title = item.findtext("title", "No title")
            link = item.findtext("link", "")
            description = item.findtext("description", "")
            pub_date = item.findtext(
                "pubDate",
                "Date unavailable"
            )

            source_element = item.find("source")

            publisher = (
                source_element.text
                if source_element is not None
                else "Publisher unavailable"
            )

            description = re.sub(
                r"<[^>]+>",
                " ",
                description
            )

            description = html.unescape(description)

            description = re.sub(
                r"\s+",
                " ",
                description
            ).strip()

            articles.append({
                "title": title,
                "publisher": publisher,
                "date": pub_date,
                "description": description,
                "link": link
            })

        print(
            "NEWS ARTICLES FOUND:",
            len(articles),
            flush=True
        )

    except Exception as e:
        print(
            "News search error:",
            repr(e),
            flush=True
        )

    return articles


# ==========================================
# AI RESPONSE: GEMINI + OPENROUTER
# ==========================================

def get_ai_response(prompt):
    """Try Gemini first, then OpenRouter as backup."""

    # TRY GEMINI FIRST

    if client:

        try:
            print("Trying Gemini...", flush=True)

            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt
            )

            text = response.text or ""

            if text.strip():

                print(
                    "AI PROVIDER: Gemini",
                    flush=True
                )

                return text

            print(
                "Gemini returned an empty response.",
                flush=True
            )

        except Exception as e:

            print(
                "Gemini API error:",
                repr(e),
                flush=True
            )

    else:
        print(
            "Gemini API key not configured.",
            flush=True
        )

    # TRY OPENROUTER IF GEMINI FAILS

    if backup_client:

        try:
            print(
                "Trying OpenRouter backup...",
                flush=True
            )

            response = backup_client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            text = response.choices[0].message.content or ""

            if text.strip():

                print(
                    "AI PROVIDER: OpenRouter",
                    flush=True
                )

                print(
                    "MODEL USED:",
                    response.model,
                    flush=True
                )

                return text

            print(
                "OpenRouter returned an empty response.",
                flush=True
            )

        except Exception as e:

            print(
                "OpenRouter API error:",
                repr(e),
                flush=True
            )

    else:
        print(
            "OpenRouter API key not configured.",
            flush=True
        )

    raise Exception(
        "Both Gemini and OpenRouter are unavailable."
    )


# ==========================================
# MAIN NEWS CHECKER
# ==========================================

def check_news(news):

    result = "NEEDS VERIFICATION"

    explanation = (
        "There is not enough evidence to assess this statement."
    )

    ai_analysis = (
        "AI analysis is currently unavailable."
    )

    sources = []

    # CHECK API KEYS

    if not client and not backup_client:

        print(
            "ERROR: No AI API keys found.",
            flush=True
        )

        return (
            result,
            explanation,
            [],
            ai_analysis,
            sources
        )

    try:

        # SEARCH GOOGLE NEWS

        print(
            "Searching Google News...",
            flush=True
        )

        articles = search_news(news)

        # PREPARE ARTICLE INFORMATION

        if articles:

            article_text = ""

            for i, article in enumerate(articles, 1):

                article_text += f"""
ARTICLE {i}

Title: {article['title']}
Publisher: {article['publisher']}
Date: {article['date']}
Description: {article['description']}
"""

        else:

            article_text = (
                "No relevant news articles were retrieved."
            )

        # ==================================
        # AI ANALYSIS PROMPT
        # ==================================

        prompt = f"""
You are the AI analysis engine for VeriNews.

Assess the following claim using the retrieved articles.

ORIGINAL CLAIM:
{news}

RETRIEVED NEWS ARTICLES:
{article_text}

VERDICT OPTIONS:

Choose exactly one:

LIKELY TRUE
LIKELY FALSE
NEEDS VERIFICATION

VERDICT RULES:

1. Choose LIKELY TRUE when credible, relevant evidence
consistently supports the main claim.

2. Choose LIKELY FALSE when credible evidence directly
contradicts the main claim.

3. Choose NEEDS VERIFICATION when evidence is insufficient,
unrelated, or conflicting.

4. Do not demand primary documents for every well-established
historical event.

5. Do not choose NEEDS VERIFICATION merely because articles
discuss an event retrospectively.

6. Do not treat unrelated articles as evidence.

7. Repeated reporting of the same unsupported claim does not
automatically make it true.

8. Distinguish lack of evidence from evidence that a claim
is false.

9. Assess the main claim rather than rejecting it because of
minor wording differences.

10. Never invent facts, sources, or article contents.

11. If no useful articles are retrieved, choose
NEEDS VERIFICATION unless other available evidence
justifies a different verdict.

12. Distinguish what the articles directly establish from
what they merely suggest. Do not claim that evidence
establishes more than it actually says.

SOURCE CREDIBILITY REVIEW:

Assess:

- Whether publishers are identifiable.
- Whether they are relevant to the subject.
- Whether articles provide actual evidence or merely
repeat claims.
- Whether publication dates are appropriate.
- Whether independent reporting supports the claim.
- What limitations remain.

Do not automatically describe every publisher as reliable.

Do not claim independent confirmation when articles rely
on the same original announcement.

RESPONSE FORMAT:

VERDICT: [LIKELY TRUE / LIKELY FALSE / NEEDS VERIFICATION]

EXPLANATION:
Give a short, direct reason for the verdict.

AI ANALYSIS:
Explain the claim, retrieved articles, supporting or
contradicting evidence, and missing information.

SOURCE CREDIBILITY REVIEW:
Discuss publisher identity, relevance, evidence quality,
dates, independent confirmation, and limitations.

Keep the analysis clear and concise.
Do not invent evidence.
"""

        # SEND TO AI

        print(
            "Sending claim and articles to AI...",
            flush=True
        )

        text = get_ai_response(prompt)

        print(
            "AI response:",
            text,
            flush=True
        )

        # ==================================
        # EXTRACT VERDICT
        # ==================================

        verdict_match = re.search(
            r"VERDICT\s*:\s*(LIKELY TRUE|LIKELY FALSE|NEEDS VERIFICATION)",
            text,
            re.IGNORECASE
        )

        if verdict_match:

            result = verdict_match.group(1).upper()

        # ==================================
        # EXTRACT EXPLANATION
        # ==================================

        explanation_match = re.search(
            r"EXPLANATION\s*:\s*(.*?)(?=AI ANALYSIS\s*:|SOURCE CREDIBILITY REVIEW\s*:|$)",
            text,
            re.IGNORECASE | re.DOTALL
        )

        if explanation_match:

            explanation = (
                explanation_match.group(1).strip()
            )

        # ==================================
        # EXTRACT AI ANALYSIS
        # ==================================

        analysis_match = re.search(
            r"AI ANALYSIS\s*:\s*(.*)",
            text,
            re.IGNORECASE | re.DOTALL
        )

        if analysis_match:

            ai_analysis = (
                analysis_match.group(1).strip()
            )

        print(
            "FINAL VERDICT:",
            result,
            flush=True
        )

    except Exception as e:

        print(
            "AI analysis error:",
            repr(e),
            flush=True
        )

        explanation = (
            "Both AI analysis services are temporarily unavailable."
        )

        ai_analysis = (
            "Please try again later. News articles may have been "
            "retrieved, but the AI assessment could not be completed."
        )

    return (
        result,
        explanation,
        [],
        ai_analysis,
        sources
    )