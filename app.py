#
#/home/pi/dashboard/events/ on the pi for the event snapshots
#pip install obd
#

from flask import Flask, jsonify, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import subprocess
import json
import os
from datetime import datetime
import requests
from OBD_Reader import start_obd_reader, latest_obd
from threading import Thread
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("APP_SECRET_KEY")

PASSWORD_HASH = os.getenv("PASSWORD_HASH") 

EVENT_FOLDER = "/api/events"
os.makedirs(EVENT_FOLDER, exist_ok=True)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") 

@app.route("/api/obd")
def obd_api():
    return jsonify(latest_obd)

# Telegram Bot

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    try:
        requests.post(url, json=payload)
    except:
        pass

# Internet Connectivity Check

def is_online():
    try:
        subprocess.check_output(
            ["ping", "-c", "1", "-W", "1", "8.8.8.8"],
            stderr=subprocess.STDOUT
        )
        return True
    except:
        return False

@app.route("/api/status/internet")
def internet_status():
    return jsonify({"online": is_online()})


# Snap Shot Saver

def save_snapshot(error_message, gps_data, obd_data):
    event = {
        "timestamp": datetime.now().isoformat(),
        "error": error_message,
        "gps": gps_data,
        "obd": obd_data,
        "internet_online": is_online()
    }
    
    send_telegram(
        f"CRITICAL EVENT\n"
        f"Error: {error_message}\n"
        f"Time: {event['timestamp']}\n"
        f"GPS: {gps_data.get('lat')}, {gps_data.get('lon')}\n"
        f"Map: https://www.google.com/maps?q={gps_data.get('lat')},{gps_data.get('lon')}\n"
        f"RPM: {obd_data.get('rpm')}\n"
        f"Coolant: {obd_data.get('coolant_temp')}°C\n"
        f"Voltage: {obd_data.get('voltage')}V"
    )

    filename = f"{EVENT_FOLDER}/{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_event.json"

    with open(filename, "w") as f:
        json.dump(event, f, indent=4)

    return True


@app.route("/api/snapshot", methods=["POST"])
def snapshot_api():
    if not session.get("logged_in"):
        return jsonify({"error": "Not logged in"}), 403

    data = request.json
    save_snapshot(
        data.get("error", "Unknown error"),
        data.get("gps", {}),
        data.get("obd", {})
    )
    return jsonify({"status": "saved"})


#Login System

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if check_password_hash(PASSWORD_HASH, request.form["password"]):
            session["logged_in"] = True
            return redirect("/")
        return render_template("login.html", error="Incorrect password")

    return render_template("login.html")


#Main Dash

@app.route("/")
def index():
    if not session.get("logged_in"):
        return redirect("/login")
    return render_template("index.html")


#Run App

if __name__ == "__main__":
    Thread(target=start_obd_reader, daemon=True).start()
    app.run(debug=True, host="0.0.0.0")
