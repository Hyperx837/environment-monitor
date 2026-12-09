"""Create and save charts for the simulated environmental measurements."""

from pathlib import Path

import matplotlib.pyplot as plt
from numpy.typing import NDArray

from config import METRICS, MIN_NDVI, OUTPUT_DIR
from data import SimulationResult


def plot_simulation(result: SimulationResult) -> list[Path]:
    paths: list[Path] = []
    for metric, unit in METRICS.items():
        attribute = metric.replace(" ", "_")
        series = {
            region: getattr(weather, attribute)
            for region, weather in result.weather.items()
        }
        paths.append(
            plot_metric(
                result.days,
                series,
                title=f"Daily {metric} by region",
                ylabel=f"{metric.capitalize()} ({unit})",
                filename=f"{attribute}.png",
            )
        )

    ndvi = {region: values.daily_mean for region, values in result.ndvi.items()}
    paths.append(
        plot_metric(
            result.days,
            ndvi,
            title="Daily mean NDVI by region",
            ylabel="Mean NDVI",
            filename="ndvi.png",
            threshold=MIN_NDVI,
        )
    )
    return paths


def plot_metric(
    days: NDArray,
    series: dict[str, NDArray],
    title: str,
    ylabel: str,
    filename: str,
    threshold: float | None = None,
) -> Path:
    figure, axis = plt.subplots(figsize=(9, 5))
    for region, values in series.items():
        axis.plot(days, values, marker="o", label=region)
    if threshold is not None:
        axis.axhline(
            threshold,
            color="red",
            linestyle="--",
            label=f"Vegetation alert threshold ({threshold})",
        )
    axis.set_title(title)
    axis.set_xlabel("Day")
    axis.set_ylabel(ylabel)
    axis.set_xticks(days)
    axis.grid(True, alpha=0.3)
    axis.legend()

    path = OUTPUT_DIR / filename
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
