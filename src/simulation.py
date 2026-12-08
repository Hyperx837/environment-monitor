import numpy as np
from numpy.typing import NDArray

from config import (
    PIXELS_PER_OBSERVATION,
    RANDOM_SEED,
    REGION_PROFILES,
    SIMULATION_DAYS,
)
from ndvi import NDVIResult
from satellites import (
    EarthObservationSatellite,
    Satellite,
    Satellites,
    WeatherSatellite,
)

FloatArray = NDArray[np.float64]


class WeatherSeries:
    def __init__(
        self,
        profile: dict[str, float],
        days: int,
    ) -> None:
        if days < 1:
            raise ValueError("The simulation must include at least one day.")

        rng = np.random.default_rng(RANDOM_SEED + int(profile["mean_temp"] * 100))
        self.temperature_c: FloatArray = rng.normal(
            profile["mean_temp"],
            profile["temperature_std"],
            size=days,
        )
        self.humidity_pct: FloatArray = np.clip(
            rng.normal(profile["mean_humidity"], 10.0, size=days), 0.0, 100.0
        )
        self.soil_moisture_pct: FloatArray = np.clip(
            rng.normal(profile["mean_soil_moisture"], 9.0, size=days),
            0.0,
            100.0,
        )


class MetricSummary:
    def __init__(self, values: FloatArray) -> None:
        if values.size == 0:
            raise ValueError("Cannot summarize an empty metric.")
        self.mean = float(np.mean(values))
        self.standard_deviation = float(np.std(values))
        self.minimum = float(np.min(values))
        self.minimum_day = int(np.argmin(values)) + 1
        self.maximum = float(np.max(values))
        self.maximum_day = int(np.argmax(values)) + 1


class SimulationResult:
    def __init__(
        self,
        days: NDArray[np.int64],
        satellites: tuple[Satellite, ...],
        weather: dict[str, WeatherSeries],
        ndvi: dict[str, NDVIResult],
    ) -> None:
        self.days = days
        self.satellites = satellites
        self.weather = weather
        self.ndvi = ndvi


def simulate(
    days: int = SIMULATION_DAYS,
) -> SimulationResult:
    if days < 1:
        raise ValueError("The simulation must include at least one day.")

    satellites = Satellites()
    for index, region in enumerate(REGION_PROFILES, start=1):
        satellites.add(
            WeatherSatellite(
                name=f"Weather-{index}",
                region=region,
                orbit="polar",
                altitude_km=705.0,
            )
        )
        satellites.add(
            EarthObservationSatellite(
                name=f"Earth-Observer-{index}",
                region=region,
                orbit="sun-synchronous",
                altitude_km=600.0,
                pixel_count=PIXELS_PER_OBSERVATION,
            )
        )

    weather: dict[str, WeatherSeries] = {}
    ndvi: dict[str, NDVIResult] = {}

    for satellite in satellites.weather_satellites:
        profile = REGION_PROFILES[satellite.region]
        weather[satellite.region] = WeatherSeries(profile, days)

    rng = np.random.default_rng(RANDOM_SEED)
    for satellite in satellites.earth_satellites:
        profile = REGION_PROFILES[satellite.region]
        ndvi[satellite.region] = NDVIResult(
            rng, days, satellite.pixel_count, profile["mean_ndvi"]
        )

    return SimulationResult(
        days=np.arange(1, days + 1, dtype=np.int64),
        satellites=satellites.satellites,
        weather=weather,
        ndvi=ndvi,
    )


def compare_regions(result: SimulationResult) -> dict[str, dict[str, float]]:
    comparisons: dict[str, dict[str, float]] = {}
    for region, weather in result.weather.items():
        comparisons[region] = {
            "mean_temperature_c": float(np.mean(weather.temperature_c)),
            "mean_soil_moisture_pct": float(np.mean(weather.soil_moisture_pct)),
            "mean_ndvi": result.ndvi[region].mean,
        }
    return comparisons
