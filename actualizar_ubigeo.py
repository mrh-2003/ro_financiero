import pandas as pd
import sqlite3

ruta_excel = "Ubigeos.xlsx"
ruta_db = "ro_analysis.db"

# --- 1. Leer Excel ---
df = pd.read_excel(ruta_excel, dtype=str)
df = df.fillna("")

# --- 2. Normalizar UBIGEO ---
def limpiar_ubigeo(valor):
    try:
        return int(float(str(valor).strip()))
    except:
        return None

df["UBIGEO_NUM"] = df["UBIGEO"].apply(limpiar_ubigeo)

# --- 3. Construir texto ---
def unir_filas(row):
    partes = [
        str(row["DEPARTAMENTO"]).strip(),
        str(row["PROVINCIA"]).strip(),
        str(row["DISTRITO"]).strip()
    ]
    return " ".join([p for p in partes if p])

df["UBIGEO_FULL"] = df.apply(unir_filas, axis=1)

# --- 4. Diccionario ---
mapeo = {
    k: v for k, v in zip(df["UBIGEO_NUM"], df["UBIGEO_FULL"])
    if k is not None
}

print(f"Ubigeos cargados: {len(mapeo)}")

# --- 5. SQLite ---
conn = sqlite3.connect(ruta_db)
cursor = conn.cursor()

cursor.execute("SELECT rowid, CodUbigeo FROM operaciones")
filas = cursor.fetchall()

actualizados = 0
sin_match = 0

# --- 6. Update ---
for rowid, cod in filas:
    cod_num = limpiar_ubigeo(cod)

    if cod_num in mapeo:
        nuevo_valor = mapeo[cod_num]
        cursor.execute("""
            UPDATE operaciones
            SET CodUbigeo = ?
            WHERE rowid = ?
        """, (nuevo_valor, rowid))
        actualizados += 1
    else:
        # 🔥 NO se actualiza → se mantiene el valor original
        sin_match += 1

conn.commit()
conn.close()

print(f"Actualizados: {actualizados}")
print(f"Sin match (se mantienen igual): {sin_match}")