from flask import Flask, render_template, request, jsonify, session
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import quote_plus

app = Flask(__name__)
app.secret_key = "search-verify-answer-session-key"

# ================= CONFIG =================
import os
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

OFFICIAL_DOMAINS = ["ac.in", "edu", "jdcoem"]

# ================= SEARCH =================
def web_search(query):
    try:
        url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=6)
        soup = BeautifulSoup(r.text, "html.parser")

        results = []
        for res in soup.select(".result")[:5]:
            link = res.find("a", class_="result__a")
            snippet = res.find("a", class_="result__snippet")
            if link and snippet:
                results.append({
                    "url": link["href"],
                    "text": snippet.get_text()
                })
        return results
    except:
        return []

# ================= VERIFY =================
def verify_sources(results, query):
    verified = []
    q_words = query.lower().split()

    for r in results:
        url = r["url"].lower()
        text = r["text"].lower()

        if not any(d in url for d in OFFICIAL_DOMAINS):
            continue
        if not any(w in text for w in q_words):
            continue

        verified.append(r)

    return verified

# ================= FACT EXTRACTION =================
def extract_facts(msg):
    facts = {}
    m = re.search(r"\b(my name is|i am|iam)\s+([a-zA-Z]+)", msg, re.I)
    if m:
        facts["name"] = m.group(2).capitalize()
    return facts

# ================= HOME =================
@app.route("/")
def home():
    session.setdefault("history", [])
    session.setdefault("facts", {})
    return render_template("index.html")

# ================= ASK =================
@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    query = data.get("question", "").strip()
    if not query:
        return jsonify({"answer": "Please ask a question."})

    # ---- extract & store facts ----
    facts = session.get("facts", {})
    facts.update(extract_facts(query))
    session["facts"] = facts

    # ---- search & verify ----
    search_results = web_search(query)
    verified = verify_sources(search_results, query)

    # ---- memory context ----
    memory_context = ""
    if "name" in facts:
        memory_context += f"The user's name is {facts['name']}.\n"

    # ---- prompt (FULL RULE SET) ----
    if verified:
        context = "\n".join(
            f"- {v['text']} (Source: {v['url']})"
            for v in verified
        )
    else:
        context = "None"

    prompt = f"""
You are an intelligent, reliable conversational assistant designed to behave like ChatGPT.

CORE RULES:
- Use recent conversation context.
- Resolve pronouns and follow-ups automatically.
- Understand misspelled, informal, or mixed-language input silently.
- Never mention spelling or grammar issues.
- Do not hallucinate names, dates, or roles.
- Prefer verified information when available.
- If unsure, say so clearly and politely.

MEMORY FACTS:
{memory_context if memory_context else "None"}

VERIFIED INFORMATION:
{context}

USER QUESTION:
{query}

Answer naturally and concisely.
"""

    history = session.get("history", [])
    history.append({"role": "user", "content": prompt})
    history = history[-12:]

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": history,
        "temperature": 0.2
    }

    r = requests.post(GROQ_URL, headers=HEADERS, json=payload, timeout=10)
    r.raise_for_status()

    answer = r.json()["choices"][0]["message"]["content"]
    history.append({"role": "assistant", "content": answer})
    session["history"] = history

    return jsonify({
        "answer": answer,
        "sources": verified,
        "facts": facts
    })

# ================= CLEAR =================
@app.route("/clear", methods=["POST"])
def clear():
    session.clear()
    return jsonify({"status": "cleared"})

# ================= RUN =================
# DO NOT run app.run() on Vercel
app = app

