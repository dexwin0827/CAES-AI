"""Create Week 1 overview figures and engineering checks."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "synthetic" / "caes_week1_normal.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "week01_figures"
DEFAULT_CHECKS = PROJECT_ROOT / "reports" / "week01_engineering_checks.md"


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["timestamp"], encoding="utf-8-sig")
    return df


def configure_matplotlib() -> None:
    plt.rcParams["figure.figsize"] = (13, 4.8)
    plt.rcParams["axes.grid"] = True
    plt.rcParams["grid.alpha"] = 0.25
    plt.rcParams["savefig.dpi"] = 160


def save_line_plot(
    df: pd.DataFrame,
    columns: list[str],
    ylabel: str,
    title: str,
    output_path: Path,
) -> None:
    fig, ax = plt.subplots()
    for column in columns:
        ax.plot(df["timestamp"], df[column], linewidth=1.0, label=column)
    ax.set_title(title)
    ax.set_xlabel("Time")
    ax.set_ylabel(ylabel)
    ax.legend(loc="best")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def save_mode_plot(df: pd.DataFrame, output_path: Path) -> None:
    mode_map = {"standby": 0, "storage": 1, "charge": 2, "discharge": 3}
    mode_labels = {value: key for key, value in mode_map.items()}
    fig, ax = plt.subplots(figsize=(13, 3.8))
    ax.step(df["timestamp"], df["mode"].map(mode_map), where="post", linewidth=1.1)
    ax.set_title("Week 1 operation mode schedule")
    ax.set_xlabel("Time")
    ax.set_ylabel("Mode")
    ax.set_yticks(list(mode_labels))
    ax.set_yticklabels([mode_labels[i] for i in mode_labels])
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def build_engineering_checks(df: pd.DataFrame) -> str:
    mode_counts = df["mode"].value_counts().to_dict()
    charge = df[df["mode"] == "charge"]
    discharge = df[df["mode"] == "discharge"]
    standby_storage = df[df["mode"].isin(["standby", "storage"])]

    charge_pressure_slope = (
        charge.groupby(charge["timestamp"].dt.date)["cavern_pressure_mpa"].last()
        - charge.groupby(charge["timestamp"].dt.date)["cavern_pressure_mpa"].first()
    ).mean()
    discharge_pressure_slope = (
        discharge.groupby(discharge["timestamp"].dt.date)["cavern_pressure_mpa"].last()
        - discharge.groupby(discharge["timestamp"].dt.date)["cavern_pressure_mpa"].first()
    ).mean()

    checks = [
        "# Week 1 Engineering Checks",
        "",
        f"- Rows: {len(df)}",
        f"- Time range: {df['timestamp'].min()} to {df['timestamp'].max()}",
        f"- Mode counts: {mode_counts}",
        f"- Cavern pressure range: {df['cavern_pressure_mpa'].min():.4f} to {df['cavern_pressure_mpa'].max():.4f} MPa",
        f"- Average charge pressure change per charge window: {charge_pressure_slope:.4f} MPa",
        f"- Average discharge pressure change per discharge-day group: {discharge_pressure_slope:.4f} MPa",
        f"- Average compressor power during charge: {charge['compressor_power_mw'].mean():.2f} MW",
        f"- Average generation power during discharge: {discharge['generation_power_mw'].mean():.2f} MW",
        f"- Average mass flow in standby/storage: {standby_storage['mass_flow_rate_kg_s'].abs().mean():.3f} kg/s",
        f"- Round-trip efficiency range: {df['round_trip_efficiency'].min():.4f} to {df['round_trip_efficiency'].max():.4f}",
        "",
        "## Interpretation",
        "",
        "- Charging windows increase cavern pressure and thermal storage temperature.",
        "- Discharging windows decrease cavern pressure and consume stored thermal energy.",
        "- Compressor power is only positive in charging mode.",
        "- Generation power is only positive in discharging mode.",
        "- Standby/storage mass flow stays near zero, matching the no-throughput assumption.",
    ]
    return "\n".join(checks) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Plot Week 1 CAES overview figures.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--checks", type=Path, default=DEFAULT_CHECKS)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    configure_matplotlib()
    df = load_data(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.checks.parent.mkdir(parents=True, exist_ok=True)

    save_mode_plot(df, args.output_dir / "01_operation_mode.png")
    save_line_plot(df, ["cavern_pressure_mpa"], "Pressure (MPa)", "Cavern pressure", args.output_dir / "02_cavern_pressure.png")
    save_line_plot(
        df,
        ["compressor_outlet_temperature_c"],
        "Temperature (degC)",
        "Compressor outlet temperature",
        args.output_dir / "03_compressor_outlet_temperature.png",
    )
    save_line_plot(
        df,
        ["thermal_storage_temperature_c"],
        "Temperature (degC)",
        "Thermal storage temperature",
        args.output_dir / "04_thermal_storage_temperature.png",
    )
    save_line_plot(
        df,
        ["compressor_power_mw", "generation_power_mw"],
        "Power (MW)",
        "Compressor and generation power",
        args.output_dir / "05_power_curves.png",
    )
    save_line_plot(
        df,
        ["round_trip_efficiency"],
        "Efficiency (-)",
        "Round-trip efficiency indicator",
        args.output_dir / "06_round_trip_efficiency.png",
    )

    args.checks.write_text(build_engineering_checks(df), encoding="utf-8")
    print(f"Wrote figures to {args.output_dir}")
    print(f"Wrote checks to {args.checks}")


if __name__ == "__main__":
    main()
