from dataclasses import dataclass

from .base import Satellite


@dataclass(frozen=True)
class EarthObservationSatellite(Satellite):
    pixel_count: int = 64
    sensor_type: str = "earth observation"
