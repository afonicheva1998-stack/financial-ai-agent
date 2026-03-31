import httpx
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from .models import CurrencyRate

async def fetch_currency_rate():
    url = "https://www.cbr-xml-daily.ru/daily_json.js"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        
        # Получаем курс доллара
        usd_rate = data['Valute']['USD']['Value']
        return usd_rate

async def save_rate_to_db(db: AsyncSession, rate: float):
    new_rate = CurrencyRate(currency_pair="USD/RUB", rate=rate)
    db.add(new_rate)
    await db.commit()
    return new_rate

# А это маленькая "затравка" для Сбера — использование Pandas
def analyze_rates(rates_list):
    # Превращаем список объектов из БД в таблицу Pandas
    df = pd.DataFrame(rates_list)
    if not df.empty:
        return df['rate'].mean() # Считаем средний курс
    return 0
def get_ai_advice(df: pd.DataFrame):
    if len(df) < 2:
        return "Недостаточно данных для анализа. Нужно хотя бы 2 записи."
    
    # Берем последние две цены
    last_price = df.iloc[-1]['rate']
    prev_price = df.iloc[-2]['rate']
    
    diff = last_price - prev_price
    
    # Имитируем логику AI-агента
    if diff > 0.5:
        return f"⚠️ Резкий рост на {diff:.2f} руб. Рекомендую воздержаться от покупки валюты."
    elif diff < -0.5:
        return f"✅ Курс упал на {abs(diff):.2f} руб. Благоприятный момент для конвертации."
    else:
        return "Курс стабилен. Активных действий не требуется."

def analyze_rates(rates_list):
    df = pd.DataFrame(rates_list)
    if df.empty:
        return {"average": 0, "advice": "Нет данных"}
    
    avg = df['rate'].mean()
    advice = get_ai_advice(df) # Вызываем нашего "агента"
    
    return {
        "average": round(avg, 2),
        "advice": advice,
        "max_price": df['rate'].max(),
        "min_price": df['rate'].min()
    }