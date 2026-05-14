import pandas as pd
import pyreadstat
import numpy as np

archivo_sav = "BD Registro de casos - 1010-3112-2023.sav"
archivo_csv = "registro_casos_2023-2.csv"

columnas_texto = [
    "CEM",
    "DPTO_DOMICILIO",
    "PROV_DOMICILIO",
    "DIST_DOMICILIO",
    "CENTRO_POBLADO_DOMICILIO"
]

columnas_fecha = [
    "FECHA_INGRESO"
]

df, meta = pyreadstat.read_sav(
    archivo_sav,
    apply_value_formats=False
)

df.columns = [c.upper().strip() for c in df.columns]

# Texto: conserva ceros a la izquierda
for col in columnas_texto:
    if col in df.columns:
        if col in ["DPTO_DOMICILIO", "PROV_DOMICILIO", "DIST_DOMICILIO"]:
            df[col] = df[col].apply(
                lambda x: "" if pd.isna(x) else str(int(float(x))).zfill(2)
            )
        else:
            df[col] = df[col].apply(
                lambda x: "" if pd.isna(x) else str(x).strip()
            )

# Fecha
for col in columnas_fecha:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")
        df[col] = df[col].fillna("")

# Números: convertir 0.0, 1.0, 2.0 a 0, 1, 2
for col in df.columns:
    if col not in columnas_texto + columnas_fecha:
        if pd.api.types.is_float_dtype(df[col]):
            sin_nulos = df[col].dropna()

            if not sin_nulos.empty and np.isclose(sin_nulos % 1, 0).all():
                df[col] = df[col].astype("Int64")

# Exportar CSV
df.to_csv(
    archivo_csv,
    index=False,
    encoding="utf-8-sig",
    na_rep=""
)

print("CSV generado correctamente:", archivo_csv)

df_check = pd.read_csv("registro_casos_2025.csv", dtype=str)

print(df_check["HIJAS_VIVAS_18_MAS"].unique()[:20])