import argparse
from pathlib import Path

from .analytics.environment import analyse_environment
from .analytics.simulation import simulate
from .config import PIXELS_PER_OBSERVATION, REGION_PROFILES, SIMULATION_DAYS
from .reporting.console_report import print_report
from .satellites import (
    EarthObservationSatellite,
    Satellite,
    WeatherSatellite,
)
from .visualization.plots import plot_simulation


# Group members (fill in all six names and EN numbers before submission):
# 1. Name - EN number
# 2. Name - EN number
# 3. Name - EN number
# 4. Name - EN number
# 5. Name - EN number
# 6. Name - EN number
def _create_satellites() -> tuple[Satellite, ...]:
    satellites: list[WeatherSatellite | EarthObservationSatellite] = []
    for index, profile in enumerate(REGION_PROFILES, start=1):
        satellites.extend(
            (
                WeatherSatellite(
                    name=f"Weather-{index}",
                    region=profile.name,
                    orbit="polar",
                    altitude_km=705.0,
                ),
                EarthObservationSatellite(
                    name=f"Earth-Observer-{index}",
                    region=profile.name,
                    orbit="sun-synchronous",
                    altitude_km=600.0,
                    pixel_count=PIXELS_PER_OBSERVATION,
                ),
            )
        )
    return tuple(satellites)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a seven-day satellite environmental monitoring simulation."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="directory where the four PNG charts are saved (default: outputs)",
    )
    args = parser.parse_args()

    result = simulate(_create_satellites(), days=SIMULATION_DAYS)
    concerns = analyse_environment(result)
    print_report(result, concerns)
    chart_paths = plot_simulation(result, args.output_dir)
    print(f"\nCharts saved to {args.output_dir.resolve()}:")
    for chart_path in chart_paths:
        print(f"  - {chart_path.name}")
