"""Find daily environmental values that cross configured alert limits."""

from config import LIMITS
from data import SimulationResult


def analyse_environment(result: SimulationResult) -> list[tuple]:
    concerns: list[tuple] = []
    for region, weather in result.weather.items():
        values_by_metric = {
            "temperature": weather.temperature,
            "soil moisture": weather.soil_moisture,
            "humidity": weather.humidity,
            "NDVI": result.ndvi[region].daily_mean,
        }
        for metric, values in values_by_metric.items():
            threshold, direction = LIMITS[metric]
            if direction == "above":
                matches = values > threshold
            else:
                matches = values < threshold
            days = tuple(result.days[matches].tolist())
            if days:
                concerns.append((region, metric, days, threshold, direction))
    return concerns
