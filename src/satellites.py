"""Satellite models and their simulated environmental observations."""

from types import ModuleType

import numpy as np
from numpy.typing import NDArray

import config
from data import EarthObservation, NDVIResult, SimulationResult, WeatherObservation

FloatArray = NDArray[np.float64]


def sample(
    rng: np.random.Generator,
    mean: float,
    std: float,
    size: int | tuple[int, ...],
    bounds: tuple[float, float],
) -> FloatArray:
    """Draw normally distributed values and clip them to physical limits."""
    return np.clip(rng.normal(mean, std, size=size), *bounds)


class Satellite:
    # Subclasses override these; __init__ turns them into per-satellite values.
    sensor_type = "general"
    orbit = "unknown"
    id_prefix = "SAT"
    name_prefix = "Satellite"
    altitude_setting = "WEATHER_ALTITUDE"  # name of the config attribute to read
    speed_setting = "WEATHER_ORBITAL_SPEED"

    def __init__(
        self,
        index: int,
        region: str,
        settings: ModuleType = config,
    ) -> None:
        offset = index - 1  # each satellite is a little different
        self.config = settings
        self.index = index
        self.region = region
        self.profile = settings.REGION_PROFILES[region]
        self.satellite_id = f"{self.id_prefix}-{index:02}"
        self.name = f"{self.name_prefix}-{index}"
        self.altitude = getattr(settings, self.altitude_setting) + (
            offset * settings.ALTITUDE_STEP
        )
        self.orbital_speed = getattr(settings, self.speed_setting) + (
            offset * settings.ORBITAL_SPEED_STEP
        )
        self.mission_duration = (
            settings.BASE_MISSION_DURATION + offset * settings.MISSION_DURATION_STEP
        )

    def display_details(self) -> None:
        print(
            f"{self.satellite_id} | {self.name} | {self.sensor_type} | "
            f"{self.region} region | {self.orbit} orbit at {self.altitude:.0f} km "
            f"| {self.orbital_speed:.2f} km/s | mission {self.mission_duration} days"
        )

    def calculate_orbital_distance(self, time_seconds: float) -> float:
        if time_seconds < 0:
            raise ValueError("time_seconds must not be negative")
        return self.orbital_speed * time_seconds

    def is_operational(self, mission_day: int = 0) -> bool:
        return 0 <= mission_day < self.mission_duration

    def display_status(self, mission_day: int = 0) -> bool:
        operational = self.is_operational(mission_day)
        status = "Operational" if operational else "Mission complete"
        print(f"{self.name} status: {status}")
        return operational


class WeatherSatellite(Satellite):
    sensor_type = "weather"
    orbit = "polar"
    id_prefix = "WS"
    name_prefix = "Weather"
    altitude_setting = "WEATHER_ALTITUDE"
    speed_setting = "WEATHER_ORBITAL_SPEED"

    def __init__(
        self,
        index: int,
        region: str,
        settings: ModuleType = config,
        temperature_sensor: str | None = None,
        humidity_sensor: str | None = None,
    ) -> None:
        super().__init__(index, region, settings)
        self.temperature_sensor = (
            settings.WEATHER_TEMPERATURE_SENSOR
            if temperature_sensor is None
            else temperature_sensor
        )
        self.humidity_sensor = (
            settings.WEATHER_HUMIDITY_SENSOR
            if humidity_sensor is None
            else humidity_sensor
        )

    def display_details(self) -> None:
        super().display_details()
        print(
            f"  Temperature sensor: {self.temperature_sensor}; "
            f"humidity sensor: {self.humidity_sensor}"
        )

    def measure_temperature(self, days: int, rng: np.random.Generator) -> FloatArray:
        return sample(
            rng,
            self.profile["mean_temp"],
            self.profile["temperature_std"],
            days,
            self.config.TEMPERATURE_RANGE,
        )

    def measure_humidity(self, days: int, rng: np.random.Generator) -> FloatArray:
        return sample(
            rng,
            self.profile["mean_humidity"],
            self.config.HUMIDITY_STD,
            days,
            self.config.PERCENT_RANGE,
        )

    def collect_observations(
        self, days: int, rng: np.random.Generator
    ) -> WeatherObservation:
        return WeatherObservation(
            satellite_id=self.satellite_id,
            satellite_name=self.name,
            region=self.region,
            temperature=self.measure_temperature(days, rng),
            humidity=self.measure_humidity(days, rng),
        )


