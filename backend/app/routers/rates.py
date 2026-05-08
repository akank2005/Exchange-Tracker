from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user
import httpx
from datetime import datetime

router = APIRouter(prefix="/rates", tags=["rates"])

FRANKFURTER_URL = "https://api.frankfurter.app"
COINGECKO_URL = "https://api.coingecko.com/api/v3"

CURRENCY_PAIRS = ["USD", "EUR", "GBP", "JPY", "CAD", "AUD"]
CRYPTO_PAIRS = ["bitcoin", "ethereum", "solana"]

async def fetch_fx_rates():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{FRANKFURTER_URL}/latest?from=USD&to=EUR,GBP,JPY,CAD,AUD",
                headers={"Accept": "application/json"},
                timeout=10.0,
                follow_redirects=True
            )
            if response.status_code != 200:
                print(f"Frankfurter error: {response.status_code}")
                return {}
            data = response.json()
            rates = {}
            for currency, rate in data["rates"].items():
                rates[f"USD/{currency}"] = rate
            return rates
        except Exception as e:
            print(f"Frankfurter fetch failed: {e}")
            return {}

async def fetch_crypto_rates():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{COINGECKO_URL}/simple/price?ids={','.join(CRYPTO_PAIRS)}&vs_currencies=usd",
                headers={"Accept": "application/json"},
                timeout=10.0,
                follow_redirects=True
            )
            if response.status_code != 200:
                print(f"CoinGecko error: {response.status_code}")
                return {}
            data = response.json()
            rates = {}
            for coin, values in data.items():
                rates[f"{coin.upper()}/USD"] = values["usd"]
            return rates
        except Exception as e:
            print(f"CoinGecko fetch failed: {e}")
            return {}

@router.get("/live")
async def get_live_rates(db: Session = Depends(get_db)):
    fx_rates = await fetch_fx_rates()
    crypto_rates = await fetch_crypto_rates()
    all_rates = {**fx_rates, **crypto_rates}

    if not all_rates:
        return {"rates": {}, "timestamp": datetime.utcnow(), "message": "Could not fetch rates, try again shortly"}

    for pair, rate in all_rates.items():
        db_rate = models.Rate(pair=pair, rate=rate, timestamp=datetime.utcnow())
        db.add(db_rate)
    db.commit()

    return {"rates": all_rates, "timestamp": datetime.utcnow()}

@router.get("/history/{pair}", response_model=list[schemas.RateResponse])
def get_rate_history(pair: str, db: Session = Depends(get_db)):
    # Replace hyphen with slash for URL friendliness
    pair = pair.replace("-", "/")
    rates = (
        db.query(models.Rate)
        .filter(models.Rate.pair == pair)
        .order_by(models.Rate.timestamp.desc())
        .limit(100)
        .all()
    )
    return rates