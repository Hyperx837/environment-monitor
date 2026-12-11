"""Print satellite observations, comparisons, and environmental alerts."""

from config import LIMITS
from data import MetricSummary, SimulationResult
from satellites import compare_regions


def generate_report(
    result: SimulationResult,
    concerns: list[tuple] | None = None,
) -> None:
    print("=" * 72)
    print("SATELLITE ENVIRONMENTAL MONITORING REPORT")
    print(f"Simulation period: {len(result.days)} days")
    print("=" * 72)

    print("\nSATELLITES")
    for satellite in result.satellites:
        satellite.display_details()
        satellite.display_status()

    print("\nREGIONAL OBSERVATIONS")
    for region, weather in result.weather.items():
        earth = result.earth[region]
        temperature = MetricSummary(weather.temperature)
        humidity = MetricSummary(weather.humidity)
        soil = MetricSummary(earth.soil_moisture)
        land_surface_temperature = MetricSummary(earth.land_surface_temperature)
        vegetation = earth.ndvi
        print(f"\n{region}")
        print(
            f"  Temperature: mean {temperature.mean:.1f}°C "
            f"(range {temperature.minimum:.1f}–{temperature.maximum:.1f}°C; "
            f"std dev {temperature.standard_deviation:.1f}°C; "
            f"max day {temperature.maximum_day})"
        )
        print(
            f"  Humidity:    mean {humidity.mean:.1f}% "
            f"(range {humidity.minimum:.1f}–{humidity.maximum:.1f}%)"
        )
        print(
            f"  Soil moisture: mean {soil.mean:.1f}% "
            f"(range {soil.minimum:.1f}–{soil.maximum:.1f}%; "
            f"minimum day {soil.minimum_day})"
        )
        print(f"  Land surface temperature: mean {land_surface_temperature.mean:.1f}°C")
        print(
            "  Daily mean NDVI: "
            + ", ".join(f"{value:.2f}" for value in vegetation.daily_mean)
        )
        print(
            f"  NDVI overall: mean {vegetation.mean:.2f}, "
            f"min {vegetation.minimum:.2f} on day {vegetation.minimum_day}, "
            f"max {vegetation.maximum:.2f} on day {vegetation.maximum_day}"
        )
        print(f"  Vegetation status: {vegetation.vegetation_status}")
        print(
            "  Daily vegetation status: "
            + ", ".join(vegetation.daily_vegetation_status)
        )
        print(
            f"  Weather satellite: {weather.satellite_name}; "
            f"Earth-observation satellite: {earth.satellite_name}"
        )

    print("\nSATELLITE COMPARISON")
    for region, metrics in compare_regions(result).items():
        print(
            f"  {region} ({result.weather[region].satellite_name} / "
            f"{result.earth[region].satellite_name}): "
            f"temperature {metrics['mean_temperature']:.1f}°C, "
            f"humidity {metrics['mean_humidity']:.1f}%, "
            f"soil moisture {metrics['mean_soil_moisture']:.1f}%, "
            f"NDVI {metrics['mean_ndvi']:.2f}"
        )

    print("\nENVIRONMENTAL CONCERNS")
    reported_concerns = (
        concerns if concerns is not None else result.analyse_environment()
    )
    for concern in reported_concerns:
        (region, satellite_name, metric, days, message) = concern
        threshold, direction = LIMITS[metric]
        day_count = len(days)
        day_list = ", ".join(map(str, days)) if days else "none"
        print(
            f"  - {region} ({satellite_name}): "
            f"{metric} {direction} {threshold:g} "
            f"on {day_count} day(s) [{day_list}] — {message}"
        )

    print("\nREGIONAL SUMMARY")
    for region, metrics in compare_regions(result).items():
        print(
            f"  {region}: {metrics['mean_temperature']:.1f}°C mean temperature, "
            f"{metrics['mean_soil_moisture']:.1f}% mean soil moisture, "
            f"{metrics['mean_ndvi']:.2f} mean NDVI"
        )
    print("=" * 72)
