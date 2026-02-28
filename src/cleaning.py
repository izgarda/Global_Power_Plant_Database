import pandas as pd


def clean(df: pd.DataFrame) -> pd.DataFrame:
    relevant_columns = ['country', 'country_long', 'name', 'capacity_mw', 'primary_fuel', 'generation_gwh_2013', 'generation_gwh_2014', 'generation_gwh_2015', 'generation_gwh_2016', 'generation_gwh_2017', 'generation_gwh_2018', 'generation_gwh_2019']
    df = df[relevant_columns]
    return df

def clean_generation(df: pd.DataFrame) -> pd.DataFrame:
    columnas_generacion = [f'generation_gwh_{year}' for year in range(2013, 2020)]
    df = df.dropna(subset=columnas_generacion, how='all').copy()
    df = df.drop(columns=['no_data', 'has_data'])
    return df