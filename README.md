# Nova — Web-Grounded Chat Assistant

A premium, web‑grounded chatbot UI powered by Flask, Groq, and SerpAPI. It supports web search when needed, a clean modern interface, and short or detailed responses.

**Live demo:** https://grok-chat-system.vercel.app/

![Nova UI](image.png)

## Highlights
- Premium dark UI with glassmorphism and micro‑interactions
- Web search toggle and response detail toggle
- Chat / Code / Sources tabs inside each response
- Clickable source chips
- Mobile‑responsive layout

## Tech Stack
- Flask
- Groq API
- SerpAPI (Google Search)
- Vanilla HTML/CSS/JS

## Local Setup
1. Create a virtual environment and install dependencies
2. Set environment variables
3. Run the app

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

```
set GROQ_API_KEY=your_key
set SERP_API_KEY=your_key
set FLASK_SECRET_KEY=your_secret
```

```
python app.py
```

Open http://127.0.0.1:5000

## Deploy on Vercel
1. Import the repository in Vercel
2. Set environment variables in Vercel:
   - GROQ_API_KEY
   - SERP_API_KEY
   - FLASK_SECRET_KEY
3. Deploy

## Notes
- Memory is stored locally in development and in‑memory on Vercel.
- If web search is enabled and SerpAPI has no results, the app returns a safe fallback.
