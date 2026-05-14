import pandas as pd
import re

csv_file = "registro_casos_2025.csv"
table_name = "registro_casos_2025"

# Columnas que NO deben ser INTEGER aunque parezcan números
columnas_texto_forzado = {
    "cem": "TEXT",
    "dpto_domicilio": "VARCHAR(2)",
    "prov_domicilio": "VARCHAR(2)",
    "dist_domicilio": "VARCHAR(2)",
    "centro_poblado_domicilio": "TEXT"
}

# Columnas fecha
columnas_fecha_forzada = {
    "fecha_ingreso": "DATE"
}

df = pd.read_csv(
    csv_file,
    nrows=1000,
    dtype=str
)

def limpiar_columna(col):
    col = col.strip().lower()
    col = re.sub(r"[^\w]+", "_", col)
    col = re.sub(r"_+", "_", col).strip("_")
    return col

def es_entero(serie):
    serie = serie.dropna().astype(str).str.strip()
    serie = serie[serie != ""]
    if serie.empty:
        return False
    return serie.str.match(r"^-?\d+$").all()

def es_decimal(serie):
    serie = serie.dropna().astype(str).str.strip()
    serie = serie[serie != ""]
    if serie.empty:
        return False
    return serie.str.match(r"^-?\d+(\.\d+)?$").all()

def tipo_postgres(col, serie):
    if col in columnas_texto_forzado:
        return columnas_texto_forzado[col]

    if col in columnas_fecha_forzada:
        return columnas_fecha_forzada[col]

    if es_entero(serie):
        return "INTEGER"

    if es_decimal(serie):
        return "NUMERIC"

    return "TEXT"

df.columns = [limpiar_columna(c) for c in df.columns]

columnas_sql = []
for col in df.columns:
    columnas_sql.append(f'    "{col}" {tipo_postgres(col, df[col])}')

sql = f"""CREATE TABLE {table_name} (
{",\n".join(columnas_sql)}
);"""

print(sql)

with open("estructura_tabla_postgres.sql", "w", encoding="utf-8") as f:
    f.write(sql)