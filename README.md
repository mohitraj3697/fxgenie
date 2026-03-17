# live exchange

just a simple, minimal currency converter that works with natural language queries like "10 usd to inr". instead of filling out a bunch of form fields, you just type what you want and it figures it out using groq.

## how it works

- **frontend**: built with react (vite). it's just a single query box (textarea) centered on the page. it sends the raw text to the backend.
- **backend**: fastapi server that uses langchain + groq (llama-3.3-70b-versatile) to parse your string into structured data (amount, from, to). 
- **rates**: once the query is parsed, it hits the exchangerate-api to get real-time conversion factors.

## tech stack

- **frontend**: react, vanilla css (no frameworks, just black and white vibes)
- **backend**: fastapi, langchain, requests
- **llm**: groq (for natural language parsing)

## setting up

you'll need to install dependencies first. 

### 1. backend
make sure you have your `.env` ready with `EXCHANGE_API_KEY` and `GROQ_API_KEY`.

```bash
# install python stuff
pip install fastapi uvicorn requests python-dotenv langchain-groq langchain-core

# start the api
uvicorn main:app --port 8000 --reload
```

### 2. frontend
```bash
cd frontend
npm install
npm run dev
```

go to `http://localhost:5173` and you're good.

## styling notes
kept it strictly black and white. it's centered, bold, and minimal. if you're in light mode, the focus stays white so it doesn't look weird.

## built by
MOHIT.
