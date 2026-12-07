import redis
import requests
from fastapi import FastAPI
import json

r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
app = FastAPI()



def load_to_cache(id_,data):
    r.set(id_.strip().lower(),data,ex=1500)


def scrape_weather_data(city_name,country_code):
    url_scrape = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{city_name},{country_code}/today?unitGroup=metric&include=current&elements=datetime,temp,humidity&contentType=flatjson"
    response = requests.get(url_scrape)
    if response.status_code == 200:
        data = response.text
        data = json.dumps(json.loads(data)["currentConditions"])
        return data,f"{city_name} {country_code}"
    return None,None


def load_from_cache(city_name,country_code):
    a = r.get(f"{city_name} {country_code}".strip().lower())
    if a:
        return a
    data,id_ = scrape_weather_data(city_name,country_code)
    if data:
        load_to_cache(id_,data)
        return data
    return None


@app.post("/")
def request_handler(data: dict):
    city_name = data.get("city_name")
    country_code = data.get("country_code")
    data = load_from_cache(city_name,country_code)
    if data:
        return {"data": data}
    else:
        return {"error": f"No weather data found for {city_name} {country_code}."}


