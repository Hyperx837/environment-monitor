"""Define satellite types and create the simulation's satellite groups."""

from typing import TypedDict

from config import SatelliteConfig


class Satellite:
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude: float,
        sensor_type: str = "general",
    ) -> None:
        self.name = name
        self.region = region
        self.orbit = orbit
        self.altitude = altitude
        self.sensor_type = sensor_type

    def describe(self) -> None:
        print(
            f"{self.name} | {self.sensor_type} | {self.region} region | "
            f"{self.orbit} orbit at {self.altitude:.0f} km"
        )


class WeatherSatellite(Satellite):
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude: float,
        sensor_type: str = "weather",
    ) -> None:
        super().__init__(name, region, orbit, altitude, sensor_type)


class EarthObservationSatellite(Satellite):
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude: float,
        pixel_count: int = 64,
        sensor_type: str = "earth observation",
    ) -> None:
        super().__init__(name, region, orbit, altitude, sensor_type)
        self.pixel_count = pixel_count


class SatelliteGroups(TypedDict):
    weather: list[WeatherSatellite]
    earth: list[EarthObservationSatellite]
    all: list[Satellite]


def create_satellites(
    config: type[SatelliteConfig] = SatelliteConfig,
) -> SatelliteGroups:
    weather_satellites = []
    earth_satellites = []

    for index, region in enumerate(config.REGION_PROFILES, start=1):
        weather_satellites.append(
            WeatherSatellite(
                name=f"Weather-{index}",
                region=region,
                orbit="polar",
                altitude=config.WEATHER_ALTITUDE,
            )
        )
        earth_satellites.append(
            EarthObservationSatellite(
                name=f"Earth-Observer-{index}",
                region=region,
                orbit="sun-synchronous",
                altitude=config.EARTH_ALTITUDE,
                pixel_count=config.PIXELS_PER_OBSERVATION,
            )
        )

    return {
        "weather": weather_satellites,
        "earth": earth_satellites,
        "all": weather_satellites + earth_satellites,
    }
