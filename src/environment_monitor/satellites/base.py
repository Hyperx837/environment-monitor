from dataclasses import dataclass


@dataclass(frozen=True)
class Satellite:
    name: str
    region: str
    orbit: str
    altitude_km: float
    sensor_type: str = "general"

    def describe(self) -> str:
        return (
            f"{self.name} | {self.sensor_type} | {self.region} region | "
            f"{self.orbit} orbit at {self.altitude_km:.0f} km"
        )
