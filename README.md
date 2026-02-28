# README

### 1) Objetivo
- El objetivo de este proyecto de Data Science es analizar la infraestructura de generación eléctrica a nivel global. Estudiaremos el rendimiento real de las diferentes tecnologías (renovables vs. no renovables) y evaluar la transparencia del sector energético. A través de un enfoque de lo macro a lo micro, el proyecto busca extraer *insights* de negocio basados en la física real de la red eléctrica.

### 2) Dataset
- Fuente: [Global PowerPlant Database - dianaddx](https://www.kaggle.com/datasets/dianaddx/global-power-plant-database)
El mismo dataset se puede encontrar en kaggle subido por diferentes usuarios. 
- Nº filas/columnas: 34936 filas / 36 columnas. Cada fila representa una central eléctrica
- Variables clave: pais, tipo de combustible, capacidad instalada, generación de energía de 2023 a 2019

### 3) Preguntas
- Q1: ¿Qué países comparten de forma abierta la información de la generación de energía?
- Q2: ¿Cuál es el mix energético global?
- Q3: ¿Cómo es la relación entre el número, tamaño y tipo de centrales instaladas?
- Q4: ¿Cuál es la eficiencia de cada tipo de combustible?

### 4) Data issues & fixes
- Valores faltantes → Numerosas centrales no reportan información de generación. Lo que nos genera un sesgo de transparencia. Nos formulamos la pregunta Q1 y tomamos en cuenta que los resultados obtenidos en cuanto a la generación de energía comparten este sesgo.
- Creación de nuevas columnas → Creamos columnas para identificar centrales según sean renovables o no. Creamos columna para identificar centrales que no comparten sus datos.
- Datos inconsistentes → El factor de calidad es un coeficiente que debe estar entre 0 y 1. Errores en los datos producen factores fuera de lo físicamente posible (una central genera más energía de la que está capacitada), en este caso los descartamos. Centrales que no operen por largos periodos producen valores negativos que tampoco tienen sentido físico, en este caso tomamos el factor de calidad como cero.


### 5) Pipeline
- raw → clean → features → viz → export (`data/processed/`)

### 6) Hallazgos
- Insight 1: Sólo 40 países en todo el mundo reportan información de sus centrales eléctricas
- Insight 2: Dependencia muy alta de los combustibles fósiles (carbón y gas representan un 60% del global).
- Insight 3: Dentro de las energías renovables la hidroeléctrica es la más relevante en cuanto a capacidad y eficiencia
- Insight 4: Rango de eficiencias muy variado. Nuclear y geotérmica muy estables mientras que la energía solar y eólica muestran eficiencias bajas y con alta variabilidad

### 7) Estructura del proyecto
- `src/` contiene funciones reutilizables (`io`, `cleaning`, `features`, `viz`)
- `main.py` ejecuta el pipeline end-to-end

### 8) Cómo ejecutar
- `pip install -r requirements.txt`
- Ejecutar pipeline: `python main.py`
- (Opcional) Abrir y ejecutar: `notebooks/eda.ipynb`

## Estructura del proyecto

El notebook **explica** y **orquesta**. El código repetible va a `src/`.

```
project/
├── main.py
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   └── eda.ipynb
├── src/
│   ├── __init__.py
│   ├── io.py
│   ├── cleaning.py
│   ├── config.py
│   ├── features.py
│   ├── viz.py
│   └── utils.py
├── README.md
├── .gitignore
└── requirements.txt

```# Global_Power_Plant_Database
