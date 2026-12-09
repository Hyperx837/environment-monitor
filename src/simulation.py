"""Generate simulated satellite measurements and compare regional results."""

import numpy as np
from numpy.typing import NDArray

from config import (
    HUMIDITY_STD,
    RANDOM_SEED,
    SIMULATION_DAYS,
    SOIL_MOISTURE_STD,
    SatelliteConfig,
)
from data import NDVIResult, SimulationResult
from satellites import create_satellites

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
        self.temperature: FloatArray = rng.normal(
            profile["mean_temp"],
            profile["temperature_std"],
            size=days,
        )
        # humidity and soil moisture as percentages
        self.humidity: FloatArray = np.clip(
            rng.normal(profile["mean_humidity"], HUMIDITY_STD, size=days), 0.0, 100.0
        )
        self.soil_moisture: FloatArray = np.clip(
            rng.normal(profile["mean_soil_moisture"], SOIL_MOISTURE_STD, size=days),
            0.0,
            100.0,
        )


def simulate(
    days: int = SIMULATION_DAYS,
) -> SimulationResult:
    if days < 1:
        raise ValueError("The simulation must include at least one day.")

    satellites = create_satellites(config=SatelliteConfig)

    weather: dict[str, WeatherSeries] = {}
    ndvi: dict[str, NDVIResult] = {}

    for satellite in satellites["weather"]:
        profile = SatelliteConfig.REGION_PROFILES[satellite.region]
        weather[satellite.region] = WeatherSeries(profile, days)

    rng = np.random.default_rng(RANDOM_SEED)
    for satellite in satellites["earth"]:
        profile = SatelliteConfig.REGION_PROFILES[satellite.region]
        ndvi[satellite.region] = NDVIResult(
            rng, days, satellite.pixel_count, profile["mean_ndvi"]
        )

    return SimulationResult(days, satellites["all"], weather, ndvi)


def compare_regions(result: SimulationResult) -> dict[str, dict[str, float]]:
    comparisons: dict[str, dict[str, float]] = {}
    for region, weather in result.weather.items():
        comparisons[region] = {
            "mean_temperature": float(np.mean(weather.temperature)),
            "mean_soil_moisture": float(np.mean(weather.soil_moisture)),
            "mean_ndvi": result.ndvi[region].mean,
        }
    return comparisons
