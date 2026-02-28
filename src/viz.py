from matplotlib import ticker
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os




def plot_graph(df: pd.DataFrame) -> None:

    # Definimos el nombre de la carpeta
    carpeta_visuals = 'visuals'
    # Comprobamos si existe. Si no existe, la creamos.
    if not os.path.exists(carpeta_visuals):
        os.makedirs(carpeta_visuals)

    # ! GRÁFICO DE BARRAS: TOP PAÍSES MÁS TRANSPARENTES POR CONTINENTE (SEGUNDO CRITERIO DE ORDEN: TAMAÑO DE INFRAESTRUCTURA) ---
    # Agrupamos calculando la media (el %) Y el total de centrales (size) para desempatar
    df_transparencia = df.groupby(['continent', 'country_long'])['has_data'].agg(['mean', 'size']).reset_index()
    # Pasamos a porcentaje
    df_transparencia['con_datos_pct'] = df_transparencia['mean'] * 100
    # Ordenamos primero por transparencia y luego por tamaño de infraestructura
    df_transparencia = df_transparencia.sort_values(by=['con_datos_pct', 'size'], ascending=[False, False])
    # Creamos la figura
    fig, axes = plt.subplots(nrows=2, ncols=3, figsize=(18, 10))
    fig.suptitle('Top Países Más Transparentes por Continente\n(Segundo criterio de orden: Tamaño de Infraestructura)', 
                fontsize=16, fontweight='bold')
    axes = axes.flatten()
    continentes = [c for c in df['continent'].unique() if pd.notna(c) and c != 'Unknown']
    # Bucle que recorre cada contiente y grafica los países con mayor transparencia
    for i, continent in enumerate(continentes):
        # Filtramos por continente
        data_cont = df_transparencia[df_transparencia['continent'] == continent]
        
        # tomamos los paises más transparentes, en Europa hay más países con datos reportados, así que mostramos los 10 primeros, en el resto de continentes mostramos los 5 primeros
        if continent == 'Europe':
            top = data_cont.head(10)
        else:
            top = data_cont.head(6)
        
        # Graficamos con una paleta de colores de verde/azul (viridis) que denota algo "positivo"
        sns.barplot(data=top, x='con_datos_pct', y='country_long', hue='country_long', ax=axes[i], palette='viridis', legend=False)
        
        axes[i].grid(axis='x', linestyle='--', alpha=0.7)
        axes[i].set_title(f'Continent: {continent}', fontsize=12)
        axes[i].set_xlabel('Centrales con datos reportados (%)')
        axes[i].set_ylabel('')
        axes[i].set_xlim(0, 105)
    for j in range(len(continentes), len(axes)):
        fig.delaxes(axes[j])
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '1_paises_transparencia.png')
    plt.savefig(ruta_archivo)

    # ! GRÁFICO DE DONUTCHART: MIX ENERGÉTICO GLOBAL (CAPACIDAD INSTALADA) ---
    # Sumamos la capacidad instalada global por tipo de combustible
    mix_global = df.groupby('primary_fuel')['capacity_mw'].sum().sort_values(ascending=False)
    # Calculamos qué porcentaje representa cada uno
    porcentajes = (mix_global / mix_global.sum()) * 100
    # Definimos un umbral (ej. 2%)
    umbral = 2.0
    # Separamos los grandes de los pequeños
    grandes = mix_global[porcentajes >= umbral]
    pequenos = mix_global[porcentajes < umbral]
    # Agrupamos los pequeños en una nueva categoría 'Others'
    mix_final = grandes.copy()
    mix_final['Others (< 2% c/u)'] = pequenos.sum()
    # Volvemos a calcular los porcentajes finales para las etiquetas
    porcentajes_finales = (mix_final / mix_final.sum()) * 100
    # Representación gráfica (Donut Chart)
    plt.figure(figsize=(10, 7))
    # Colores personalizados (Gris para Others, oscuros para fósiles, vivos para renovables)
    # Asignaremos colores según el índice. Esto es un ejemplo general:
    colores = ["#4c4e51", '#e74c3c', '#3498db', "#a517cc", "#03e6f1", "#f1ad0f", "#efef12"] # 
    # Creamos el pie chart básico
    wedges, texts, autotexts = plt.pie(mix_final,  # type: ignore
                                    labels=mix_final.index, 
                                    autopct='%1.1f%%', 
                                    startangle=140, 
                                    colors=colores[:len(mix_final)],
                                    pctdistance=0.85, # Aleja un poco los porcentajes del centro
                                    wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    # Transformamos el Pie Chart en un Donut Chart dibujando un círculo blanco en el centro
    centro = plt.Circle((0,0), 0.70, fc='white') # type: ignore
    fig = plt.gcf()
    fig.gca().add_artist(centro)
    # Mejoramos el formato del texto
    plt.setp(autotexts, size=10, weight="bold", color="black")
    plt.setp(texts, size=11)
    # Título en el centro del Donut y título general
    plt.title('Mix Energético Global: Capacidad Instalada (MW)', fontsize=16, fontweight='bold', pad=20)
    plt.text(0, 0, 'Mix Global\nTotal', ha='center', va='center', fontsize=14, fontweight='bold', color='darkgray')
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '2_mix_energetico.png')
    plt.savefig(ruta_archivo)

    # ! GRÁFICO DE BARRAS DOBLE: LOS GIGANTES ABSOLUTOS VS LOS LÍDERES VERDES ---
    # ==========================================
    # PREPARACIÓN GRÁFICO 1: Los 10 Gigantes Absolutos
    # ==========================================
    # 1. Sumamos la capacidad total por país y sacamos el Top 10 mundial
    cap_total_pais = df.groupby('country_long')['capacity_mw'].sum()
    top10_gigantes = cap_total_pais.nlargest(10).index
    # 2. Filtramos el dataset solo para esos 10 gigantes
    df_gigantes = df[df['country_long'].isin(top10_gigantes)]
    # 3. Calculamos la proporción renovable de estos gigantes
    cap_gigantes = df_gigantes.groupby(['country_long', 'is_renewable'])['capacity_mw'].sum().unstack(fill_value=0) # Unstack para tener columnas True/False
    cap_gigantes['pct_renovable'] = (cap_gigantes[True] / (cap_gigantes[True] + cap_gigantes[False])) * 100
    # Ordenamos de mayor a menor porcentaje para que visualmente sea una "escalera"
    cap_gigantes = cap_gigantes.sort_values(by='pct_renovable', ascending=False)
    # ==========================================
    # PREPARACIÓN GRÁFICO 2: Los Líderes "Verdes" (> 10,000 MW)
    # ==========================================
    # 1. Calculamos la capacidad por tipo para TODOS los países
    cap_todos = df.groupby(['country_long', 'is_renewable'])['capacity_mw'].sum().unstack(fill_value=0)
    # 2. Calculamos el total y el porcentaje renovable
    cap_todos['total_mw'] = cap_todos[True] + cap_todos[False]
    cap_todos['pct_renovable'] = (cap_todos[True] / cap_todos['total_mw']) * 100
    # 3. Aplicamos el filtro de relevancia (10,000 MW)
    umbral_mw = 10000
    paises_verdes = cap_todos[cap_todos['total_mw'] >= umbral_mw]
    # 4. Sacamos el Top 10 de este grupo selecto
    top10_verdes = paises_verdes.sort_values(by='pct_renovable', ascending=False).head(10)
    # ==========================================
    # VISUALIZACIÓN EN UN SOLO PLOT
    # ==========================================
    fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(18, 7))
    fig.suptitle('Panorama Global: Capacidad Renovable Instalada', fontsize=18, fontweight='bold')
    # --- Subgráfico 1 (Izquierda): Los Gigantes ---
    # Usamos azul para separarlo mentalmente del gráfico 100% verde
    sns.barplot(x=cap_gigantes['pct_renovable'], y=cap_gigantes.index, ax=axes[0], palette='Blues_r')
    axes[0].set_title('TOP 10 Países con Mayor Capacidad Total Instalada', fontsize=14)
    axes[0].set_xlabel('% de Capacidad Renovable')
    axes[0].set_ylabel('')
    axes[0].set_xlim(0, 100)
    for container in axes[0].containers:
        axes[0].bar_label(container, fmt='%.1f%%', padding=5)
    # --- Subgráfico 2 (Derecha): Los Líderes Verdes ---
    sns.barplot(x=top10_verdes['pct_renovable'], y=top10_verdes.index, ax=axes[1], palette='Greens_r')
    axes[1].set_title('TOP 10 Países líderes energía renovable (Capacidad> 10.000 MW)', fontsize=14)
    axes[1].set_xlabel('% de Capacidad Renovable')
    axes[1].set_ylabel('')
    axes[1].set_xlim(0, 105) # Un poco más de límite para que quepa la etiqueta del 100%
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt='%.1f%%', padding=5)
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '3_gigantes_verdes.png')
    plt.savefig(ruta_archivo)

    # ! GRAFICO DE BARRAS DOBLE: DESCENTRALIZACIÓN: CANTIDAD VS CAPACIDAD (POR TIPO DE COMBUSTIBLE) ---
    # Calculamos el % de número de plantas construidas por tipo de combustible respecto al total mundial
    pct_plantas = df['primary_fuel'].value_counts(normalize=True) * 100
    # Calculamos el % de la capacidad total mundial (MW)
    cap_total_global = df['capacity_mw'].sum() # Capacidad total mundial para calcular el porcentaje
    pct_capacidad = (df.groupby('primary_fuel')['capacity_mw'].sum() / cap_total_global) * 100 # Porcentaje de capacidad por tipo de combustible respecto al total global
    # Unimos ambas métricas en un solo DataFrame
    df_comparativa = pd.DataFrame({'% Palantas instaladas': pct_plantas, '% Capacidad Total (MW)': pct_capacidad}).reset_index() # reset_index para convertir el índice (primary_fuel) en una columna normal
    # Ordenamos por Capacidad Total de mayor a menor
    df_comparativa = df_comparativa.sort_values(by='% Capacidad Total (MW)', ascending=False)
    # Transformamos a formato "largo" para usar el hue de seaborn
    df_melted_comp = df_comparativa.melt(id_vars='primary_fuel', var_name='Métrica', value_name='Porcentaje') # melt para tener una columna de Métrica (Cantidad vs Capacidad) y otra de Porcentaje, lo que facilita la comparación visual
    # ==========================================
    # 2. VISUALIZACIÓN (Barplot Doble)
    # ==========================================
    plt.figure(figsize=(14, 7))
    # Usamos seaborn barplot. 'dodge=True' (por defecto) pone las barras una al lado de la otra
    sns.barplot(data=df_melted_comp, x='primary_fuel', y='Porcentaje', hue='Métrica', palette=['#3498db', '#e74c3c'], edgecolor='white')
    # Título y etiquetas
    plt.title('DESCENTRALIZACIÓN: Cantidad vs Capacidad (por tipo de combustible)', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Tipo de Combustible Principal', fontsize=12)
    plt.ylabel('Porcentaje del Total Global (%)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.legend(loc='upper right')
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '4_descentralizacion.png')
    plt.savefig(ruta_archivo)

    # ! GRÁFICO DE BOXPLOT: ESCALA DE LAS PLANTAS POR TIPO DE COMBUSTIBLE (CAPACIDAD INSTALADA EN MW) ---
    # Calculamos la mediana de capacidad para cada combustible para ordenar el gráfico
    orden_capacidad = df.groupby('primary_fuel')['capacity_mw'].median().sort_values(ascending=False).index
    plt.figure(figsize=(14, 7))
    # Generamos el boxplot
    sns.boxplot(data=df, 
                x='primary_fuel', 
                y='capacity_mw', 
                hue='is_renewable',
                order=orden_capacidad,
                palette={False: '#e74c3c', True: '#2ecc71'}, 
                dodge=False)
    plt.title('ESCALA: Tamaño Típico de una Planta (MW)', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('Tipo de Combustible Principal', fontsize=12)
    plt.ylabel('Capacidad Instalada (MW) - Escala Logarítmica', fontsize=12)
    # Eje Y a escala logarítmica
    plt.yscale('log')
    # Formateamos las etiquetas del eje Y para que no salgan notaciones científicas (ej. 10^2)
    plt.gca().yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f'{y:g}')) # lambda convierte números a string sin notación científica en formato general (g)
    plt.xticks(rotation=45)
    handles, labels_orig = plt.gca().get_legend_handles_labels() # Recuperamos los colores y etiquetas actuales de la leyenda
    plt.legend(handles=handles, labels=['No Renovable', 'Renovable'], title='Categoría', loc='upper right')
    # Cuadrícula para ambos ejes para facilitar la lectura logarítmica
    plt.grid(axis='y', which='both', linestyle='--', alpha=0.4)
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '5_escala.png')
    plt.savefig(ruta_archivo)
    pass

