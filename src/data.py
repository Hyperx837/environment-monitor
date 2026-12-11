"""Observation and summary data returned by satellites."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np
from numpy.typing import NDArray

from config import LIMITS, NDVI_LOW_MAX, NDVI_MODERATE_MAX, NDVI_VERY_LOW_MAX

if TYPE_CHECKING:
    from satellites import Satellite

FloatArray = NDArray[np.float64]


class NDVIResult:
    def __init__(self, nir: FloatArray, red: FloatArray) -> None:
        self.nir = nir
        self.red = red
        denominator = nir + red
        values = np.divide(
            nir - red,
            denominator,
            out=np.zeros_like(denominator, dtype=np.float64),
            where=denominator != 0,
        )
        self.daily_mean: FloatArray = np.mean(values, axis=1)
        self.mean = float(np.mean(self.daily_mean))
        self.minimum = float(np.min(self.daily_mean))
        self.minimum_day = int(np.argmin(self.daily_mean)) + 1
        self.maximum = float(np.max(self.daily_mean))
        self.maximum_day = int(np.argmax(self.daily_mean)) + 1
        self.daily_vegetation_status = tuple(
            self.classify_vegetation(float(value)) for value in self.daily_mean
        )
        self.vegetation_status = self.classify_vegetation(self.mean)

    def classify_vegetation(self, value: float) -> str:
        if value < NDVI_VERY_LOW_MAX:
            return "Very low vegetation"
        if value < NDVI_LOW_MAX:
            return "Low vegetation"
        if value <= NDVI_MODERATE_MAX:
            return "Moderate vegetation"
        return "Healthy vegetation"


@dataclass(frozen=True)
class WeatherObservation:
    satellite_id: str
    satellite_name: str
    region: str
    temperature: FloatArray
    humidity: FloatArray


@dataclass(frozen=True)
class EarthObservation:
    satellite_id: str
    satellite_name: str
    region: str
    land_surface_temperature: FloatArray
    soil_moisture: FloatArray
    ndvi: NDVIResult


class SimulationResult:
    def __init__(
        self,
        days: int,
        satellites: list[Satellite],
        weather: dict[str, WeatherObservation],
        earth: dict[str, EarthObservation],
    ) -> None:
        self.days = np.arange(1, days + 1, dtype=np.int64)
        self.satellites = tuple(satellites)
        self.weather = weather
        self.earth = earth
        self.ndvi = {region: observation.ndvi for region, observation in earth.items()}

    def analyse_environment(self) -> list[tuple]:
        concerns: list[tuple] = []
        messages = {
            "temperature": "High temperature",
            "soil moisture": "Soil moisture deficiency",
            "NDVI": "Low vegetation activity",
            "humidity": "High humidity",
        }

        for region, weather in self.weather.items():
            earth = self.earth[region]
            measurements = (
                (weather.satellite_name, "temperature", weather.temperature),
                (weather.satellite_name, "humidity", weather.humidity),
                (earth.satellite_name, "soil moisture", earth.soil_moisture),
                (earth.satellite_name, "NDVI", earth.ndvi.daily_mean),
            )
            for satellite_name, metric, values in measurements:
                threshold, direction = LIMITS[metric]
                matches = (
                    values > threshold if direction == "above" else values < threshold
                )
                alert_days = self.days[matches].tolist()
                message = messages[metric] if alert_days else "Within limits"
                concerns.append((region, satellite_name, metric, alert_days, message))
        return concerns


class MetricSummary:
    def __init__(self, values: FloatArray) -> None:
        self.mean = float(np.mean(values))
        self.standard_deviation = float(np.std(values))
        self.minimum = float(np.min(values))
        self.minimum_day = int(np.argmin(values)) + 1
        self.maximum = float(np.max(values))
        self.maximum_day = int(np.argmax(values)) + 1
