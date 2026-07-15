import numpy as np
import pandas as pd

np.random.seed(42)
n_samples = 2000

pm25 = np.random.uniform(5, 300, n_samples)
pm10 = pm25 + np.random.uniform(5, 100, n_samples)
no2 = np.random.uniform(5, 150, n_samples)
co = np.random.uniform(0.1, 10, n_samples)
temperature = np.random.uniform(10, 45, n_samples)
humidity = np.random.uniform(20, 90, n_samples)

# Simplified AQI approximation based on pollutant weightage
aqi = (pm25 * 0.5 + pm10 * 0.3 + no2 * 0.15 + co * 5 + np.random.normal(0, 5, n_samples))
aqi = np.clip(aqi, 0, 500)

df = pd.DataFrame({
    'PM2_5': pm25,
    'PM10': pm10,
    'NO2': no2,
    'CO': co,
    'Temperature': temperature,
    'Humidity': humidity,
    'AQI': aqi
})

df.to_csv('dataset/air_quality_data.csv', index=False)
print("Dataset generated: dataset/air_quality_data.csv")
print(df.head())
