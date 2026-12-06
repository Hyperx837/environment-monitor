from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from ..config import PIXELS_PER_OBSERVATION, RANDOM_SEED, REGION_PROFILES, SIMULATION_DAYS
from ..satellites import EarthObservationSatellite, Satellite, WeatherSatellite
from .ndvi import NDVIResult, generate_ndvi

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class WeatherSeries:
    temperature_c: FloatArray
    humidity_pct: FloatArray
    soil_moisture_pct: FloatArray


@dataclass(frozen=True)
class MetricSummary:
    mean: float
    standard_deviation: float
    minimum: float
    minimum_day: int
    maximum: float
    maximum_day: int


@dataclass(frozen=True)
class SimulationResult:
    days: NDArray[np.int64]
    satellites: tuple[Satellite, ...]
    weather: dict[str, WeatherSeries]
    ndvi: dict[str, NDVIResult]


def summarize_metric(values: FloatArray) -> MetricSummary:
    if values.size == 0:
        raise ValueError("Cannot summarize an empty metric.")
    return MetricSummary(
        mean=float(np.mean(values)),
        standard_deviation=float(np.std(values)),
        minimum=float(np.min(values)),
        minimum_day=int(np.argmin(values)) + 1,
        maximum=float(np.max(values)),
        maximum_day=int(np.argmax(values)) + 1,
    )


def simulate(
    satellites: tuple[Satellite, ...] | list[Satellite],
    days: int = SIMULATION_DAYS,
    seed: int = RANDOM_SEED,
) -> SimulationResult:
    if days < 1:
        raise ValueError("The simulation must include at least one day.")

    weather_satellites = [s for s in satellites if isinstance(s, WeatherSatellite)]
    earth_satellites = [
        s for s in satellites if isinstance(s, EarthObservationSatellite)
    ]
    if not weather_satellites or not earth_satellites:
        raise ValueError(
            "Simulation requires at least one weather and one earth-observation satellite."
        )
    weather_regions = [satellite.region for satellite in weather_satellites]
    earth_regions = [satellite.region for satellite in earth_satellites]
    if len(set(weather_regions)) != len(weather_regions):
        raise ValueError("Only one weather satellite per region is supported.")
    if len(set(earth_regions)) != len(earth_regions):
        raise ValueError("Only one earth-observation satellite per region is supported.")
    if set(weather_regions) != set(earth_regions):
        raise ValueError(
            "Each monitored region must have both satellite types."
        )

    profiles = {profile.name: profile for profile in REGION_PROFILES}
    for satellite in (*weather_satellites, *earth_satellites):
        if satellite.region not in profiles:
            raise ValueError(f"No simulation profile exists for {satellite.region!r}.")

    rng = np.random.default_rng(seed)
    weather: dict[str, WeatherSeries] = {}
    ndvi: dict[str, NDVIResult] = {}

    for satellite in weather_satellites:
        profile = profiles[satellite.region]
        weather[satellite.region] = WeatherSeries(
            temperature_c=rng.normal(
                profile.mean_temperature_c,
                profile.temperature_std_c,
                size=days,
            ),
            humidity_pct=np.clip(
                rng.normal(profile.mean_humidity_pct, 10.0, size=days), 0.0, 100.0
            ),
            soil_moisture_pct=np.clip(
                rng.normal(profile.mean_soil_moisture_pct, 9.0, size=days),
                0.0,
                100.0,
            ),
        )

    for satellite in earth_satellites:
        profile = profiles[satellite.region]
        ndvi[satellite.region] = generate_ndvi(
            rng, days, satellite.pixel_count, profile.mean_ndvi
        )

    return SimulationResult(
        days=np.arange(1, days + 1, dtype=np.int64),
        satellites=tuple(satellites),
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
