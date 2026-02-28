import pandas as pd
import numpy as np
import pycountry_convert as pc

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    '''
    Crea cuatro nuevas columnas:
    - is_renewable: True si el combustible es renovable, False en caso contrario
    - continent: continente al que pertenece el país de la planta
    - capacity_factor: generación anual promedio / capacidad instalada *24*365/1000
    - has_data: True si la planta reporta datos de generación en al menos un año, False si no reporta datos en ningún año
    '''
    # Agregamos la clumna is_renewable
    renovables = ['Solar', 'Hydro', 'Wind', 'Biomass','Waste', 'Geothermal', 'Storage', 'Wave and Tidal']
    df.insert(5, 'is_renewable', df['primary_fuel'].apply(lambda x: True if x in renovables else False))

    # Agregamos la columna continent para identificar el continente de cada planta
    def country_to_continent(country_name):
        nombres_continentes = {
            'AF': 'Africa',
            'AS': 'Asia',
            'EU': 'Europe',
            'NA': 'North America',
            'SA': 'South America',
            'OC': 'Oceania'
        }
        try:
            country_alpha2 = pc.country_name_to_country_alpha2(country_name) # Convertir el nombre del país a su código alpha-2
            continent_code = pc.country_alpha2_to_continent_code(country_alpha2) # Convertir el código alpha-2 del país a su código de continente
            return nombres_continentes.get(continent_code, 'Unknown') # Devolver el nombre del continente o 'Unknown' si no se encuentra
        except:
            return 'Unknown' # En caso de que el país no se pueda convertir, devolvemos 'Unknown'
        
    df.insert(2, 'continent', df['country'].apply(country_to_continent))

    df['capacity_factor'] = df[[f'generation_gwh_{year}' for year in range(2013, 2020)]].mean(axis=1) / ((df['capacity_mw'] * 24 * 365) / 1000)
    # * Corrección de outliers en capacity factor (valores mayores a 1 o menores a 0)
    # Los valores negativos los vamos a corregir a 0, ya que no tiene sentido tener un capacity_factor negativo
    df['capacity_factor'] = df['capacity_factor'].clip(lower=0)
    # Los valores mayores que uno los vamos a interpretar como NaN ya que no queremos inducir capacidades perfectas en los datos, y es más probable que se trate de un error de reportes
    df.loc[df['capacity_factor'] > 1, 'capacity_factor'] = np.nan

    # Nueva columna para indentificar las plantas que no reportan generación en ningún año

    columnas_generacion = [f'generation_gwh_{year}' for year in range(2013, 2020)] # Lista de columnas de generación

    df['no_data'] = df[columnas_generacion].isnull().all(axis=1) # Si todas las columnas de generación son nulas, entonces no_data es True, si al menos una tiene datos, no_data es False
    df['has_data'] = ~df['no_data'] # Columna inversa de no_data para identificar las plantas que sí reportan datos
    # Calculo del porcentaje de centrales sin datos de generación

    return df