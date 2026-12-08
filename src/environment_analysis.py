from config import (
    MAX_HUMIDITY_PCT,
    MAX_TEMPERATURE_C,
    MIN_NDVI,
    MIN_SOIL_MOISTURE_PCT,
)
from simulation import SimulationResult


class EnvironmentalConcern:
    def __init__(
        self,
        region: str,
        metric: str,
        days: tuple[int, ...],
        threshold: float,
        direction: str,
    ) -> None:
        self.region = region
        self.metric = metric
        self.days = days
        self.threshold = threshold
        self.direction = direction

    @property
    def description(self) -> str:
        days = ", ".join(map(str, self.days))
        return (
            f"{self.region}: {self.metric} {self.direction} {self.threshold:g} "
            f"on day(s) {days}"
        )


def analyse_environment(result: SimulationResult) -> list[EnvironmentalConcern]:
    concerns: list[EnvironmentalConcern] = []
    for region, weather in result.weather.items():
        checks = (
            (
                "temperature",
                MAX_TEMPERATURE_C,
                "above",
                weather.temperature_c > MAX_TEMPERATURE_C,
            ),
            (
                "soil moisture",
                MIN_SOIL_MOISTURE_PCT,
                "below",
                weather.soil_moisture_pct < MIN_SOIL_MOISTURE_PCT,
            ),
            (
                "humidity",
                MAX_HUMIDITY_PCT,
                "above",
                weather.humidity_pct > MAX_HUMIDITY_PCT,
            ),
        )
        for metric, threshold, direction, matches in checks:
            matching_days = tuple(
                int(day)
                for day, match in zip(result.days, matches, strict=True)
                if match
            )
            if matching_days:
                concerns.append(
                    EnvironmentalConcern(
                        region, metric, matching_days, threshold, direction
                    )
                )

        low_ndvi_days = tuple(
            int(day)
            for day, value in zip(
                result.days, result.ndvi[region].daily_mean, strict=True
            )
            if value < MIN_NDVI
        )
        if low_ndvi_days:
            concerns.append(
                EnvironmentalConcern(region, "NDVI", low_ndvi_days, MIN_NDVI, "below")
            )
    return concerns