class EarthObservationSatellite(Satellite):
    sensor_type = "earth observation"
    orbit = "sun-synchronous"
    id_prefix = "EO"
    name_prefix = "Earth-Observer"
    altitude_setting = "EARTH_ALTITUDE"
    speed_setting = "EARTH_ORBITAL_SPEED"

    def __init__(
        self,
        index: int,
        region: str,
        settings: ModuleType = config,
        camera_resolution: str | None = config.EARTH_CAMERA_RESOLUTION,
        spectral_bands: tuple[str, ...] | None = config.EARTH_SPECTRAL_BANDS,
        pixel_count: int | None = config.PIXELS_PER_OBSERVATION,
    ) -> None:
        super().__init__(index, region, settings)
        self.camera_resolution = camera_resolution
        self.spectral_bands = spectral_bands
        self.pixel_count = pixel_count

    def display_details(self) -> None:
        super().display_details()
        print(
            f"  Camera: {self.camera_resolution}; "
            f"spectral bands: {', '.join(self.spectral_bands)}"
        )

    def capture_image_data(
        self, days: int, rng: np.random.Generator
    ) -> tuple[FloatArray, FloatArray]:
        shape = (days, self.pixel_count)
        pixel_ndvi = sample(
            rng,
            self.profile["mean_ndvi"],
            self.config.NDVI_STD,
            shape,
            self.config.NDVI_RANGE,
        )
        reflectance = rng.uniform(*self.config.REFLECTANCE_RANGE, size=shape)
        nir = reflectance * (1.0 + pixel_ndvi) / 2.0
        red = reflectance * (1.0 - pixel_ndvi) / 2.0
        return nir, red

    def measure_land_surface_temperature(
        self, days: int, rng: np.random.Generator
    ) -> FloatArray:
        return sample(
            rng,
            self.profile["mean_temp"] + self.config.LAND_TEMPERATURE_OFFSET,
            self.profile["temperature_std"],
            days,
            self.config.LAND_TEMPERATURE_RANGE,
        )

    def measure_soil_moisture(self, days: int, rng: np.random.Generator) -> FloatArray:
        return sample(
            rng,
            self.profile["mean_soil_moisture"],
            self.config.SOIL_MOISTURE_STD,
            days,
            self.config.PERCENT_RANGE,
        )

    def collect_observations(
        self, days: int, rng: np.random.Generator
    ) -> EarthObservation:
        nir, red = self.capture_image_data(days, rng)
        return EarthObservation(
            satellite_id=self.satellite_id,
            satellite_name=self.name,
            region=self.region,
            land_surface_temperature=self.measure_land_surface_temperature(days, rng),
            soil_moisture=self.measure_soil_moisture(days, rng),
            ndvi=NDVIResult(nir, red),
        )


def simulate(days: int) -> SimulationResult:
    rng = np.random.default_rng()
    weather, earth = {}, {}
    satellites = []
    for index, region in enumerate(config.REGION_PROFILES, start=1):
        weather_satellite = WeatherSatellite(index, region)
        earth_satellite = EarthObservationSatellite(index, region)
        weather[region] = weather_satellite.collect_observations(days, rng)
        earth[region] = earth_satellite.collect_observations(days, rng)
        satellites.extend((weather_satellite, earth_satellite))

    return SimulationResult(days, satellites, weather, earth)


def compare_regions(result: SimulationResult) -> dict[str, dict[str, float]]:
    return {
        region: {
            "mean_temperature": float(np.mean(weather.temperature)),
            "mean_humidity": float(np.mean(weather.humidity)),
            "mean_soil_moisture": float(np.mean(result.earth[region].soil_moisture)),
            "mean_ndvi": result.earth[region].ndvi.mean,
        }
        for region, weather in result.weather.items()
    }
