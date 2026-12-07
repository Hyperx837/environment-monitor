from dataclasses import dataclass


SIMULATION_DAYS = 7
RANDOM_SEED = 42
PIXELS_PER_OBSERVATION = 64

MAX_TEMPERATURE_C = 35.0
MIN_SOIL_MOISTURE_PCT = 20.0
MIN_NDVI = 0.2
MAX_HUMIDITY_PCT = 85.0

NDVI_SPARSE_MAX = 0.2
NDVI_MODERATE_MAX = 0.5


@dataclass(frozen=True)
class RegionProfile:
    name: str
    mean_temperature_c: float
    temperature_std_c: float
    mean_humidity_pct: float
    mean_soil_moisture_pct: float
    mean_ndvi: float


REGION_PROFILES = (
    RegionProfile("North", 18.0, 7.0, 68.0, 38.0, 0.34),
    RegionProfile("Central", 29.0, 6.0, 72.0, 27.0, 0.53),
    RegionProfile("South", 33.0, 5.0, 79.0, 22.0, 0.17),
)