def plot_factor_capacity(df: pd.DataFrame) -> None:
    # Definimos el nombre de la carpeta
    carpeta_visuals = 'visuals'
    # Comprobamos si existe. Si no existe, la creamos.
    if not os.path.exists(carpeta_visuals):
        os.makedirs(carpeta_visuals)

    # ! GRÁFICO DE BOXPLOT: EFICIENCIA (CAPACITY FACTOR) POR TIPO DE COMBUSTIBLE ---
    # Calculamos la mediana de eficiencia por cada tipo de combustible para ordenar el gráfico
    orden_combustibles = df.groupby('primary_fuel')['capacity_factor'].median().sort_values(ascending=False).index
    plt.figure(figsize=(14, 7))
    # Creamos el boxplot
    # Usamos dodge=False para que las cajas se centren en su etiqueta, ya que cada combustible pertenece solo a una categoría (renovable o no)
    sns.boxplot(data=df, 
                x='primary_fuel', 
                y='capacity_factor', 
                hue='is_renewable', 
                order=orden_combustibles, 
                palette={False: '#e74c3c', True: '#2ecc71'}, 
                dodge=False)
    # Títulos y etiquetas
    plt.title('Eficiencia (Capacity Factor) por Tipo de Central Eléctrica', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Tipo de Combustible Principal', fontsize=12)
    plt.ylabel('Capacity Factor (0 = 0%, 1 = 100%)', fontsize=12)
    # Rotamos las etiquetas del eje X por si hay muchos tipos y se superponen
    plt.xticks(rotation=30)
    # Añadimos una línea horizontal en la mediana global para tener una referencia visual
    mediana_global = df['capacity_factor'].median()
    plt.axhline(mediana_global, color='gray', linestyle='--', alpha=0.7, label=f'Mediana Global')
    # Actualizamos la leyenda para incluir la línea punteada
    handles, labels_leg = plt.gca().get_legend_handles_labels() # Recuperamos los colores y etiquetas actuales de la leyenda
    # Tomamos los dos primeros (las cajas) y el último (la línea punteada)
    plt.legend(handles=[handles[0], handles[1], handles[-1]], labels=['No Renovable', 'Renovable', 'Mediana Global'], loc='upper right')
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    ruta_archivo = os.path.join(carpeta_visuals, '6_capacity_factor.png')
    plt.savefig(ruta_archivo)
    pass
