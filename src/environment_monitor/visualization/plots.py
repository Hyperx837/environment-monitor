from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from ..config import MIN_NDVI
from ..analytics.simulation import SimulationResult


def plot_simulation(result: SimulationResult, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    charts = (
        (
            "temperature.png",
            "Daily temperature by region",
            "Temperature (°C)",
            "temperature_c",
        ),
        (
            "humidity.png",
            "Daily humidity by region",
            "Humidity (%)",
            "humidity_pct",
        ),
        (
            "soil_moisture.png",
            "Daily soil moisture by region",
            "Soil moisture (%)",
            "soil_moisture_pct",
        ),
    )
    paths: list[Path] = []
    for filename, title, ylabel, attribute in charts:
        figure, axis = plt.subplots(figsize=(9, 5))
        for region, series in result.weather.items():
            axis.plot(
                result.days,
                getattr(series, attribute),
                marker="o",
                label=region,
            )
        _style_axis(axis, title, "Day", ylabel, result.days)
        axis.legend()
        paths.append(_save_figure(figure, output_dir / filename))

    figure, axis = plt.subplots(figsize=(9, 5))
    for region, values in result.ndvi.items():
        axis.plot(
            result.days,
            values.daily_mean,
            marker="o",
            label=region,
        )
    axis.axhline(
        MIN_NDVI,
        color="red",
        linestyle="--",
        label=f"Vegetation alert threshold ({MIN_NDVI})",
    )
    _style_axis(
        axis, "Daily mean NDVI by region", "Day", "Mean NDVI", result.days
    )
    axis.legend()
    paths.append(_save_figure(figure, output_dir / "ndvi.png"))
    return paths


def _style_axis(
    axis: Axes, title: str, xlabel: str, ylabel: str, days: np.ndarray
) -> None:
    axis.set_title(title)
    axis.set_xlabel(xlabel)
    axis.set_ylabel(ylabel)
    axis.set_xticks(days)
    axis.grid(True, alpha=0.3)


def _save_figure(figure: Figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
