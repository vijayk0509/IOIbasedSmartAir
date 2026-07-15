/*
  Smart Air Quality Monitoring - IoT Sensor Node
  Board: ESP32 Dev Board
  Sensors: DHT22 (temp/humidity), MQ-135 (air quality / rough PM/CO proxy)

  Required Arduino libraries (install via Library Manager):
    - DHT sensor library (Adafruit)
    - Adafruit Unified Sensor

  This sketch reads sensor values every 10 seconds and POSTs them as JSON
  to the Flask server's /api/sensor-data endpoint.
*/

#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>

#define DHTPIN 4
#define DHTTYPE DHT22
#define MQ135_PIN 34   // Analog pin for MQ-135

DHT dht(DHTPIN, DHTTYPE);

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Replace with your PC's local network IP (run `ipconfig` on Windows, look for IPv4 Address)
// Do NOT use "localhost" here - the ESP32 is a separate device on the network.
const char* serverUrl = "http://192.168.1.100:5000/api/sensor-data";

void setup() {
  Serial.begin(115200);
  dht.begin();

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected. IP address: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  int mq135Raw = analogRead(MQ135_PIN);

  // NOTE: This is a rough placeholder mapping, not a calibrated reading.
  // For real deployments, calibrate MQ-135 against a known reference
  // (e.g. a certified AQI monitor) and use its datasheet's Rs/Ro curve.
  float pm25Estimate = map(mq135Raw, 0, 4095, 0, 300);

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("Failed to read from DHT sensor, skipping this cycle");
    delay(10000);
    return;
  }

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    String payload = "{\"pm25\":" + String(pm25Estimate) +
                      ",\"pm10\":" + String(pm25Estimate * 1.3) +
                      ",\"no2\":" + String(random(20, 100)) +
                      ",\"co\":" + String(mq135Raw / 400.0) +
                      ",\"temperature\":" + String(temperature) +
                      ",\"humidity\":" + String(humidity) + "}";

    int httpResponseCode = http.POST(payload);
    Serial.print("POST response code: ");
    Serial.println(httpResponseCode);
    http.end();
  } else {
    Serial.println("WiFi disconnected, reading buffered locally (not implemented in this demo)");
  }

  delay(10000);  // send every 10 seconds
}
