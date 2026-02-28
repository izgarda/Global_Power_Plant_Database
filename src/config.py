from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_PATH = ROOT / "data" / "raw" / "global_power_plant_database.csv"
OUT_PATH = ROOT / "data" / "processed"