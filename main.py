import json
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
import uvicorn
import os

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
}

@app.get("/")
def get_product_data(barcode: str = Query(..., description="Штрих-код товара")):
    try:
        url = f"http://dietagram.com/barcodes/{barcode}"
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 403:
            return {"product_name": "Ошибка: Сайт заблокировал доступ (403 Forbidden)"}
        if response.status_code != 200:
            return {"product_name": f"Ошибка сайта: код {response.status_code}"}

        soup = BeautifulSoup(response.text, 'html.parser')
        script_tag = soup.find('script', id='__NEXT_DATA__')
        if not script_tag:
            return {"error": "Данные не найдены"}
        #Загружаем содержимое как JSON
        json_data = json.loads(script_tag.string)
        # Достаем объект блюда (идем по пути в структуре JSON)
        # Путь: props -> pageProps -> dishes -> dishes (список)
        try:
            dish = json_data['props']['pageProps']['dishes']['dishes'][0]
            return {
                "product_name": dish.get("name"),
                "calories": int(dish.get("caloric", 0)),
                "protein": float(dish.get("protein", 0)),
                "fat": float(dish.get("fat", 0)),
                "carbs": float(dish.get("carbon", 0)),  # В JSON поле называется 'carbon'
                "barcode": barcode
            }
        except (KeyError, IndexError):
            return {"error": "Информация о товаре отсутствует в базе"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run(app, host="0.0.0.0", port=port)



