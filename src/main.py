"""Run the simulation, analysis, report, and chart generation."""

from config import OUTPUT_DIR, SIMULATION_DAYS
from console_report import generate_report
from environment_analysis import analyse_environment
from plots import plot_simulation
from simulation import simulate


def main() -> None:
    satellite_data = simulate(days=SIMULATION_DAYS)
    concerns = analyse_environment(satellite_data)
    generate_report(satellite_data, concerns)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    chart_paths = plot_simulation(satellite_data)
    print(f"\nCharts saved to {OUTPUT_DIR.resolve()}:")
    for chart_path in chart_paths:
        print(f"  - {chart_path.name}")


if __name__ == "__main__":
    main()
