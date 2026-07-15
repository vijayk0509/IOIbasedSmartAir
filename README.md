# Smart Air Quality Monitoring & Prediction System (IoT + ML)

An end-to-end system that predicts Air Quality Index (AQI) from pollutant and
weather readings using a machine learning model, with a live dashboard,
Oracle-backed history logging, and an optional real IoT hardware node.

## Architecture

```
[ ESP32 + Sensors ]  --HTTP POST-->  [ Flask Server ]  -->  [ Oracle DB ]
  (real hardware,                     - ML prediction        (history log)
   hardware/ folder)                  - REST API
                                       - Dashboard UI
[ Simulated data ]  ------------------^
  (built-in, for demo without hardware)
```

## Project Structure

```
SmartAirQualityMonitor/
├── dataset/
│   └── air_quality_data.csv       (generated)
├── model/
│   ├── aqi_model.pkl               (generated)
│   └── scaler.pkl                  (generated)
├── static/
│   └── style.css
├── templates/
│   ├── index.html
│   └── history.html
├── hardware/
│   └── esp32_sensor_node.ino       (real IoT device firmware)
├── generate_dataset.py
├── train_model.py
├── db.py
├── app.py
├── database_setup.sql
├── requirements.txt
└── README.md
```

## Setup (Software Only - No Hardware Needed)

1. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate      (Windows)
   source venv/bin/activate   (Mac/Linux)
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Generate the dataset:
   ```
   python generate_dataset.py
   ```

4. Train the model:
   ```
   python train_model.py
   ```

5. Set up the Oracle database:
   - Run `database_setup.sql` in SQL*Plus or SQL Developer.
   - Update the credentials in `db.py` (DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_SID)
     to match your own Oracle setup.

6. Run the app:
   ```
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser.
   - Left card: simulated live sensor feed (auto-refreshes every 4s).
   - Right card: manual prediction form.
   - `/history` page: full log of every prediction, real or simulated.

## Adding Real IoT Hardware (Optional)

If you have an ESP32, DHT22, and MQ-135:

1. Open `hardware/esp32_sensor_node.ino` in the Arduino IDE.
2. Install the `DHT sensor library` and `Adafruit Unified Sensor` libraries.
3. Update `ssid`, `password`, and `serverUrl` (use your PC's local IP, not `localhost`).
4. Flash it to the ESP32.
5. The device will POST real readings to `/api/sensor-data` every 10 seconds,
   which get logged with `source = 'real_hardware'` - distinguishable from
   simulated readings (`source = 'sensor_sim'`) in the history table.

Note: `app.py` runs with `host='0.0.0.0'` so devices on the same Wi-Fi network
can reach it - not just `localhost`.

## Machine Learning Details

- **Model**: Random Forest Regressor (scikit-learn)
- **Features**: PM2.5, PM10, NO2, CO, Temperature, Humidity
- **Target**: AQI (continuous value, 0-500 scale)
- **Preprocessing**: StandardScaler feature scaling
- **Typical performance**: R² ~0.98, MAE ~5-6 on the synthetic dataset

## Database Schema

See `database_setup.sql`. Key table: `air_quality_log`, storing every
prediction with its source (`manual`, `sensor_sim`, or `real_hardware`) and
a timestamp, so you can distinguish and analyze data origin later.

## Possible Extensions

- Swap Random Forest for a time-series model (e.g. LSTM) to forecast AQI
  ahead of time, not just classify the current reading.
- Add MQTT instead of HTTP POST if scaling to multiple sensor nodes.
- Add an API key / device token check on `/api/sensor-data` for security.
- Add email/SMS alerts when AQI crosses "Unhealthy" thresholds.
