import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class AnalizadorRO:
    def __init__(self, df_operaciones):
        self.df = df_operaciones.copy()
        if 'MontoOpe' in self.df.columns:
            self.df['MontoOpe'] = pd.to_numeric(self.df['MontoOpe'], errors='coerce')
        if 'MontoOpeCambio' in self.df.columns:
            self.df['MontoOpeCambio'] = pd.to_numeric(self.df['MontoOpeCambio'], errors='coerce')
        if 'FechaOp' in self.df.columns:
            self.df['FechaOp'] = pd.to_datetime(self.df['FechaOp'], errors='coerce')
        if 'HoraOp' in self.df.columns:
            self.df['HoraOp'] = pd.to_datetime(self.df['HoraOp'], format='%H:%M:%S', errors='coerce').dt.time
    
    def reporte_2_post_transferencia_internacional(self):
        df_recepcion = self.df[self.df['TipoOpe'] == 'Transferencias internacionales entre cuentas (recepción de fondos)'].copy()
        
        if df_recepcion.empty:
            return pd.DataFrame(), {}
        
        df_recepcion = df_recepcion.sort_values(['codunicocli_p', 'FechaOp', 'HoraOp'])
        
        resultados = []
        
        for cliente in df_recepcion['codunicocli_p'].unique():
            df_cliente = self.df[self.df['codunicocli_p'] == cliente].sort_values(['FechaOp', 'HoraOp'])
            recepciones = df_recepcion[df_recepcion['codunicocli_p'] == cliente]
            
            for idx, recepcion in recepciones.iterrows():
                fecha_recepcion = recepcion['FechaOp']
                hora_recepcion = recepcion['HoraOp']
                
                ops_posteriores = df_cliente[
                    (df_cliente['FechaOp'] > fecha_recepcion) |
                    ((df_cliente['FechaOp'] == fecha_recepcion) & 
                     (df_cliente['HoraOp'] > hora_recepcion))
                ]
                
                if not ops_posteriores.empty:
                    siguiente_op = ops_posteriores.iloc[0]
                    resultados.append({
                        'cliente': cliente,
                        'monto_recepcion': recepcion['MontoOpe'],
                        'fecha_recepcion': fecha_recepcion,
                        'operacion_siguiente': siguiente_op['TipoOpe'],
                        'monto_siguiente': siguiente_op['MontoOpe'],
                        'fecha_siguiente': siguiente_op['FechaOp']
                    })
        
        df_resultado = pd.DataFrame(resultados)
        
        if df_resultado.empty:
            return pd.DataFrame(), {}
        
        ranking = df_resultado.groupby('operacion_siguiente').agg({
            'cliente': 'count',
            'monto_siguiente': 'sum'
        }).rename(columns={
            'cliente': 'cantidad_operaciones',
            'monto_siguiente': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        stats = {
            'total_recepciones': len(df_recepcion),
            'total_con_operacion_posterior': len(df_resultado),
            'porcentaje': len(df_resultado) / len(df_recepcion) * 100 if len(df_recepcion) > 0 else 0
        }
        
        return ranking, stats
    
    def reporte_3_ejecutantes_comunes(self):
        df_ejecutantes = self.df[self.df['NroDocSol'].notna()].copy()
        
        agrupado = df_ejecutantes.groupby('NroDocSol').agg({
            'codunicocli_p': lambda x: list(x.unique()),
            'MontoOpe': 'sum',
            'id_operacion': 'count',
            'OcupSol': lambda x: x.mode()[0] if not x.mode().empty else '',
            'NombresSol': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApPaternoSol': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApMaternoSol': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'codunicocli_p': 'clientes_diferentes',
            'MontoOpe': 'monto_total',
            'id_operacion': 'num_operaciones',
            'OcupSol': 'actividad',
            'NombresSol': 'nombres',
            'ApPaternoSol': 'apellido_paterno',
            'ApMaternoSol': 'apellido_materno'
        })
        
        agrupado['cantidad_clientes'] = agrupado['clientes_diferentes'].apply(len)
        resultado = agrupado[agrupado['cantidad_clientes'] > 1].sort_values('cantidad_clientes', ascending=False)
        
        return resultado
    
    def reporte_4_ordenantes_comunes(self):
        df_ordenantes = self.df[self.df['NroDocOrd'].notna()].copy()
        
        agrupado = df_ordenantes.groupby('NroDocOrd').agg({
            'codunicocli_p': lambda x: list(x.unique()),
            'MontoOpe': 'sum',
            'id_operacion': 'count',
            'OcupOrd': lambda x: x.mode()[0] if not x.mode().empty else '',
            'NombresOrd': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApPaternoOrd': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApMaternoOrd': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'codunicocli_p': 'clientes_diferentes',
            'MontoOpe': 'monto_total',
            'id_operacion': 'num_operaciones',
            'OcupOrd': 'actividad',
            'NombresOrd': 'nombres',
            'ApPaternoOrd': 'apellido_paterno',
            'ApMaternoOrd': 'apellido_materno'
        })
        
        agrupado['cantidad_clientes'] = agrupado['clientes_diferentes'].apply(len)
        resultado = agrupado[agrupado['cantidad_clientes'] > 1].sort_values('cantidad_clientes', ascending=False)
        
        return resultado
    
    def reporte_5_beneficiarios_comunes(self):
        df_beneficiarios = self.df[self.df['NroDocBen'].notna()].copy()
        
        agrupado = df_beneficiarios.groupby('NroDocBen').agg({
            'codunicocli_p': lambda x: list(x.unique()),
            'MontoOpe': 'sum',
            'id_operacion': 'count',
            'OcupBen': lambda x: x.mode()[0] if not x.mode().empty else '',
            'NombresBen': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApPaternoBen': lambda x: x.mode()[0] if not x.mode().empty else '',
            'ApMaternoBen': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'codunicocli_p': 'clientes_diferentes',
            'MontoOpe': 'monto_total',
            'id_operacion': 'num_operaciones',
            'OcupBen': 'actividad',
            'NombresBen': 'nombres',
            'ApPaternoBen': 'apellido_paterno',
            'ApMaternoBen': 'apellido_materno'
        })
        
        agrupado['cantidad_clientes'] = agrupado['clientes_diferentes'].apply(len)
        resultado = agrupado[agrupado['cantidad_clientes'] > 1].sort_values('cantidad_clientes', ascending=False)
        
        return resultado
    
    def reporte_6_porcentaje_efectivo(self):
        resultado = self.df.groupby('codunicocli_p').agg({
            'id_operacion': 'count',
            'TipoFondo': lambda x: (x == 'Operación realizada con fondos en efectivo').sum(),
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'total_operaciones',
            'TipoFondo': 'operaciones_efectivo',
            'MontoOpe': 'monto_total'
        })
        
        resultado['porcentaje_efectivo'] = (resultado['operaciones_efectivo'] / resultado['total_operaciones'] * 100).round(2)
        
        df_efectivo = self.df[self.df['TipoFondo'] == 'Operación realizada con fondos en efectivo'].groupby('codunicocli_p')['MontoOpe'].sum()
        resultado['monto_efectivo'] = df_efectivo
        resultado['monto_efectivo'] = resultado['monto_efectivo'].fillna(0)
        resultado['porcentaje_monto_efectivo'] = (resultado['monto_efectivo'] / resultado['monto_total'] * 100).round(2)
        
        return resultado.sort_values('porcentaje_efectivo', ascending=False)
    
    def reporte_7_cuentas_ordenantes_comunes(self):
        df_cuentas = self.df[self.df['CtaOrd'].notna()].copy()
        
        agrupado = df_cuentas.groupby('CtaOrd').agg({
            'codunicocli_p': lambda x: list(x.unique()),
            'MontoOpe': 'sum',
            'id_operacion': 'count',
            'OcupOrd': lambda x: x.mode()[0] if not x.mode().empty else '',
            'NroDocOrd': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'codunicocli_p': 'clientes_diferentes',
            'MontoOpe': 'monto_total',
            'id_operacion': 'num_operaciones',
            'OcupOrd': 'actividad',
            'NroDocOrd': 'doc_ordenante'
        })
        
        agrupado['cantidad_clientes'] = agrupado['clientes_diferentes'].apply(len)
        resultado = agrupado[agrupado['cantidad_clientes'] > 1].sort_values('cantidad_clientes', ascending=False)
        
        return resultado
    
    def reporte_8_cuentas_beneficiarias_comunes(self):
        df_cuentas = self.df[self.df['CtaBen'].notna()].copy()
        
        agrupado = df_cuentas.groupby('CtaBen').agg({
            'codunicocli_p': lambda x: list(x.unique()),
            'MontoOpe': 'sum',
            'id_operacion': 'count',
            'OcupBen': lambda x: x.mode()[0] if not x.mode().empty else '',
            'NroDocBen': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'codunicocli_p': 'clientes_diferentes',
            'MontoOpe': 'monto_total',
            'id_operacion': 'num_operaciones',
            'OcupBen': 'actividad',
            'NroDocBen': 'doc_beneficiario'
        })
        
        agrupado['cantidad_clientes'] = agrupado['clientes_diferentes'].apply(len)
        resultado = agrupado[agrupado['cantidad_clientes'] > 1].sort_values('cantidad_clientes', ascending=False)
        
        return resultado
    
    def reporte_9_operaciones_simultaneas(self, minutos=30):
        df_sorted = self.df.sort_values(['codunicocli_p', 'FechaOp', 'HoraOp'])
        
        resultados = []
        
        for cliente in df_sorted['codunicocli_p'].unique():
            df_cliente = df_sorted[df_sorted['codunicocli_p'] == cliente].copy()
            df_cliente['datetime'] = pd.to_datetime(
                df_cliente['FechaOp'].astype(str) + ' ' + df_cliente['HoraOp'].astype(str),
                errors='coerce'
            )
            
            for i in range(len(df_cliente) - 1):
                op1 = df_cliente.iloc[i]
                
                if op1['TipoOpe'] not in ['Transferencias internacionales entre cuentas (recepción de fondos)',
                                          'Depósitos en cuenta corriente',
                                          'Depósitos en cuenta de ahorro',
                                          'Transferencias nacionales entre cuentas de diferentes entidades (recepción de fondos)']:
                    continue
                
                tiempo_limite = op1['datetime'] + timedelta(minutes=minutos)
                
                ops_posteriores = df_cliente[
                    (df_cliente['datetime'] > op1['datetime']) &
                    (df_cliente['datetime'] <= tiempo_limite)
                ]
                
                if not ops_posteriores.empty:
                    monto_dispuesto = ops_posteriores['MontoOpe'].sum()
                    porcentaje = (monto_dispuesto / op1['MontoOpe'] * 100) if op1['MontoOpe'] > 0 else 0
                    
                    if porcentaje >= 70:
                        operaciones = ops_posteriores['TipoOpe'].value_counts().to_dict()
                        resultados.append({
                            'cliente': cliente,
                            'monto_recibido': op1['MontoOpe'],
                            'fecha_recepcion': op1['FechaOp'],
                            'tipo_recepcion': op1['TipoOpe'],
                            'monto_dispuesto': monto_dispuesto,
                            'porcentaje_dispuesto': porcentaje,
                            'num_operaciones': len(ops_posteriores),
                            'operaciones_realizadas': str(operaciones)
                        })
        
        df_resultado = pd.DataFrame(resultados)
        
        if df_resultado.empty:
            return pd.DataFrame(), {}
        
        stats = {
            'total_casos': len(df_resultado),
            'promedio_porcentaje': df_resultado['porcentaje_dispuesto'].mean(),
            'monto_total_recibido': df_resultado['monto_recibido'].sum(),
            'monto_total_dispuesto': df_resultado['monto_dispuesto'].sum()
        }
        
        return df_resultado, stats
    
    def reporte_10_ranking_operaciones(self):
        ranking_cantidad = self.df.groupby('TipoOpe').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        ranking_monto = ranking_cantidad.sort_values('monto_total', ascending=False)
        
        return ranking_cantidad, ranking_monto
    def reporte_11_actividad_ejecutantes(self):
        df_ejecutantes = self.df[self.df['OcupSol'].notna()].copy()
        
        ranking_cantidad = df_ejecutantes.groupby('OcupSol').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        ranking_monto = ranking_cantidad.sort_values('monto_total', ascending=False)
        
        return ranking_cantidad, ranking_monto
    
    def reporte_12_actividad_ordenantes(self):
        df_ordenantes = self.df[self.df['OcupOrd'].notna()].copy()
        
        ranking_cantidad = df_ordenantes.groupby('OcupOrd').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        ranking_monto = ranking_cantidad.sort_values('monto_total', ascending=False)
        
        return ranking_cantidad, ranking_monto
    
    def reporte_13_actividad_beneficiarios(self):
        df_beneficiarios = self.df[self.df['OcupBen'].notna()].copy()
        
        ranking_cantidad = df_beneficiarios.groupby('OcupBen').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        ranking_monto = ranking_cantidad.sort_values('monto_total', ascending=False)
        
        return ranking_cantidad, ranking_monto
    
    def reporte_14_consolidado_actividades(self):
        resultados = []
        
        if 'OcupSol' in self.df.columns:
            df_sol = self.df[self.df['OcupSol'].notna()].copy()
            sol_agg = df_sol.groupby('OcupSol').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            sol_agg['rol'] = 'Ejecutante'
            sol_agg = sol_agg.rename_axis('actividad').reset_index()
            resultados.append(sol_agg)
        
        if 'OcupOrd' in self.df.columns:
            df_ord = self.df[self.df['OcupOrd'].notna()].copy()
            ord_agg = df_ord.groupby('OcupOrd').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            ord_agg['rol'] = 'Ordenante'
            ord_agg = ord_agg.rename_axis('actividad').reset_index()
            resultados.append(ord_agg)
        
        if 'OcupBen' in self.df.columns:
            df_ben = self.df[self.df['OcupBen'].notna()].copy()
            ben_agg = df_ben.groupby('OcupBen').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            ben_agg['rol'] = 'Beneficiario'
            ben_agg = ben_agg.rename_axis('actividad').reset_index()
            resultados.append(ben_agg)
        
        if not resultados:
            return pd.DataFrame()
        
        df_consolidado = pd.concat(resultados, ignore_index=True)
        
        consolidado = df_consolidado.groupby('actividad').agg({
            'id_operacion': 'sum',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return consolidado
    
    def reporte_15_actividades_riesgo(self):
        resultados = {}
        
        df_ben = self.df[self.df['OcupBen'].notna()].copy()
        
        bombas = df_ben[df_ben['OcupBen'].str.contains('BOMBAS|COMPRESORES|GRIFOS|VALVULAS|FABC', case=False, na=False)]
        if not bombas.empty:
            resultados['bombas_compresores'] = bombas.groupby('codunicocli_p').agg({
                'MontoOpe': 'sum',
                'id_operacion': 'count',
                'OcupBen': lambda x: list(x.unique()),
                'NroDocBen': lambda x: list(x.unique())
            }).rename(columns={
                'MontoOpe': 'monto_total',
                'id_operacion': 'num_operaciones',
                'OcupBen': 'actividades',
                'NroDocBen': 'documentos_beneficiario'
            })
        else:
            resultados['bombas_compresores'] = pd.DataFrame()
        
        seguridad = df_ben[df_ben['OcupBen'].str.contains('SEGURIDAD PRIVADA|ACTIVIDS.CSEGURIDAD', case=False, na=False)]
        if not seguridad.empty:
            resultados['seguridad_privada'] = seguridad.groupby('codunicocli_p').agg({
                'MontoOpe': 'sum',
                'id_operacion': 'count',
                'OcupBen': lambda x: list(x.unique()),
                'NroDocBen': lambda x: list(x.unique())
            }).rename(columns={
                'MontoOpe': 'monto_total',
                'id_operacion': 'num_operaciones',
                'OcupBen': 'actividades',
                'NroDocBen': 'documentos_beneficiario'
            })
        else:
            resultados['seguridad_privada'] = pd.DataFrame()
        
        df_todos = self.df.copy()
        transporte_sol = df_todos[df_todos['OcupSol'].str.contains('TRANSP', case=False, na=False)]
        transporte_ord = df_todos[df_todos['OcupOrd'].str.contains('TRANSP', case=False, na=False)]
        transporte_ben = df_todos[df_todos['OcupBen'].str.contains('TRANSP', case=False, na=False)]
        
        transporte = pd.concat([transporte_sol, transporte_ord, transporte_ben]).drop_duplicates()
        
        if not transporte.empty:
            resultados['transporte'] = transporte.groupby('codunicocli_p').agg({
                'MontoOpe': 'sum',
                'id_operacion': 'count',
                'OcupSol': lambda x: list(x.dropna().unique()),
                'OcupOrd': lambda x: list(x.dropna().unique()),
                'OcupBen': lambda x: list(x.dropna().unique())
            }).rename(columns={
                'MontoOpe': 'monto_total',
                'id_operacion': 'num_operaciones',
                'OcupSol': 'actividades_ejecutante',
                'OcupOrd': 'actividades_ordenante',
                'OcupBen': 'actividades_beneficiario'
            })
        else:
            resultados['transporte'] = pd.DataFrame()
        
        return resultados
    
    def reporte_16_ranking_plaza_efectivo(self):
        df_efectivo = self.df[self.df['TipoFondo'] == 'Operación realizada con fondos en efectivo'].copy()
        
        if df_efectivo.empty:
            return pd.DataFrame()
        
        df_efectivo_limpio = df_efectivo[
            df_efectivo['DepSol'].notna() & 
            df_efectivo['ProvSol'].notna() & 
            df_efectivo['DisSol'].notna()
        ].copy()
        
        df_efectivo_limpio['plaza'] = (
            df_efectivo_limpio['DepSol'].astype(str) + '-' + 
            df_efectivo_limpio['ProvSol'].astype(str) + '-' + 
            df_efectivo_limpio['DisSol'].astype(str)
        )
        
        ranking = df_efectivo_limpio.groupby(['plaza', 'DepSol', 'ProvSol', 'DisSol']).agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_17_origen_fondos_sin_mineria(self):
        df_origen = self.df[self.df['OrigenFondos'].notna()].copy()
        
        df_filtrado = df_origen[
            ~df_origen['OrigenFondos'].str.contains('oro|auri|mine|mina', case=False, na=False)
        ]
        
        ranking = df_filtrado.groupby('OrigenFondos').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_18_actividad_ejecutante_con_mineria(self):
        df_mineria = self.df[
            (self.df['OrigenFondos'].notna()) &
            (self.df['OrigenFondos'].str.contains('oro|auri|mine|mina', case=False, na=False))
        ].copy()
        
        ranking = df_mineria.groupby('OcupSol').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'OrigenFondos': lambda x: list(x.unique())[:5]
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'OrigenFondos': 'ejemplos_origen'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_19_actividad_ordenante_con_mineria(self):
        df_mineria = self.df[
            (self.df['OrigenFondos'].notna()) &
            (self.df['OrigenFondos'].str.contains('oro|auri|mine|mina', case=False, na=False))
        ].copy()
        
        ranking = df_mineria.groupby('OcupOrd').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'OrigenFondos': lambda x: list(x.unique())[:5]
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'OrigenFondos': 'ejemplos_origen'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_20_actividad_beneficiario_con_mineria(self):
        df_mineria = self.df[
            (self.df['OrigenFondos'].notna()) &
            (self.df['OrigenFondos'].str.contains('oro|auri|mine|mina', case=False, na=False))
        ].copy()
        
        ranking = df_mineria.groupby('OcupBen').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'OrigenFondos': lambda x: list(x.unique())[:5]
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'OrigenFondos': 'ejemplos_origen'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_21_consolidado_mineria(self):
        df_mineria = self.df[
            (self.df['OrigenFondos'].notna()) &
            (self.df['OrigenFondos'].str.contains('oro|auri|mine|mina', case=False, na=False))
        ].copy()
        
        resultados = []
        
        if not df_mineria.empty and 'OcupSol' in df_mineria.columns:
            sol_agg = df_mineria.groupby('OcupSol').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            sol_agg['rol'] = 'Ejecutante'
            sol_agg = sol_agg.rename_axis('actividad').reset_index()
            resultados.append(sol_agg)
        
        if not df_mineria.empty and 'OcupOrd' in df_mineria.columns:
            ord_agg = df_mineria.groupby('OcupOrd').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            ord_agg['rol'] = 'Ordenante'
            ord_agg = ord_agg.rename_axis('actividad').reset_index()
            resultados.append(ord_agg)
        
        if not df_mineria.empty and 'OcupBen' in df_mineria.columns:
            ben_agg = df_mineria.groupby('OcupBen').agg({
                'id_operacion': 'count',
                'MontoOpe': 'sum'
            })
            ben_agg['rol'] = 'Beneficiario'
            ben_agg = ben_agg.rename_axis('actividad').reset_index()
            resultados.append(ben_agg)
        
        if not resultados:
            return pd.DataFrame()
        
        df_consolidado = pd.concat(resultados, ignore_index=True)
        
        consolidado = df_consolidado.groupby('actividad').agg({
            'id_operacion': 'sum',
            'MontoOpe': 'sum'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return consolidado
    
    def reporte_22_misma_direccion(self):
        resultados = []
        
        df_dir = self.df[
            (self.df['DireccionSol'].notna()) & 
            (self.df['DireccionOrd'].notna()) &
            (self.df['DireccionSol'] == self.df['DireccionOrd'])
        ].copy()
        
        if not df_dir.empty:
            for direccion in df_dir['DireccionSol'].unique():
                df_dir_grupo = df_dir[df_dir['DireccionSol'] == direccion]
                resultados.append({
                    'direccion': direccion,
                    'tipo': 'Sol-Ord',
                    'num_operaciones': len(df_dir_grupo),
                    'monto_total': df_dir_grupo['MontoOpe'].sum(),
                    'ejecutantes': df_dir_grupo['NroDocSol'].nunique(),
                    'ordenantes': df_dir_grupo['NroDocOrd'].nunique()
                })
        
        df_dir2 = self.df[
            (self.df['DireccionSol'].notna()) & 
            (self.df['DireccionBen'].notna()) &
            (self.df['DireccionSol'] == self.df['DireccionBen'])
        ].copy()
        
        if not df_dir2.empty:
            for direccion in df_dir2['DireccionSol'].unique():
                df_dir_grupo = df_dir2[df_dir2['DireccionSol'] == direccion]
                resultados.append({
                    'direccion': direccion,
                    'tipo': 'Sol-Ben',
                    'num_operaciones': len(df_dir_grupo),
                    'monto_total': df_dir_grupo['MontoOpe'].sum(),
                    'ejecutantes': df_dir_grupo['NroDocSol'].nunique(),
                    'beneficiarios': df_dir_grupo['NroDocBen'].nunique()
                })
        
        df_dir3 = self.df[
            (self.df['DireccionOrd'].notna()) & 
            (self.df['DireccionBen'].notna()) &
            (self.df['DireccionOrd'] == self.df['DireccionBen'])
        ].copy()
        
        if not df_dir3.empty:
            for direccion in df_dir3['DireccionOrd'].unique():
                df_dir_grupo = df_dir3[df_dir3['DireccionOrd'] == direccion]
                resultados.append({
                    'direccion': direccion,
                    'tipo': 'Ord-Ben',
                    'num_operaciones': len(df_dir_grupo),
                    'monto_total': df_dir_grupo['MontoOpe'].sum(),
                    'ordenantes': df_dir_grupo['NroDocOrd'].nunique(),
                    'beneficiarios': df_dir_grupo['NroDocBen'].nunique()
                })
        
        return pd.DataFrame(resultados)
    
    def reporte_23_mismo_telefono(self):
        resultados = []
        
        df_tel = self.df[
            (self.df['TelefonoSol'].notna()) & 
            (self.df['TelefonoOrd'].notna()) &
            (self.df['TelefonoSol'] == self.df['TelefonoOrd'])
        ].copy()
        
        if not df_tel.empty:
            for telefono in df_tel['TelefonoSol'].unique():
                df_tel_grupo = df_tel[df_tel['TelefonoSol'] == telefono]
                resultados.append({
                    'telefono': telefono,
                    'tipo': 'Sol-Ord',
                    'num_operaciones': len(df_tel_grupo),
                    'monto_total': df_tel_grupo['MontoOpe'].sum(),
                    'ejecutantes': df_tel_grupo['NroDocSol'].nunique(),
                    'ordenantes': df_tel_grupo['NroDocOrd'].nunique()
                })
        
        df_tel2 = self.df[
            (self.df['TelefonoSol'].notna()) & 
            (self.df['TelefonoBen'].notna()) &
            (self.df['TelefonoSol'] == self.df['TelefonoBen'])
        ].copy()
        
        if not df_tel2.empty:
            for telefono in df_tel2['TelefonoSol'].unique():
                df_tel_grupo = df_tel2[df_tel2['TelefonoSol'] == telefono]
                resultados.append({
                    'telefono': telefono,
                    'tipo': 'Sol-Ben',
                    'num_operaciones': len(df_tel_grupo),
                    'monto_total': df_tel_grupo['MontoOpe'].sum(),
                    'ejecutantes': df_tel_grupo['NroDocSol'].nunique(),
                    'beneficiarios': df_tel_grupo['NroDocBen'].nunique()
                })
        
        df_tel3 = self.df[
            (self.df['TelefonoOrd'].notna()) & 
            (self.df['TelefonoBen'].notna()) &
            (self.df['TelefonoOrd'] == self.df['TelefonoBen'])
        ].copy()
        
        if not df_tel3.empty:
            for telefono in df_tel3['TelefonoOrd'].unique():
                df_tel_grupo = df_tel3[df_tel3['TelefonoOrd'] == telefono]
                resultados.append({
                    'telefono': telefono,
                    'tipo': 'Ord-Ben',
                    'num_operaciones': len(df_tel_grupo),
                    'monto_total': df_tel_grupo['MontoOpe'].sum(),
                    'ordenantes': df_tel_grupo['NroDocOrd'].nunique(),
                    'beneficiarios': df_tel_grupo['NroDocBen'].nunique()
                })
        
        return pd.DataFrame(resultados)
    def reporte_24_nacionalidad_ejecutantes(self):
        df_nacionalidad = self.df[self.df['CIIUOcupSol'].notna()].copy()
        
        ranking = df_nacionalidad.groupby('CIIUOcupSol').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'NroDocSol': 'nunique'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'NroDocSol': 'personas_unicas'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        chinos = df_nacionalidad[df_nacionalidad['CIIUOcupSol'] == 'CN']
        
        stats_chinos = {
            'operaciones': len(chinos),
            'monto_total': chinos['MontoOpe'].sum(),
            'personas': chinos['NroDocSol'].nunique()
        }
        
        return ranking, stats_chinos
    
    def reporte_25_nacionalidad_ordenantes(self):
        df_nacionalidad = self.df[self.df['CIIUOcupOrd'].notna()].copy()
        
        ranking = df_nacionalidad.groupby('CIIUOcupOrd').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'NroDocOrd': 'nunique'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'NroDocOrd': 'personas_unicas'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        chinos = df_nacionalidad[df_nacionalidad['CIIUOcupOrd'] == 'CN']
        
        stats_chinos = {
            'operaciones': len(chinos),
            'monto_total': chinos['MontoOpe'].sum(),
            'personas': chinos['NroDocOrd'].nunique()
        }
        
        return ranking, stats_chinos
    
    def reporte_26_nacionalidad_beneficiarios(self):
        df_nacionalidad = self.df[self.df['CIIUOcupBen'].notna()].copy()
        
        ranking = df_nacionalidad.groupby('CIIUOcupBen').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'NroDocBen': 'nunique'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'NroDocBen': 'personas_unicas'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        chinos = df_nacionalidad[df_nacionalidad['CIIUOcupBen'] == 'CN']
        
        stats_chinos = {
            'operaciones': len(chinos),
            'monto_total': chinos['MontoOpe'].sum(),
            'personas': chinos['NroDocBen'].nunique()
        }
        
        return ranking, stats_chinos
    
    def reporte_27_paises_recepcion_internacional(self):
        df_recepcion = self.df[
            self.df['TipoOpe'] == 'Transferencias internacionales entre cuentas (recepción de fondos)'
        ].copy()
        
        if df_recepcion.empty:
            return pd.DataFrame()
        
        ranking = df_recepcion.groupby('CodPaisOrigen').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'codunicocli_p': 'nunique'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'codunicocli_p': 'clientes_unicos'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_28_paises_envio_internacional(self):
        df_envio = self.df[
            self.df['TipoOpe'] == 'Transferencias internacionales entre cuentas (envío de fondos)'
        ].copy()
        
        if df_envio.empty:
            return pd.DataFrame()
        
        ranking = df_envio.groupby('CodPaisDestino').agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'codunicocli_p': 'nunique'
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'codunicocli_p': 'clientes_unicos'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        return ranking
    
    def reporte_29_operaciones_entre_clientes_muestra(self):
        clientes_muestra = set(self.df['codunicocli_p'].dropna().unique())
        
        df_filtrado = self.df[
            (self.df['codunicocli_p'].notna()) & 
            (self.df['codunicocli_b'].notna())
        ].copy()
        
        df_entre_clientes = df_filtrado[
            df_filtrado['codunicocli_b'].isin(clientes_muestra)
        ]
        
        if df_entre_clientes.empty:
            return pd.DataFrame(), {}
        
        resultado = df_entre_clientes.groupby(['codunicocli_p', 'codunicocli_b']).agg({
            'id_operacion': 'count',
            'MontoOpe': 'sum',
            'TipoOpe': lambda x: x.mode()[0] if not x.mode().empty else ''
        }).rename(columns={
            'id_operacion': 'cantidad_operaciones',
            'MontoOpe': 'monto_total',
            'TipoOpe': 'tipo_operacion_principal'
        }).sort_values('cantidad_operaciones', ascending=False)
        
        stats = {
            'total_operaciones_entre_clientes': len(df_entre_clientes),
            'monto_total': df_entre_clientes['MontoOpe'].sum(),
            'pares_unicos': len(resultado)
        }
        
        return resultado, stats
    
    def reporte_top_columnas(self):
        resultados = {}
        
        columnas_analizar = [
            'CodUbigeo', 'TipDocSol', 'OcupSol', 'CIIUOcupSol', 'DepSol', 'ProvSol', 'DisSol',
            'TipRelOrd', 'CondResidenciaOrd', 'TipPerOrd', 'TipDocOrd', 'OcupOrd', 'CIIUOcupOrd',
            'DesOcupOrd', 'DepOrd', 'ProvOrd', 'DisOrd', 'TipDocBen', 'OcupBen', 'CIIUOcupBen',
            'DepBen', 'ProvBen', 'DisBen', 'TipoFondo', 'TipoOpe', 'MonedaUtilizada',
            'MonedaUtilizadaCambio', 'AlcanceOpe', 'CodPaisOrigen', 'CodPaisDestino',
            'IntermediarioOpe', 'FormaOpe', 'DesFormaOpe', 'destipclasifpartyrelacionado'
        ]
        
        for columna in columnas_analizar:
            if columna in self.df.columns:
                df_col = self.df[self.df[columna].notna()].copy()
                
                if not df_col.empty:
                    ranking = df_col.groupby(columna).agg({
                        'id_operacion': 'count',
                        'MontoOpe': 'sum'
                    }).rename(columns={
                        'id_operacion': 'cantidad',
                        'MontoOpe': 'monto_total'
                    }).sort_values('cantidad', ascending=False).head(10)
                    
                    resultados[columna] = ranking
        
        if 'MonedaUtilizada' in self.df.columns:
            df_sol = self.df[self.df['MonedaUtilizada'] == 'Sol peruano']
            df_usd = self.df[self.df['MonedaUtilizada'] == 'Dólar estadounidense']
            
            resultados['Monedas_detalle'] = pd.DataFrame({
                'Moneda': ['Sol peruano', 'Dólar estadounidense'],
                'cantidad': [len(df_sol), len(df_usd)],
                'monto_total': [df_sol['MontoOpe'].sum(), df_usd['MontoOpe'].sum()]
            }).set_index('Moneda')
        
        return resultados
