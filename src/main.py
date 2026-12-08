from pathlib import Path

from config import SIMULATION_DAYS
from console_report import generate_report
from environment_analysis import analyse_environment
from plots import plot_simulation
from simulation import simulate

OUTPUT_DIRECTORY = Path("outputs")


def main() -> None:
    satellite_data = simulate(days=SIMULATION_DAYS)
    concerns = analyse_environment(satellite_data)
    generate_report(satellite_data, concerns)
    chart_paths = plot_simulation(satellite_data, OUTPUT_DIRECTORY)
    print(f"\nCharts saved to {OUTPUT_DIRECTORY.resolve()}:")
    for chart_path in chart_paths:
        print(f"  - {chart_path.name}")


if __name__ == "__main__":
    main()
