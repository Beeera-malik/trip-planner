import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__, static_folder="static", template_folder="templates")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/itinerary")
def itinerary():
    data = request.get_json(force=True)
    destination = (data.get("destination") or "").strip()
    dates = (data.get("dates") or "").strip()
    days = max(1, min(int(data.get("days") or 3), 14))
    budget = (data.get("budget") or "Flexible").strip()
    interests = (data.get("interests") or "sightseeing").strip()
    travellers = (data.get("travellers") or "1").strip()
    pace = (data.get("pace") or "Balanced").strip()

    if not destination:
        return jsonify({"error": "Please enter a destination."}), 400

    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            prompt = f"""
Create a practical {days}-day travel itinerary for {destination}.
Travel dates: {dates or 'not specified'}.
Travellers: {travellers}. Budget: {budget}. Interests: {interests}. Pace: {pace}.
Return clear, useful day-by-day suggestions. Include a short morning, afternoon and evening plan
for each day, practical travel tips, and a brief note that opening hours and availability should
be checked before travelling. Do not invent confirmed bookings, live prices, or real-time availability.
Keep recommendations realistic and mention when details need verification.
"""
            response = client.responses.create(
                model=OPENAI_MODEL,
                input=prompt
            )
            return jsonify({
                "itinerary": response.output_text,
                "mode": "AI-generated",
                "notice": "AI suggestions are not bookings. Confirm opening hours, transport and availability before travel."
            })
        except Exception as exc:
            app.logger.exception("AI itinerary generation failed")
            return jsonify({
                "error": "The AI service could not respond. Check your API key, model setting, internet connection, and API account.",
                "details": str(exc)[:240]
            }), 502

    # Demonstration mode when no API key is configured.
    demo = []
    for day in range(1, days + 1):
        if day == 1:
            plan = "Arrival, check-in, explore the nearby area, and have a relaxed local dinner."
        elif day == days:
            plan = "Visit a nearby attraction, buy local souvenirs, and prepare for departure."
        else:
            plan = f"Explore a main attraction related to {interests}, take a break for local food, and visit another nearby point of interest."
        demo.append(f"DAY {day}\nMorning: Start with a suitable local activity.\nAfternoon: {plan}\nEvening: Enjoy dinner and review the next day's plan.")
    return jsonify({
        "itinerary": "\n\n".join(demo),
        "mode": "Demo mode",
        "notice": "This is a sample plan made without a live AI connection. Add an OpenAI API key to enable AI-generated itineraries."
    })

@app.get("/api/weather")
def weather():
    place = (request.args.get("place") or "").strip()
    if not place:
        return jsonify({"error": "Enter a destination first."}), 400
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": place, "count": 1, "language": "en", "format": "json"},
            timeout=12
        )
        geo.raise_for_status()
        results = geo.json().get("results") or []
        if not results:
            return jsonify({"error": "Could not find that place. Try a city or town name."}), 404
        loc = results[0]
        forecast = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": loc["latitude"],
                "longitude": loc["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "forecast_days": 3,
                "timezone": "auto"
            },
            timeout=12
        )
        forecast.raise_for_status()
        payload = forecast.json()
        current = payload.get("current", {})
        return jsonify({
            "place": ", ".join(x for x in [loc.get("name"), loc.get("admin1"), loc.get("country")] if x),
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "wind": current.get("wind_speed_10m"),
            "precipitation": current.get("precipitation"),
            "daily": payload.get("daily", {}),
            "source": "Open-Meteo"
        })
    except requests.RequestException:
        return jsonify({"error": "Weather service is temporarily unavailable. Please try again."}), 502

if __name__ == "__main__":
    app.run(debug=True, port=int(os.getenv("PORT", "5000")))
