from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
import pandas as pd
import random
from db import log_prediction, get_history

app = Flask(__name__)

model = joblib.load('model/aqi_model.pkl')
scaler = joblib.load('model/scaler.pkl')

feature_names = ['PM2_5', 'PM10', 'NO2', 'CO', 'Temperature', 'Humidity']


def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good", "#00e400"
    elif aqi <= 100:
        return "Moderate", "#dddd00"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "#ff7e00"
    elif aqi <= 200:
        return "Unhealthy", "#ff0000"
    elif aqi <= 300:
        return "Very Unhealthy", "#8f3f97"
    else:
        return "Hazardous", "#7e0023"


def run_prediction(pm25, pm10, no2, co, temperature, humidity):
    features = pd.DataFrame(
        [[pm25, pm10, no2, co, temperature, humidity]],
        columns=feature_names
    )
    features_scaled = scaler.transform(features)
    prediction = model.predict(features_scaled)[0]
    category, color = get_aqi_category(prediction)
    return round(float(prediction), 2), category, color


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/history')
def history_page():
    return render_template('history.html')


@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.get_json()
    pm25 = float(data['pm25'])
    pm10 = float(data['pm10'])
    no2 = float(data['no2'])
    co = float(data['co'])
    temperature = float(data['temperature'])
    humidity = float(data['humidity'])

    aqi, category, color = run_prediction(pm25, pm10, no2, co, temperature, humidity)

    log_prediction({
        'pm25': pm25, 'pm10': pm10, 'no2': no2, 'co': co,
        'temperature': temperature, 'humidity': humidity,
        'aqi': aqi, 'category': category
    }, source='manual')

    return jsonify({'aqi': aqi, 'category': category, 'color': color})


@app.route('/api/live', methods=['GET'])
def live_data():
    # Simulates a live incoming reading from an IoT sensor node.
    # Replace this with real hardware data via /api/sensor-data (see hardware/ folder).
    pm25 = round(random.uniform(10, 250), 2)
    pm10 = round(pm25 + random.uniform(5, 80), 2)
    no2 = round(random.uniform(5, 120), 2)
    co = round(random.uniform(0.1, 8), 2)
    temperature = round(random.uniform(15, 40), 2)
    humidity = round(random.uniform(30, 85), 2)

    aqi, category, color = run_prediction(pm25, pm10, no2, co, temperature, humidity)

    log_prediction({
        'pm25': pm25, 'pm10': pm10, 'no2': no2, 'co': co,
        'temperature': temperature, 'humidity': humidity,
        'aqi': aqi, 'category': category
    }, source='sensor_sim')

    return jsonify({
        'pm25': pm25, 'pm10': pm10, 'no2': no2, 'co': co,
        'temperature': temperature, 'humidity': humidity,
        'aqi': aqi, 'category': category, 'color': color
    })


@app.route('/api/sensor-data', methods=['POST'])
def receive_sensor_data():
    """Endpoint for a real ESP32 (or any IoT device) to POST live sensor readings."""
    data = request.get_json()

    # Basic validation - reject obviously bad readings from a misbehaving sensor
    try:
        pm25 = float(data['pm25'])
        pm10 = float(data['pm10'])
        no2 = float(data['no2'])
        co = float(data['co'])
        temperature = float(data['temperature'])
        humidity = float(data['humidity'])
    except (KeyError, ValueError, TypeError):
        return jsonify({'status': 'error', 'message': 'Invalid or missing fields'}), 400

    if pm25 < 0 or pm10 < 0 or no2 < 0 or co < 0:
        return jsonify({'status': 'error', 'message': 'Negative pollutant values rejected'}), 400

    aqi, category, color = run_prediction(pm25, pm10, no2, co, temperature, humidity)

    log_prediction({
        'pm25': pm25, 'pm10': pm10, 'no2': no2, 'co': co,
        'temperature': temperature, 'humidity': humidity,
        'aqi': aqi, 'category': category
    }, source='real_hardware')

    return jsonify({'status': 'success', 'aqi': aqi, 'category': category, 'color': color})


@app.route('/api/history', methods=['GET'])
def history():
    return jsonify(get_history(50))


if __name__ == '__main__':
    # host='0.0.0.0' lets a real ESP32 on the same Wi-Fi network reach this server
    app.run(host='0.0.0.0', port=5000, debug=True)
