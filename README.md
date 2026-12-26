# ROAMLY – AI Trip Planner (Competition Upgrade)

This version builds on the original ROAMLY idea and adds:
- AI itinerary generation through a secure Python backend (when an API key is configured)
- Live current weather and a 3-day forecast using Open-Meteo
- Google Maps destination route links
- Hotel search links through Google Maps
- Expense tracker saved in browser Local Storage
- Saved journeys and print/PDF support
- Responsive web interface

## Important: AI setup

The app does **not** contain an API key. You must provide your own key privately.

1. Install Python 3.10 or newer.
2. Open this project folder in File Explorer.
3. In the folder address bar, type `cmd` and press Enter.
4. Run:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. Make a copy of `.env.example` and rename the copy to `.env`.
6. Open `.env` in Notepad and paste your API key after `OPENAI_API_KEY=`.
7. Save the file. Do not share the key or upload `.env` to GitHub.
8. Start the application:

   ```bash
   python app.py
   ```

9. Open `http://127.0.0.1:5000` in Chrome.

If no API key is configured, the app runs in **Demo mode** and displays a sample itinerary. Weather requires an internet connection.

## API key and costs

OpenAI API access is separate from a ChatGPT subscription and may incur usage charges. Check your API account and billing before using it. The key stays on the Python server and is not placed in browser JavaScript.

## Hosting

GitHub Pages can host only the static front end; it cannot run this Python backend. To use live AI and weather online, deploy the Flask app to a Python-capable host (for example, Render or Railway), set `OPENAI_API_KEY` as a private environment variable in that host's dashboard, and deploy the whole project. Do not put the key in public source files.

## What is live and what is not

- AI itinerary: live only after you configure a valid OpenAI API key.
- Weather: live Open-Meteo data when internet/service is available.
- Maps: opens Google Maps search/route pages.
- Hotels: opens a Google Maps hotel search; this is not a booking integration or live hotel inventory.
- Budget: the app collects user expenses; it does not yet verify live travel prices.
- Saved journeys and expenses: stored locally in the current browser, not synced between devices.

## Presentation note

Describe this honestly as an upgraded prototype. Demonstrate the working features and explain which services need account keys or further integrations.
