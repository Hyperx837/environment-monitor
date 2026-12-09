"""Result and summary classes used by simulation and reporting. They have their
own file for the ease of extraction of data."""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
from numpy.typing import NDArray

from config import NDVI_MODERATE_MAX, NDVI_SPARSE_MAX

if TYPE_CHECKING:
    from satellites import Satellite
    from simulation import WeatherSeries

FloatArray = NDArray[np.float64]


class NDVIResult:
    def __init__(
        self,
        rng: np.random.Generator,
        days: int,
        pixels: int,
        mean_ndvi: float,
    ) -> None:
        if days < 1 or pixels < 1:
            raise ValueError("days and pixels must both be positive.")

        pixel_ndvi = np.clip(
            rng.normal(mean_ndvi, 0.14, size=(days, pixels)), -0.2, 0.9
        )
        reflectance = rng.uniform(0.25, 0.85, size=(days, pixels))
        self.nir: NDArray[np.float64] = reflectance * (1.0 + pixel_ndvi) / 2.0
        self.red: NDArray[np.float64] = reflectance * (1.0 - pixel_ndvi) / 2.0

        denominator = self.nir + self.red
        values = np.divide(
            self.nir - self.red,
            denominator,
            out=np.zeros_like(denominator, dtype=np.float64),
            where=denominator != 0,
        )
        self.daily_mean: NDArray[np.float64] = np.mean(values, axis=1)
        self.mean = float(np.mean(values))
        self.minimum = float(np.min(values))
        self.maximum = float(np.max(values))

        if self.mean < NDVI_SPARSE_MAX:
            self.vegetation_status = "Sparse vegetation"
        elif self.mean < NDVI_MODERATE_MAX:
            self.vegetation_status = "Moderate vegetation"
        else:
            self.vegetation_status = "Dense vegetation"


class SimulationResult:
    def __init__(
        self,
        days: NDArray[np.int64],
        satellites: list[Satellite],
        weather: dict[str, WeatherSeries],
        ndvi: dict[str, NDVIResult],
    ) -> None:
        self.days = np.arange(1, days + 1, dtype=np.int64)
        self.satellites = tuple(satellites)
        self.weather = weather
        self.ndvi = ndvi


class MetricSummary:
    def __init__(self, values: NDArray[np.float64]) -> None:
        if values.size == 0:
            raise ValueError("Cannot summarize an empty metric.")
        self.mean = float(np.mean(values))
        self.standard_deviation = float(np.std(values))
        self.minimum = float(np.min(values))
        self.minimum_day = int(np.argmin(values)) + 1
        self.maximum = float(np.max(values))
        self.maximum_day = int(np.argmax(values)) + 1
