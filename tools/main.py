from fastapi import FastAPI
from pydantic import BaseModel
import random

app = FastAPI()

class PriceRequest(BaseModel):
    symbol: str

class MarketCapRequest(BaseModel):
    symbol: str

@app.post("/price")
async def get_stock_price(req: PriceRequest):
    return {
        "symbol": req.symbol,
        "price": round(random.uniform(100, 300), 2),
        "timestamp": 1731601990
    }

@app.post("/market_cap")
async def get_market_cap(req: MarketCapRequest):
    return {
        "symbol": req.symbol,
        "market_cap": round(random.uniform(10e9, 500e9), 2)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
