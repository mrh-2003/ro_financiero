import sqlite3
import pandas as pd
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path='ro_analysis.db'):
        self.db_path = db_path
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def cargar_datos(self, df, codigo_carga, archivo_nombre):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO cargas (codigo_carga, archivo_nombre, total_registros) VALUES (?, ?, ?)",
                (codigo_carga, archivo_nombre, len(df))
            )
            id_carga = cursor.lastrowid
            
            df['id_carga'] = id_carga
            
            columnas_db = [
                'id_carga', 'CodUbigeo', 'FechaOp', 'HoraOp', 'TipDocSol', 'NroDocSol',
                'RUC_Sol', 'ApPaternoSol', 'ApMaternoSol', 'NombresSol', 'OcupSol',
                'CIIUOcupSol', 'DireccionSol', 'DepSol', 'ProvSol', 'DisSol', 'TelefonoSol',
                'TipRelOrd', 'CondResidenciaOrd', 'TipPerOrd', 'TipDocOrd', 'NroDocOrd',
                'RUC_Ord', 'ApPaternoOrd', 'ApMaternoOrd', 'NombresOrd', 'OcupOrd',
                'CIIUOcupOrd', 'DesOcupOrd', 'CargoOrd', 'DireccionOrd', 'DepOrd',
                'ProvOrd', 'DisOrd', 'TelefonoOrd', 'TipDocBen', 'NroDocBen', 'RUC_Ben',
                'ApPaternoBen', 'ApMaternoBen', 'NombresBen', 'OcupBen', 'CIIUOcupBen',
                'DireccionBen', 'DepBen', 'ProvBen', 'DisBen', 'TelefonoBen', 'TipoFondo',
                'TipoOpe', 'DesTipOpe', 'OrigenFondos', 'MonedaUtilizada',
                'MonedaUtilizadaCambio', 'MontoOpe', 'MontoOpeCambio', 'EmpresaSupOrd',
                'TipoCtaOrd', 'CtaOrd', 'EntidadExtOrd', 'EmpresaSupBen', 'TipoCtaBen',
                'CtaBen', 'EntidadExtBen', 'AlcanceOpe', 'CodPaisOrigen', 'CodPaisDestino',
                'IntermediarioOpe', 'FormaOpe', 'DesFormaOpe', 'CodigoGenerado_Sol',
                'CodigoGenerado_Ord', 'CodigoGenerado_Ben', 'codunicocli_p',
                'codunicocli_b', 'destipclasifpartyrelacionado'
            ]
            
            cols_existentes = [col for col in columnas_db if col in df.columns]
            df_insert = df[cols_existentes]
            
            df_insert.to_sql('operaciones', conn, if_exists='append', index=False)
            
            conn.commit()
            return True, id_carga
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()
    
    def get_cargas(self):
        conn = self.get_connection()
        try:
            df = pd.read_sql("SELECT * FROM cargas ORDER BY fecha_carga DESC", conn)
        except:
            df = pd.DataFrame()
        finally:
            conn.close()
        return df
    
    def _aplicar_filtros_sql(self, query, params, filtros):
        if filtros:
            if filtros.get('moneda_utilizada'):
                if len(filtros['moneda_utilizada']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['moneda_utilizada']])
                    query += f" AND MonedaUtilizada IN ({placeholders})"
                    params.extend(filtros['moneda_utilizada'])
            
            if filtros.get('tipo_fondo'):
                if len(filtros['tipo_fondo']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tipo_fondo']])
                    query += f" AND TipoFondo IN ({placeholders})"
                    params.extend(filtros['tipo_fondo'])
            
            if filtros.get('forma_ope'):
                if len(filtros['forma_ope']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['forma_ope']])
                    query += f" AND FormaOpe IN ({placeholders})"
                    params.extend(filtros['forma_ope'])
            
            if filtros.get('tipo_ope'):
                if len(filtros['tipo_ope']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tipo_ope']])
                    query += f" AND TipoOpe IN ({placeholders})"
                    params.extend(filtros['tipo_ope'])
            
            if filtros.get('monto_min'):
                query += f" AND MontoOpe >= {filtros['monto_min']}"
            
            if filtros.get('monto_max'):
                query += f" AND MontoOpe <= {filtros['monto_max']}"
            
            if filtros.get('fecha_min'):
                query += f" AND FechaOp >= '{filtros['fecha_min']}'"
            
            if filtros.get('fecha_max'):
                query += f" AND FechaOp <= '{filtros['fecha_max']}'"
            
            if filtros.get('tip_doc_sol'):
                if len(filtros['tip_doc_sol']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tip_doc_sol']])
                    query += f" AND TipDocSol IN ({placeholders})"
                    params.extend(filtros['tip_doc_sol'])
            
            if filtros.get('tip_rel_ord'):
                if len(filtros['tip_rel_ord']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tip_rel_ord']])
                    query += f" AND TipRelOrd IN ({placeholders})"
                    params.extend(filtros['tip_rel_ord'])
            
            if filtros.get('cond_residencia_ord'):
                if len(filtros['cond_residencia_ord']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['cond_residencia_ord']])
                    query += f" AND CondResidenciaOrd IN ({placeholders})"
                    params.extend(filtros['cond_residencia_ord'])
            
            if filtros.get('tip_per_ord'):
                if len(filtros['tip_per_ord']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tip_per_ord']])
                    query += f" AND TipPerOrd IN ({placeholders})"
                    params.extend(filtros['tip_per_ord'])
            
            if filtros.get('tip_doc_ord'):
                if len(filtros['tip_doc_ord']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tip_doc_ord']])
                    query += f" AND TipDocOrd IN ({placeholders})"
                    params.extend(filtros['tip_doc_ord'])
            
            if filtros.get('tip_doc_ben'):
                if len(filtros['tip_doc_ben']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['tip_doc_ben']])
                    query += f" AND TipDocBen IN ({placeholders})"
                    params.extend(filtros['tip_doc_ben'])
            
            if filtros.get('alcance_ope'):
                if len(filtros['alcance_ope']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['alcance_ope']])
                    query += f" AND AlcanceOpe IN ({placeholders})"
                    params.extend(filtros['alcance_ope'])
            
            if filtros.get('intermediario_ope'):
                if len(filtros['intermediario_ope']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['intermediario_ope']])
                    query += f" AND IntermediarioOpe IN ({placeholders})"
                    params.extend(filtros['intermediario_ope'])
            
            if filtros.get('moneda_cambio'):
                if len(filtros['moneda_cambio']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['moneda_cambio']])
                    query += f" AND MonedaUtilizadaCambio IN ({placeholders})"
                    params.extend(filtros['moneda_cambio'])
            
            if filtros.get('destipclasifpartyrelacionado'):
                if len(filtros['destipclasifpartyrelacionado']) > 0:
                    placeholders = ','.join(['?' for _ in filtros['destipclasifpartyrelacionado']])
                    query += f" AND destipclasifpartyrelacionado IN ({placeholders})"
                    params.extend(filtros['destipclasifpartyrelacionado'])
        
        return query, params
    
    def get_todas_operaciones(self, filtros=None):
        conn = self.get_connection()
        
        query = "SELECT * FROM operaciones WHERE 1=1"
        params = []
        
        query, params = self._aplicar_filtros_sql(query, params, filtros)
        
        try:
            df = pd.read_sql(query, conn, params=params)
        except Exception as e:
            print(f"Error: {e}")
            df = pd.DataFrame()
        finally:
            conn.close()
            
        return df
    
    def get_operaciones_por_carga(self, codigo_carga, filtros=None):
        conn = self.get_connection()
        
        try:
            carga = pd.read_sql(
                "SELECT id_carga FROM cargas WHERE codigo_carga = ?",
                conn, params=(codigo_carga,)
            )
            
            if carga.empty:
                return pd.DataFrame()
            
            id_carga = carga['id_carga'].values[0]
            
            query = f"SELECT * FROM operaciones WHERE id_carga = ?"
            params = [id_carga]
            
            query, params = self._aplicar_filtros_sql(query, params, filtros)
            
            df = pd.read_sql(query, conn, params=params)
        except:
            df = pd.DataFrame()
        finally:
            conn.close()
            
        return df
