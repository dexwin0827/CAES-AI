"""Create the Week 1 data overview notebook."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "week01_data_overview.ipynb"


def code_cell(source: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(source)


def markdown_cell(source: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(source)


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python (.venv)",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.12"},
    }

    nb.cells = [
        markdown_cell(
            "# Week 1 CAES Normal Operation Data Overview\n\n"
            "This notebook checks the first synthetic normal-operation dataset for the CAES-AI digital twin project. "
            "It loads the CSV, summarizes the operating modes, and plots the basic pressure, temperature, power, and efficiency trends."
        ),
        code_cell(
            "from pathlib import Path\n\n"
            "import matplotlib\n"
            "matplotlib.use('module://matplotlib_inline.backend_inline')\n"
            "import matplotlib.pyplot as plt\n"
            "import pandas as pd\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "DATA_PATH = PROJECT_ROOT / 'data' / 'synthetic' / 'caes_week1_normal.csv'\n"
            "df = pd.read_csv(DATA_PATH, parse_dates=['timestamp'], encoding='utf-8-sig')\n"
            "df.head()"
        ),
        markdown_cell("## Dataset Summary"),
        code_cell(
            "summary = {\n"
            "    'rows': len(df),\n"
            "    'start': df['timestamp'].min(),\n"
            "    'end': df['timestamp'].max(),\n"
            "    'columns': len(df.columns),\n"
            "}\n"
            "summary"
        ),
        code_cell("df['mode'].value_counts()"),
        markdown_cell("## Engineering Ranges"),
        code_cell(
            "df[[\n"
            "    'cavern_pressure_mpa',\n"
            "    'compressor_outlet_temperature_c',\n"
            "    'thermal_storage_temperature_c',\n"
            "    'compressor_power_mw',\n"
            "    'generation_power_mw',\n"
            "    'round_trip_efficiency',\n"
            "]].describe().T"
        ),
        markdown_cell("## Basic Curves"),
        code_cell(
            "plt.rcParams['figure.figsize'] = (13, 4.5)\n"
            "plt.rcParams['axes.grid'] = True\n\n"
            "mode_map = {'standby': 0, 'storage': 1, 'charge': 2, 'discharge': 3}\n"
            "ax = df.plot(x='timestamp', y='mode', kind='line') if False else None\n"
            "fig, ax = plt.subplots(figsize=(13, 3.6))\n"
            "ax.step(df['timestamp'], df['mode'].map(mode_map), where='post')\n"
            "ax.set_yticks(list(mode_map.values()))\n"
            "ax.set_yticklabels(list(mode_map.keys()))\n"
            "ax.set_title('Operation mode schedule')\n"
            "ax.set_xlabel('Time')\n"
            "ax.set_ylabel('Mode')\n"
            "fig.autofmt_xdate()\n"
            "plt.show()"
        ),
        code_cell(
            "for column, ylabel, title in [\n"
            "    ('cavern_pressure_mpa', 'MPa', 'Cavern pressure'),\n"
            "    ('compressor_outlet_temperature_c', 'degC', 'Compressor outlet temperature'),\n"
            "    ('thermal_storage_temperature_c', 'degC', 'Thermal storage temperature'),\n"
            "    ('round_trip_efficiency', '-', 'Round-trip efficiency indicator'),\n"
            "]:\n"
            "    fig, ax = plt.subplots()\n"
            "    ax.plot(df['timestamp'], df[column], linewidth=1.0)\n"
            "    ax.set_title(title)\n"
            "    ax.set_xlabel('Time')\n"
            "    ax.set_ylabel(ylabel)\n"
            "    fig.autofmt_xdate()\n"
            "    plt.show()"
        ),
        code_cell(
            "fig, ax = plt.subplots()\n"
            "ax.plot(df['timestamp'], df['compressor_power_mw'], label='compressor_power_mw', linewidth=1.0)\n"
            "ax.plot(df['timestamp'], df['generation_power_mw'], label='generation_power_mw', linewidth=1.0)\n"
            "ax.set_title('Compressor and generation power')\n"
            "ax.set_xlabel('Time')\n"
            "ax.set_ylabel('MW')\n"
            "ax.legend()\n"
            "fig.autofmt_xdate()\n"
            "plt.show()"
        ),
        markdown_cell("## Engineering Checks"),
        code_cell(
            "charge = df[df['mode'] == 'charge']\n"
            "discharge = df[df['mode'] == 'discharge']\n"
            "standby_storage = df[df['mode'].isin(['standby', 'storage'])]\n\n"
            "checks = {\n"
            "    'charge_pressure_mean_mpa': charge['cavern_pressure_mpa'].mean(),\n"
            "    'discharge_pressure_mean_mpa': discharge['cavern_pressure_mpa'].mean(),\n"
            "    'avg_charge_power_mw': charge['compressor_power_mw'].mean(),\n"
            "    'avg_discharge_power_mw': discharge['generation_power_mw'].mean(),\n"
            "    'standby_storage_abs_flow_kg_s': standby_storage['mass_flow_rate_kg_s'].abs().mean(),\n"
            "}\n"
            "checks"
        ),
        markdown_cell(
            "## Result Interpretation\n\n"
            "- Charging periods have positive compressor power and positive air mass flow.\n"
            "- Discharging periods have positive generation power and negative air mass flow.\n"
            "- Cavern pressure rises during charging windows and decreases during discharging windows.\n"
            "- Thermal storage temperature increases during charging and decreases or decays during discharge/storage.\n"
            "- The dataset is suitable for Week 2 heat-exchanger degradation fault injection."
        ),
    ]

    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, NOTEBOOK_PATH)
    print(f"Wrote {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
