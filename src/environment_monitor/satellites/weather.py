from dataclasses import dataclass

from .base import Satellite


@dataclass(frozen=True)
class WeatherSatellite(Satellite):
    sensor_type: str = "weather"
