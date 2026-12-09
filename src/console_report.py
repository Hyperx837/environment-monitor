"""Print simulation summaries and environmental alerts to the console."""

from data import MetricSummary, NDVIResult, SimulationResult
from simulation import compare_regions


def generate_report(result: SimulationResult, concerns: list[tuple]) -> None:
    print("=" * 72)
    print("SATELLITE ENVIRONMENTAL MONITORING REPORT")
    print(f"Simulation period: {len(result.days)} days")
    print("=" * 72)

    print("\nSATELLITES")
    for satellite in result.satellites:
        satellite.describe()

    print("\nREGIONAL OBSERVATIONS")
    for region, weather in result.weather.items():
        temperature = MetricSummary(weather.temperature)
        humidity = MetricSummary(weather.humidity)
        soil = MetricSummary(weather.soil_moisture)
        vegetation: NDVIResult = result.ndvi[region]
        print(f"\n{region}")
        print(
            f"  Temperature: mean {temperature.mean:.1f}°C "
            f"(range {temperature.minimum:.1f}–{temperature.maximum:.1f}°C; "
            f"std dev {temperature.standard_deviation:.1f}°C)"
        )
        print(
            f"  Humidity:    mean {humidity.mean:.1f}% "
            f"(range {humidity.minimum:.1f}–{humidity.maximum:.1f}%)"
        )
        print(
            f"  Soil moisture: mean {soil.mean:.1f}% "
            f"(range {soil.minimum:.1f}–{soil.maximum:.1f}%)"
        )
        print(
            "  Daily mean NDVI: "
            + ", ".join(f"{value:.2f}" for value in vegetation.daily_mean)
        )
        print(
            f"  NDVI overall: mean {vegetation.mean:.2f}, "
            f"min {vegetation.minimum:.2f}, max {vegetation.maximum:.2f}"
        )
        print(f"  Vegetation status: {vegetation.vegetation_status}")

    print("\nENVIRONMENTAL CONCERNS")
    if concerns:
        for region, metric, days, threshold, direction in concerns:
            print(f"  - {region}: {metric} {direction} {threshold:g} on days {days}")
    else:
        print("  No threshold alerts were detected.")

    print("\nREGIONAL SUMMARY")
    for region, metrics in compare_regions(result).items():
        print(
            f"  {region}: {metrics['mean_temperature']:.1f}°C mean temperature, "
            f"{metrics['mean_soil_moisture']:.1f}% mean soil moisture, "
            f"{metrics['mean_ndvi']:.2f} mean NDVI"
        )
    print("=" * 72)
