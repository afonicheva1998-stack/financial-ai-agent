from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc # Добавили desc
from .database import engine, Base, get_db
from .models import CurrencyRate
from .services import fetch_currency_rate, save_rate_to_db, analyze_rates
from .schemas import CurrencyRateResponse

app = FastAPI(title="Financial AI Agent")
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.post("/update-rate", response_model=CurrencyRateResponse)
async def update_rate(db: AsyncSession = Depends(get_db)):
    try:        
        current_price = await fetch_currency_rate()       
        new_record = await save_rate_to_db(db, current_price)
        return new_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics")
async def get_analytics(db: AsyncSession = Depends(get_db)):
   
    result = await db.execute(
        select(CurrencyRate).order_by(desc(CurrencyRate.id)).limit(10)
    )
    rates = result.scalars().all()
    
    if not rates:
        return {"message": "Сначала добавьте данные через POST /update-rate"}    
    data_for_pandas = [
        {"rate": r.rate, "timestamp": r.timestamp} for r in rates    
        ]
    
    data_for_pandas.reverse()    
    report = analyze_rates(data_for_pandas)
    return report