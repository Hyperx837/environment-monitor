"""Shared settings and regional profiles for the simulation."""

from pathlib import Path

SIMULATION_DAYS = 7
RANDOM_SEED = 42

MAX_TEMPERATURE = 35.0
MIN_SOIL_MOISTURE_PCT = 20.0
MIN_NDVI = 0.2
MAX_HUMIDITY_PCT = 85.0

NDVI_SPARSE_MAX = 0.2
NDVI_MODERATE_MAX = 0.5

OUTPUT_DIR = Path("outputs")

METRICS = {"temperature": "deg C", "soil moisture": "%", "humidity": "%"}

HUMIDITY_STD = 10.0
SOIL_MOISTURE_STD = 9.0


LIMITS = {
    "temperature": (MAX_TEMPERATURE, "above"),
    "soil moisture": (MIN_SOIL_MOISTURE_PCT, "below"),
    "humidity": (MAX_HUMIDITY_PCT, "above"),
    "NDVI": (MIN_NDVI, "below"),
}


class SatelliteConfig:
    WEATHER_ALTITUDE = 705.0  # both in kilometers
    EARTH_ALTITUDE = 600.0
    PIXELS_PER_OBSERVATION = 64
    REGION_PROFILES = {  # noqa: RUF012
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
