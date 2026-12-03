# Advanced Environmental Monitoring using ThingSpeak

Simulation-only IoT project. Python generates virtual temperature, humidity, pressure, simulated AQI and light readings. The simulator stores a local CSV backup and uploads each reading to ThingSpeak. The Streamlit dashboard reads cloud or local data and provides charts, statistics, threshold checks, Isolation Forest anomaly detection, and a Random Forest next-sample temperature demonstration.

## 1. Requirements
- Python 3.11 or 3.12
- ThingSpeak account and channel
- Internet connection

## 2. ThingSpeak channel
Create a channel with:
- Field 1: Temperature
- Field 2: Humidity
- Field 3: Pressure
- Field 4: Air Quality Index
- Field 5: Light Intensity

Copy Channel ID, Write API Key and Read API Key from the channel's API Keys tab.

For a private channel, supply the Read API Key. For a public channel, the Read API Key can be blank. Never publish your Write API Key.

## 3. Setup (Windows PowerShell)
```powershell
cd path\to\Environmental_Monitoring
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and enter your own ThingSpeak credentials.

## 4. Run the simulator
```powershell
python simulator.py --count 40 --interval 20
```
This sends 40 readings at 20-second intervals and takes about 13 minutes in total. For continuous operation:
```powershell
python simulator.py --interval 20
```
Stop with Ctrl+C. Each reading is also appended to `data/environmental_data.csv`.

If you want to test the dashboard before cloud setup, run the simulator without credentials. It will save local data only, then choose Local CSV backup in the dashboard.

## 5. Run the dashboard
Open a second terminal in the project folder, activate the same environment, then:
```powershell
streamlit run app.py
```
Streamlit prints a local URL, normally http://localhost:8501. Open it in your browser.

## 6. Recommended workflow
1. Create the ThingSpeak channel and configure its five fields.
2. Enter credentials in `.env`.
3. Start `python simulator.py --count 40 --interval 20`.
4. Confirm new entries appear in the ThingSpeak channel.
5. Start `streamlit run app.py` in a second terminal.
6. Select ThingSpeak Cloud in the dashboard.
7. Collect at least 26 valid readings before training the temperature model.
8. Export a CSV report using the dashboard download button.

## Notes
- ThingSpeak free channels have a minimum 15-second update interval; use 20 seconds here.
- The simulator intentionally creates occasional synthetic outliers so anomaly detection can be demonstrated.
- AQI is an illustrative simulated index, not a regulatory air-quality measurement.
- The Random Forest estimates the next simulated sample; it is not a validated real-world forecast.
- For a private channel, configure the Read API Key. A public channel can be read without it.
- Do not commit `.env` or share API keys.
