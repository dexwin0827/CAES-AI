"""Generate Week 1 normal-operation synthetic data for a CAES plant.

The model is intentionally simple. It is a first engineering data loop, not a
validated thermodynamic simulator. The goal is to create trend-consistent
sensor data for visualization, variable checks, and later fault injection.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "synthetic" / "caes_week1_normal.csv"


@dataclass(frozen=True)
class SimulationConfig:
    start: str = "2026-06-01 00:00:00"
    days: int = 7
    frequency: str = "1min"
    random_seed: int = 42


def classify_mode(hour: int) -> str:
    """Return a simple daily operation mode."""
    if 0 <= hour < 6:
        return "charge"
    if 8 <= hour < 12:
        return "discharge"
    if 18 <= hour < 22:
        return "discharge"
    if 12 <= hour < 18 or 22 <= hour < 24:
        return "storage"
    return "standby"


def mode_to_power(mode: str, minute_of_day: int, rng: np.random.Generator) -> tuple[float, float, float]:
    """Return compressor power, generation power, and air mass flow."""
    daily_angle = 2.0 * np.pi * minute_of_day / 1440.0
    if mode == "charge":
        compressor_power = 268.0 + 18.0 * np.sin(daily_angle) + rng.normal(0.0, 2.5)
        generation_power = 0.0
        mass_flow = 365.0 + 18.0 * np.sin(daily_angle + 0.4) + rng.normal(0.0, 2.0)
    elif mode == "discharge":
        compressor_power = 0.0
        generation_power = 205.0 + 14.0 * np.sin(daily_angle + 0.8) + rng.normal(0.0, 2.0)
        mass_flow = -(315.0 + 16.0 * np.sin(daily_angle + 1.1) + rng.normal(0.0, 2.0))
    elif mode == "storage":
        compressor_power = 0.0
        generation_power = 0.0
        mass_flow = rng.normal(0.0, 0.35)
    else:
        compressor_power = 0.0
        generation_power = 0.0
        mass_flow = rng.normal(0.0, 0.2)

    return max(compressor_power, 0.0), max(generation_power, 0.0), mass_flow


def generate_normal_data(config: SimulationConfig) -> pd.DataFrame:
    """Generate trend-consistent normal-operation CAES data."""
    rng = np.random.default_rng(config.random_seed)
    periods = config.days * 24 * 60
    timestamps = pd.date_range(config.start, periods=periods, freq=config.frequency)

    cavern_pressure = 7.20
    thermal_storage_temperature = 345.0
    round_trip_efficiency = 0.663

    rows: list[dict[str, object]] = []
    for idx, timestamp in enumerate(timestamps):
        minute_of_day = timestamp.hour * 60 + timestamp.minute
        mode = classify_mode(timestamp.hour)
        compressor_power, generation_power, mass_flow = mode_to_power(mode, minute_of_day, rng)

        ambient_temperature = 22.0 + 5.0 * np.sin(2.0 * np.pi * (minute_of_day - 360) / 1440.0)
        ambient_temperature += rng.normal(0.0, 0.25)

        if mode == "charge":
            pressure_delta = 0.00077 * (compressor_power / 268.0) + rng.normal(0.0, 0.00005)
            thermal_delta = 0.030 * (compressor_power / 268.0) - 0.0018 * (thermal_storage_temperature - ambient_temperature)
            compressor_outlet_pressure = cavern_pressure + 0.58 + rng.normal(0.0, 0.015)
            compressor_outlet_temperature = 218.0 + 0.18 * (compressor_power - 260.0)
            compressor_outlet_temperature += 0.75 * (ambient_temperature - 22.0) + rng.normal(0.0, 1.2)
            round_trip_efficiency += 0.000006 * (0.668 - round_trip_efficiency)
        elif mode == "discharge":
            pressure_delta = -0.00058 * (generation_power / 205.0) + rng.normal(0.0, 0.00005)
            thermal_delta = -0.026 * (generation_power / 205.0) - 0.0012 * (thermal_storage_temperature - ambient_temperature)
            compressor_outlet_pressure = 0.0
            compressor_outlet_temperature = ambient_temperature + rng.normal(0.0, 0.4)
            round_trip_efficiency += 0.00001 * (0.655 - round_trip_efficiency)
        elif mode == "storage":
            pressure_delta = rng.normal(0.0, 0.000015)
            thermal_delta = -0.0015 * (thermal_storage_temperature - ambient_temperature)
            compressor_outlet_pressure = 0.0
            compressor_outlet_temperature = ambient_temperature + rng.normal(0.0, 0.35)
            round_trip_efficiency += 0.000004 * (0.660 - round_trip_efficiency)
        else:
            pressure_delta = rng.normal(0.0, 0.00001)
            thermal_delta = -0.0018 * (thermal_storage_temperature - ambient_temperature)
            compressor_outlet_pressure = 0.0
            compressor_outlet_temperature = ambient_temperature + rng.normal(0.0, 0.35)
            round_trip_efficiency += 0.000004 * (0.660 - round_trip_efficiency)

        cavern_pressure = float(np.clip(cavern_pressure + pressure_delta, 5.8, 10.2))
        thermal_storage_temperature = float(np.clip(thermal_storage_temperature + thermal_delta, 250.0, 565.0))
        round_trip_efficiency = float(np.clip(round_trip_efficiency + rng.normal(0.0, 0.00015), 0.61, 0.71))

        cavern_temperature = 31.0 + 2.2 * (cavern_pressure - 7.0) + rng.normal(0.0, 0.15)
        expander_inlet_pressure = cavern_pressure - 0.22 if mode == "discharge" else 0.0
        expander_inlet_temperature = (
            0.78 * thermal_storage_temperature + 0.22 * ambient_temperature + rng.normal(0.0, 0.8)
            if mode == "discharge"
            else 0.0
        )
        heat_exchanger_effectiveness = 0.88 + rng.normal(0.0, 0.004)
        compressor_isentropic_efficiency = 0.835 + rng.normal(0.0, 0.004)
        expander_isentropic_efficiency = 0.862 + rng.normal(0.0, 0.004)

        rows.append(
            {
                "timestamp": timestamp,
                "mode": mode,
                "ambient_temperature_c": round(ambient_temperature, 3),
                "cavern_pressure_mpa": round(cavern_pressure, 4),
                "cavern_temperature_c": round(cavern_temperature, 3),
                "compressor_outlet_pressure_mpa": round(max(compressor_outlet_pressure, 0.0), 4),
                "compressor_outlet_temperature_c": round(compressor_outlet_temperature, 3),
                "thermal_storage_temperature_c": round(thermal_storage_temperature, 3),
                "mass_flow_rate_kg_s": round(mass_flow, 3),
                "compressor_power_mw": round(compressor_power, 3),
                "generation_power_mw": round(generation_power, 3),
                "expander_inlet_pressure_mpa": round(max(expander_inlet_pressure, 0.0), 4),
                "expander_inlet_temperature_c": round(max(expander_inlet_temperature, 0.0), 3),
                "heat_exchanger_effectiveness": round(float(np.clip(heat_exchanger_effectiveness, 0.84, 0.91)), 4),
                "compressor_isentropic_efficiency": round(float(np.clip(compressor_isentropic_efficiency, 0.80, 0.86)), 4),
                "expander_isentropic_efficiency": round(float(np.clip(expander_isentropic_efficiency, 0.83, 0.89)), 4),
                "round_trip_efficiency": round(round_trip_efficiency, 4),
                "fault_type": "normal",
            }
        )

    return pd.DataFrame(rows)


def summarize_data(df: pd.DataFrame) -> dict[str, object]:
    """Return compact engineering checks for reporting."""
    charge = df[df["mode"] == "charge"]
    discharge = df[df["mode"] == "discharge"]
    return {
        "rows": int(len(df)),
        "start": str(df["timestamp"].iloc[0]),
        "end": str(df["timestamp"].iloc[-1]),
        "modes": df["mode"].value_counts().to_dict(),
        "pressure_min_mpa": float(df["cavern_pressure_mpa"].min()),
        "pressure_max_mpa": float(df["cavern_pressure_mpa"].max()),
        "avg_charge_power_mw": float(charge["compressor_power_mw"].mean()),
        "avg_discharge_power_mw": float(discharge["generation_power_mw"].mean()),
        "efficiency_mean": float(df["round_trip_efficiency"].mean()),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Week 1 normal CAES synthetic data.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output CSV path.")
    parser.add_argument("--days", type=int, default=7, help="Number of days to simulate.")
    parser.add_argument("--start", default="2026-06-01 00:00:00", help="Simulation start timestamp.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = SimulationConfig(start=args.start, days=args.days, random_seed=args.seed)
    df = generate_normal_data(config)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")

    summary = summarize_data(df)
    print(f"Wrote {args.output}")
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()

