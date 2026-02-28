from src.config import RAW_PATH, OUT_PATH
from src.io import load_csv
from src.cleaning import clean, clean_generation
from src.features import build_features
from src.utils import assert_columns
from src.viz import plot_graph, plot_factor_capacity


def main():
    df = load_csv(RAW_PATH)
    df = clean(df)
    df = build_features(df)
    assert_columns(df, ['is_renewable', 'continent', 'capacity_factor', 'primary_fuel', 'country', 'capacity_mw', *[f'generation_gwh_{year}' for year in range(2013, 2020)]])
    df.to_csv(f"{OUT_PATH}/cleaned.csv", index=False)

    plot_graph(df)

    df = clean_generation(df)
    plot_factor_capacity(df)
    df.to_csv(f"{OUT_PATH}/cleaned_generation.csv", index=False)

if __name__ == "__main__":
    main()
