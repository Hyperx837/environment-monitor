"""Shared settings and regional profiles for the simulation."""

from pathlib import Path

SIMULATION_DAYS = 7

MAX_TEMPERATURE = 35.0  # °C
MIN_SOIL_MOISTURE = 20.0  # %
MIN_NDVI = 0.2
MAX_HUMIDITY = 85.0  # %

NDVI_VERY_LOW_MAX = 0.2
NDVI_LOW_MAX = 0.4
NDVI_MODERATE_MAX = 0.6

OUTPUT_DIR = Path("outputs")

METRICS = {"temperature": "°C", "humidity": "%", "soil moisture": "%"}

HUMIDITY_STD = 10.0  # percentage points
SOIL_MOISTURE_STD = 9.0  # percentage points

LIMITS = {
    "temperature": (MAX_TEMPERATURE, "above"),
    "soil moisture": (MIN_SOIL_MOISTURE, "below"),
    "humidity": (MAX_HUMIDITY, "above"),
    "NDVI": (MIN_NDVI, "below"),
}


WEATHER_ALTITUDE = 705.0  # km
EARTH_ALTITUDE = 600.0  # km
ALTITUDE_STEP = 10.0  # km between satellites of the same type
WEATHER_ORBITAL_SPEED = 7.5  # km/s
EARTH_ORBITAL_SPEED = 7.6  # km/s
ORBITAL_SPEED_STEP = 0.01  # km/s between satellites of the same type
BASE_MISSION_DURATION = 3650  # days
MISSION_DURATION_STEP = 365  # days between satellites of the same type
PIXELS_PER_OBSERVATION = 64
TEMPERATURE_RANGE = (-50.0, 60.0)  # °C
LAND_TEMPERATURE_RANGE = (-40.0, 70.0)  # °C
LAND_TEMPERATURE_OFFSET = 5.0  # °C above air temperature
PERCENT_RANGE = (0.0, 100.0)  # percent
NDVI_STD = 0.14
NDVI_RANGE = (-0.2, 0.9)
REFLECTANCE_RANGE = (0.25, 0.85)
WEATHER_TEMPERATURE_SENSOR = "infrared thermometer"
WEATHER_HUMIDITY_SENSOR = "microwave radiometer"
EARTH_CAMERA_RESOLUTION = "10 m/pixel"
EARTH_SPECTRAL_BANDS = ("RED", "NIR")

REGION_PROFILES = {
    "North": {
        "mean_temp": 18.0,
        "temperature_std": 7.0,
        "mean_humidity": 68.0,
        "mean_soil_moisture": 38.0,
        "mean_ndvi": 0.34,
    },
    "Central": {
        "mean_temp": 29.0,
        "temperature_std": 6.0,
        "mean_humidity": 72.0,
        "mean_soil_moisture": 27.0,
        "mean_ndvi": 0.53,
    },
    "South": {
        "mean_temp": 33.0,
        "temperature_std": 5.0,
        "mean_humidity": 79.0,
        "mean_soil_moisture": 22.0,
        "mean_ndvi": 0.17,
    },
}
