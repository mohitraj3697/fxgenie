from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

app = FastAPI()

#enable cors for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#keys from .env
api_key = os.getenv("EXCHANGE_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

#setup llm for parsing
llm = ChatGroq(
    model="llama-3.3-70b-versatile", #using a standard groq model
    temperature=0,
    groq_api_key=groq_api_key
)

class QueryRequest(BaseModel):
    query: str

@app.post("/query")
async def handle_query(request: QueryRequest):
    if not groq_api_key:
        raise HTTPException(status_code=500, detail="Groq API key missing")

    #prompt to extract currency info
    system_msg = SystemMessage(content="""
      You are a currency parsing assistant. 
      Extract 'amount' (float), 'from_currency' (3-letter code), and 'to_currency' (3-letter code) from the user's query.
      Respond ONLY with a raw JSON object like: {"amount": 10.0, "from": "USD", "to": "INR"}
    """)
    
    try:
        #get extraction from llm
        response = llm.invoke([system_msg, HumanMessage(content=request.query)])
        data = json.loads(response.content)
        
        amount = data.get("amount")
        base = data.get("from")
        target = data.get("to")

        if not all([amount, base, target]):
            raise ValueError("Could not parse query fully")

        #now call exchange rate api
        url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{base}/{target}"
        ex_res = requests.get(url)
        ex_data = ex_res.json()

        if ex_res.status_code != 200 or ex_data.get("result") == "error":
            return {"error": "Conversion failed", "details": ex_data}

        rate = ex_data.get("conversion_rate")
        converted = amount * rate

        return {
            "amount": amount,
            "from": base,
            "to": target,
            "result": round(converted, 2),
            "rate": rate
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Query error: {str(e)}")

#keeping the old convert endpoint just in case
class ConversionRequest(BaseModel):
    base_currency: str
    target_currency: str
    amount: float

@app.post("/convert")
async def convert_currency(request: ConversionRequest):
    url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{request.base_currency}/{request.target_currency}"
    res = requests.get(url)
    data = res.json()
    if res.status_code == 200:
        return {"result": request.amount * data.get("conversion_rate")}
    raise HTTPException(status_code=400, detail="Conversion failed")
