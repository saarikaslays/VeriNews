
import os
import time

from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv()

# Gemini: primary AI provider
API_KEY = os.getenv("FACT_CHECK_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# OpenRouter: backup AI provider
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

backup_client = (
    OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )
    if OPENROUTER_API_KEY
    else None
)


def compare_claims(report_one, report_two):

    if not client and not backup_client:
        return "Comparison service is unavailable. Please check the API keys."

    prompt = f"""
You are the Claim Comparison engine for VeriNews.

Compare the following two reports about the same event.

REPORT ONE:
{report_one}

REPORT TWO:
{report_two}

Analyse them carefully.

1. POINTS OF AGREEMENT
List the important facts or details that both reports share.

2. KEY DIFFERENCES
Explain where the reports differ in their information,
wording, dates, numbers or descriptions.

3. EVIDENCE AND SOURCES
Discuss what evidence each report provides.
Do not assume either report is reliable just because it
sounds convincing.

4. WHAT NEEDS VERIFICATION
Identify claims or details that cannot be confirmed
from the information provided.

5. OVERALL COMPARISON
Choose exactly one:
- MOSTLY CONSISTENT
- SIGNIFICANT DIFFERENCES
- NEEDS MORE VERIFICATION

Explain why you selected it.

IMPORTANT RULES:
- Do not invent facts or sources.
- Do not assume the longer report is more accurate.
- Different wording does not automatically mean a factual conflict.
- Distinguish confirmed information from unsupported claims.
- Do not declare either report true or false without sufficient evidence.
- Do not claim independent verification unless evidence is provided.
- Keep the response clear and easy to understand.
"""

    # Try Gemini first
    if client:
        for attempt in range(3):
            try:
                print("Trying Gemini for comparison...", flush=True)

                response = client.models.generate_content(
                    model="gemini-3.1-flash-lite",
                    contents=prompt
                )

                text = response.text or ""

                if text.strip():
                    print("COMPARISON PROVIDER: Gemini", flush=True)
                    return text

                print("Gemini returned an empty response.", flush=True)
                break

            except Exception as e:
                print("GEMINI COMPARISON ERROR:", repr(e), flush=True)

                if "503" in str(e) and attempt < 2:
                    print("Gemini is busy. Retrying...", flush=True)
                    time.sleep(3)
                    continue

                break

    # Try OpenRouter if Gemini fails
    if backup_client:
        try:
            print("Trying OpenRouter comparison backup...", flush=True)

            response = backup_client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            text = response.choices[0].message.content or ""

            if text.strip():
                print("COMPARISON PROVIDER: OpenRouter", flush=True)
                print("MODEL USED:", response.model, flush=True)
                return text

            print("OpenRouter returned an empty response.", flush=True)

        except Exception as e:
            print("OPENROUTER COMPARISON ERROR:", repr(e), flush=True)

    return (
        "The comparison service is temporarily unavailable. "
        "Both AI providers may be experiencing issues. "
        "Please try again later."
    )
