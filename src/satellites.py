class Satellite:
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude_km: float,
        sensor_type: str = "general",
    ) -> None:
        self.name = name
        self.region = region
        self.orbit = orbit
        self.altitude_km = altitude_km
        self.sensor_type = sensor_type

    def describe(self) -> str:
        print(
            f"{self.name} | {self.sensor_type} | {self.region} region | "
            f"{self.orbit} orbit at {self.altitude_km:.0f} km"
        )


class WeatherSatellite(Satellite):
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude_km: float,
        sensor_type: str = "weather",
    ) -> None:
        super().__init__(name, region, orbit, altitude_km, sensor_type)


class EarthObservationSatellite(Satellite):
    def __init__(
        self,
        name: str,
        region: str,
        orbit: str,
        altitude_km: float,
        pixel_count: int = 64,
        sensor_type: str = "earth observation",
    ) -> None:
        super().__init__(name, region, orbit, altitude_km, sensor_type)
        self.pixel_count = pixel_count


class Satellites:
    def __init__(self) -> None:
        self._satellites: dict[
            str, list[WeatherSatellite | EarthObservationSatellite]
        ] = {
            "weather": [],
            "earth": [],
        }
        self._all_satellites: list[Satellite] = []

    def add(self, satellite: Satellite) -> None:
        if isinstance(satellite, WeatherSatellite):
            self._satellites["weather"].append(satellite)
        elif isinstance(satellite, EarthObservationSatellite):
            self._satellites["earth"].append(satellite)
        else:
            raise TypeError("Only weather and earth-observation satellites can be added.")
        self._all_satellites.append(satellite)

    @property
    def satellites(self) -> tuple[Satellite, ...]:
        return tuple(self._all_satellites)

    @property
    def earth_satellites(self) -> tuple[EarthObservationSatellite, ...]:
        return tuple(self._satellites["earth"])

    @property
    def weather_satellites(self) -> tuple[WeatherSatellite, ...]:
        return tuple(self._satellites["weather"])
