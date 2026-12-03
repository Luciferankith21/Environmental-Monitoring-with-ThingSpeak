import os
from dotenv import load_dotenv

load_dotenv()

CHANNEL_ID = os.getenv("THINGSPEAK_CHANNEL_ID", "").strip()
WRITE_API_KEY = os.getenv("THINGSPEAK_WRITE_API_KEY", "").strip()
READ_API_KEY = os.getenv("THINGSPEAK_READ_API_KEY", "").strip()
CHANNEL_PUBLIC = os.getenv("THINGSPEAK_CHANNEL_PUBLIC", "false").lower() == "true"

WRITE_URL = "https://api.thingspeak.com/update.json"
READ_URL = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json" if CHANNEL_ID else ""

DATA_DIR = "data"
CSV_PATH = os.path.join(DATA_DIR, "environmental_data.csv")
MODEL_DIR = "models"
