"""Create and save charts for the simulated environmental measurements."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray

from config import MIN_NDVI, OUTPUT_DIR
from data import SimulationResult


def plot_simulation(result: SimulationResult) -> list[Path]:
    temperature = {
        observation.satellite_name: observation.temperature
        for observation in result.weather.values()
    }
    humidity = {
        observation.satellite_name: observation.humidity
        for observation in result.weather.values()
    }
    soil_moisture = {
        observation.satellite_name: observation.soil_moisture
        for observation in result.earth.values()
    }
    ndvi = {
        observation.satellite_name: observation.ndvi.daily_mean
        for observation in result.earth.values()
    }
    return [
        plot_metric(
            result.days,
            temperature,
            title="Temperature variation by weather satellite",
            ylabel="Temperature (°C)",
            filename="temperature.png",
        ),
        plot_metric(
            result.days,
            humidity,
            title="Humidity variation by weather satellite",
            ylabel="Relative humidity (%)",
            filename="humidity.png",
        ),
        plot_metric(
            result.days,
            ndvi,
            title="Vegetation index by Earth-observation satellite",
            ylabel="NDVI",
            filename="ndvi.png",
            threshold=MIN_NDVI,
        ),
        plot_metric(
            result.days,
            soil_moisture,
            title="Soil moisture variation by Earth-observation satellite",
            ylabel="Soil moisture (%)",
            filename="soil_moisture.png",
        ),
    ]


def plot_metric(
    days: NDArray[np.int64],
    series: dict[str, NDArray[np.float64]],
    title: str,
    ylabel: str,
    filename: str,
    threshold: float | None = None,
) -> Path:
    figure, axis = plt.subplots(figsize=(9, 5))
    for satellite_name, values in series.items():
        axis.plot(days, values, marker="o", label=satellite_name)
    if threshold is not None:
        axis.axhline(
            threshold,
            color="red",
            linestyle="--",
            label=f"Vegetation alert threshold ({threshold})",
        )
    axis.set_title(title)
    axis.set_xlabel("Day number")
    axis.set_ylabel(ylabel)
    axis.set_xticks(days)
    axis.grid(True, alpha=0.3)
    axis.legend()

    path = OUTPUT_DIR / filename
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
