import contextlib
import io
import unittest

import numpy as np

from data import (
    EarthObservation,
    NDVIResult,
    SimulationResult,
    WeatherObservation,
)
from satellites import EarthObservationSatellite, WeatherSatellite, simulate


class SatelliteTests(unittest.TestCase):
    def test_satellites_have_distinct_metadata_and_orbital_operations(self) -> None:
        result = simulate(days=7)
        weather_satellites = [
            satellite
            for satellite in result.satellites
            if isinstance(satellite, WeatherSatellite)
        ]
        earth_satellites = [
            satellite
            for satellite in result.satellites
            if isinstance(satellite, EarthObservationSatellite)
        ]

        self.assertGreaterEqual(len(weather_satellites), 2)
        self.assertGreaterEqual(len(earth_satellites), 2)
        self.assertEqual(len({sat.satellite_id for sat in result.satellites}), 6)
        self.assertGreater(len({sat.orbital_speed for sat in weather_satellites}), 1)

        satellite = weather_satellites[0]
        self.assertAlmostEqual(
            satellite.calculate_orbital_distance(120.0),
            satellite.orbital_speed * 120.0,
        )
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(satellite.display_status())
            self.assertFalse(satellite.display_status(satellite.mission_duration))

    def test_satellites_return_seven_days_of_observations(self) -> None:
        result = simulate(days=7)
        weather = result.weather["North"]
        earth = result.earth["North"]
        earth_satellite = next(
            satellite
            for satellite in result.satellites
            if isinstance(satellite, EarthObservationSatellite)
            and satellite.region == "North"
        )

        self.assertEqual(weather.temperature.shape, (7,))
        self.assertEqual(weather.humidity.shape, (7,))
        self.assertTrue(
            np.all((weather.humidity >= 0) & (weather.humidity <= 100))
        )
        self.assertEqual(earth.ndvi.nir.shape, (7, earth_satellite.pixel_count))
        self.assertEqual(earth.ndvi.red.shape, earth.ndvi.nir.shape)
        self.assertEqual(earth.ndvi.daily_mean.shape, (7,))
        self.assertEqual(earth.land_surface_temperature.shape, (7,))
        self.assertEqual(earth.soil_moisture.shape, (7,))
        self.assertTrue(
            np.all((earth.soil_moisture >= 0) & (earth.soil_moisture <= 100))
        )

    def test_vegetation_classification_matches_required_bands(self) -> None:
        values = np.array([0.19, 0.2, 0.4, 0.6, 0.61], dtype=np.float64)
        nir = ((1.0 + values) / 2.0).reshape(5, 1)
        red = ((1.0 - values) / 2.0).reshape(5, 1)
        classify = NDVIResult(nir, red).classify_vegetation

        self.assertEqual(classify(0.19), "Very low vegetation")
        self.assertEqual(classify(0.2), "Low vegetation")
        self.assertEqual(classify(0.4), "Moderate vegetation")
        self.assertEqual(classify(0.6), "Moderate vegetation")
        self.assertEqual(classify(0.61), "Healthy vegetation")

    def test_simulation_result_reports_each_alert_condition(self) -> None:
        target_ndvi = np.array([0.1, 0.5, 0.9], dtype=np.float64)
        nir = ((1.0 + target_ndvi) / 2.0).reshape(3, 1)
        red = ((1.0 - target_ndvi) / 2.0).reshape(3, 1)
        weather = WeatherObservation(
            satellite_id="WS-01",
            satellite_name="Weather-1",
            region="North",
            temperature=np.array([36.0, 20.0, 20.0]),
            humidity=np.array([50.0, 90.0, 50.0]),
        )
        earth = EarthObservation(
            satellite_id="EO-01",
            satellite_name="Earth-Observer-1",
            region="North",
            land_surface_temperature=np.array([20.0, 21.0, 22.0]),
            soil_moisture=np.array([10.0, 30.0, 30.0]),
            ndvi=NDVIResult(nir, red),
        )
        result = SimulationResult(
            3,
            simulate(days=1).satellites,
            {"North": weather},
            {"North": earth},
        )

        concerns = result.analyse_environment()
        self.assertEqual(len(concerns), 4)
        self.assertEqual(
            {concern[2]: tuple(concern[3]) for concern in concerns},
            {
                "temperature": (1,),
                "humidity": (2,),
                "soil moisture": (1,),
                "NDVI": (1,),
            },
        )
        self.assertTrue(all(concern[4] != "Within limits" for concern in concerns))


if __name__ == "__main__":
    unittest.main()
