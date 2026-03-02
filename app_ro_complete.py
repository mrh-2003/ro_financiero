import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date
import io
import base64
from db_manager_ro import DatabaseManager
from analizador_ro import AnalizadorRO
from visualizador_ro import Visualizador
from generador_informe_ro import GeneradorInforme
import plotly.graph_objects as go
import streamlit.components.v1 as components

st.set_page_config(page_title="Sistema Análisis RO", layout="wide", page_icon="🔍")

if 'db_manager' not in st.session_state:
    st.session_state.db_manager = DatabaseManager()

def aplicar_filtros_generales(df_todas_operaciones):
    with st.sidebar:
        st.header("🔍 Filtros Generales")
        
        if 'filtros_modificados' not in st.session_state:
            st.session_state.filtros_modificados = False
        
        if 'filtros_aplicados' not in st.session_state:
            st.session_state.filtros_aplicados = {}
        
        st.info("💡 Modifique los filtros y presione 'Aplicar Filtros' para actualizar.")
        
        filtros_temp = {}
        
        st.subheader("📅 Rangos de Fecha")
        st.caption("Columnas: FechaOp")
        
        if 'FechaOp' in df_todas_operaciones.columns:
            try:
                fecha_min_bd = pd.to_datetime(df_todas_operaciones['FechaOp']).min().date()
                fecha_max_bd = pd.to_datetime(df_todas_operaciones['FechaOp']).max().date()
            except:
                fecha_min_bd = date.today()
                fecha_max_bd = date.today()
        else:
            fecha_min_bd = date.today()
            fecha_max_bd = date.today()
        
        fecha_min = st.date_input("Fecha Mínima", value=fecha_min_bd, key="fecha_min_input")
        fecha_max = st.date_input("Fecha Máxima", value=fecha_max_bd, key="fecha_max_input")
        
        if fecha_min > fecha_min_bd or fecha_max < fecha_max_bd:
            st.session_state.filtros_modificados = True
        
        if fecha_min > fecha_min_bd:
            filtros_temp['fecha_min'] = fecha_min
        if fecha_max < fecha_max_bd:
            filtros_temp['fecha_max'] = fecha_max
        
        st.subheader("💰 Rangos de Monto")
        st.caption("Columnas: MontoOpe")
        
        if 'MontoOpe' in df_todas_operaciones.columns:
            monto_min_bd = float(df_todas_operaciones['MontoOpe'].min())
            monto_max_bd = float(df_todas_operaciones['MontoOpe'].max())
        else:
            monto_min_bd = 0.0
            monto_max_bd = 1000000.0
        
        col1, col2 = st.columns(2)
        with col1:
            monto_min = st.number_input("Monto Mínimo", min_value=0.0, value=monto_min_bd, step=100.0, format="%.2f", key="monto_min_input")
        with col2:
            monto_max = st.number_input("Monto Máximo", min_value=0.0, value=monto_max_bd, step=100.0, format="%.2f", key="monto_max_input")
        
        if monto_min > monto_min_bd or monto_max < monto_max_bd:
            st.session_state.filtros_modificados = True
        
        if monto_min > monto_min_bd:
            filtros_temp['monto_min'] = monto_min
        if monto_max < monto_max_bd:
            filtros_temp['monto_max'] = monto_max
        
        st.subheader("🏦 Filtros de Operación")
        
        st.caption("Columna: MonedaUtilizada")
        opciones_moneda = ["Sol peruano", "Dólar estadounidense", "Euro", "Libra esterlina (de Gran Bretaña)"]
        moneda_util = st.multiselect(
            "Moneda Utilizada",
            options=opciones_moneda,
            default=opciones_moneda,
            key="moneda_input"
        )
        if len(moneda_util) < len(opciones_moneda) and len(moneda_util) > 0:
            filtros_temp['moneda_utilizada'] = moneda_util
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: TipoFondo")
        opciones_fondo = ["Operación realizada con fondos en efectivo", "Operación realizada con fondos que no son efectivo"]
        tipo_fondo = st.multiselect(
            "Tipo Fondo",
            options=opciones_fondo,
            default=opciones_fondo,
            key="fondo_input"
        )
        if len(tipo_fondo) < len(opciones_fondo) and len(tipo_fondo) > 0:
            filtros_temp['tipo_fondo'] = tipo_fondo
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: FormaOpe")
        opciones_forma = ["Otros", "Medios o plataformas virtuales", "Presencialmente (a través de la ventanilla)", "Procesamiento por lotes (batch)"]
        forma_ope = st.multiselect(
            "Forma Operación",
            options=opciones_forma,
            default=opciones_forma,
            key="forma_input"
        )
        if len(forma_ope) < len(opciones_forma) and len(forma_ope) > 0:
            filtros_temp['forma_ope'] = forma_ope
            st.session_state.filtros_modificados = True
        
        st.subheader("👥 Filtros de Personas")
        
        st.caption("Columna: TipDocSol")
        opciones_doc_sol = ["Documento Nacional de Identidad (DNI)", "Carné de extranjería"]
        tip_doc_sol = st.multiselect(
            "Tipo Doc. Ejecutante",
            options=opciones_doc_sol,
            default=opciones_doc_sol,
            key="doc_sol_input"
        )
        if len(tip_doc_sol) < len(opciones_doc_sol) and len(tip_doc_sol) > 0:
            filtros_temp['tip_doc_sol'] = tip_doc_sol
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: TipRelOrd")
        opciones_rel = ["Cliente habitual", "Cliente no habitual"]
        tip_rel_ord = st.multiselect(
            "Tipo Relación Ordenante",
            options=opciones_rel,
            default=opciones_rel,
            key="rel_input"
        )
        if len(tip_rel_ord) < len(opciones_rel) and len(tip_rel_ord) > 0:
            filtros_temp['tip_rel_ord'] = tip_rel_ord
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: CondResidenciaOrd")
        opciones_residencia = ["Residente", "No residente"]
        cond_res_ord = st.multiselect(
            "Condición Residencia Ordenante",
            options=opciones_residencia,
            default=opciones_residencia,
            key="residencia_input"
        )
        if len(cond_res_ord) < len(opciones_residencia) and len(cond_res_ord) > 0:
            filtros_temp['cond_residencia_ord'] = cond_res_ord
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: TipPerOrd")
        opciones_per = ["Persona jurídica domiciliada en el Perú", 
                        "Persona natural sin actividad comercial o negocio",
                        "Persona natural con actividad comercial o negocio"]
        tip_per_ord = st.multiselect(
            "Tipo Persona Ordenante",
            options=opciones_per,
            default=opciones_per,
            key="per_input"
        )
        if len(tip_per_ord) < len(opciones_per) and len(tip_per_ord) > 0:
            filtros_temp['tip_per_ord'] = tip_per_ord
            st.session_state.filtros_modificados = True
        
        st.subheader("🌍 Filtros de Alcance")
        
        st.caption("Columna: AlcanceOpe")
        opciones_alcance = ["Nacional", "Internacional"]
        alcance = st.multiselect(
            "Alcance Operación",
            options=opciones_alcance,
            default=opciones_alcance,
            key="alcance_input"
        )
        if len(alcance) < len(opciones_alcance) and len(alcance) > 0:
            filtros_temp['alcance_ope'] = alcance
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: IntermediarioOpe")
        opciones_inter = ["Fuera de la Cámara de Compensación", "Vía Cámara de Compensación"]
        intermediario = st.multiselect(
            "Intermediario Operación",
            options=opciones_inter,
            default=opciones_inter,
            key="inter_input"
        )
        if len(intermediario) < len(opciones_inter) and len(intermediario) > 0:
            filtros_temp['intermediario_ope'] = intermediario
            st.session_state.filtros_modificados = True
        
        st.caption("Columna: TipoOpe")
        if 'TipoOpe' in df_todas_operaciones.columns:
            opciones_tipo_ope = sorted(df_todas_operaciones['TipoOpe'].dropna().unique().tolist())
            if len(opciones_tipo_ope) > 0 and len(opciones_tipo_ope) < 50:
                tipo_ope_sel = st.multiselect(
                    "Tipo de Operación",
                    options=opciones_tipo_ope,
                    default=opciones_tipo_ope,
                    key="tipo_ope_input"
                )
                if len(tipo_ope_sel) < len(opciones_tipo_ope) and len(tipo_ope_sel) > 0:
                    filtros_temp['tipo_ope'] = tipo_ope_sel
                    st.session_state.filtros_modificados = True
        
        st.divider()
        
        st.subheader("📊 Opciones de Visualización")
        usar_log = st.checkbox("Generar vista logarítmica", value=True, key="vista_log")
        st.session_state.vista_logaritmica = usar_log
        
        st.divider()
        
        boton_aplicar = st.button(
            "✅ Aplicar Filtros",
            type="primary",
            disabled=not st.session_state.filtros_modificados,
            use_container_width=True
        )
        
        if boton_aplicar:
            st.session_state.filtros_aplicados = filtros_temp.copy()
            st.session_state.filtros_modificados = False
            st.rerun()
        
        return st.session_state.filtros_aplicados

def descargar_excel(df, nombre_archivo):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=True, sheet_name='Datos')
    
    output.seek(0)
    b64 = base64.b64encode(output.read()).decode()
    href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="{nombre_archivo}">📥 Descargar Excel</a>'
    st.markdown(href, unsafe_allow_html=True)

def pagina_carga_datos():
    st.title("📤 Carga de Datos RO")
    
    codigo_carga = st.text_input("Código de Carga (identificador único)", key="codigo_carga")
    
    archivo = st.file_uploader("Seleccionar archivo Excel del RO", type=['xlsx', 'xls'])
    
    if archivo and codigo_carga:
        if st.button("Cargar Datos", type="primary"):
            try:
                df = pd.read_excel(archivo)
                
                st.write("Vista previa de los datos:")
                st.dataframe(df.head())
                
                if 'FechaOp' in df.columns:
                    df['FechaOp'] = pd.to_datetime(df['FechaOp'], errors='coerce')
                
                if 'MontoOpe' in df.columns:
                    df['MontoOpe'] = pd.to_numeric(df['MontoOpe'], errors='coerce')
                
                if 'MontoOpeCambio' in df.columns:
                    df['MontoOpeCambio'] = pd.to_numeric(df['MontoOpeCambio'], errors='coerce')
                
                exito, resultado = st.session_state.db_manager.cargar_datos(
                    df, codigo_carga, archivo.name
                )
                
                if exito:
                    st.success(f"✅ Datos cargados exitosamente. ID de carga: {resultado}")
                    st.balloons()
                else:
                    st.error(f"❌ Error al cargar datos: {resultado}")
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    st.divider()
    st.subheader("Cargas Existentes")
    
    df_cargas = st.session_state.db_manager.get_cargas()
    if not df_cargas.empty:
        st.dataframe(df_cargas, use_container_width=True)
    else:
        st.info("No hay cargas registradas")
def pagina_analisis():
    st.title("📊 Análisis de Datos RO")
    
    if 'df_analisis' not in st.session_state:
        st.session_state.df_analisis = None
    
    if 'vista_logaritmica' not in st.session_state:
        st.session_state.vista_logaritmica = True
    
    df_todas_operaciones = st.session_state.db_manager.get_todas_operaciones(None)
    
    if df_todas_operaciones.empty:
        st.warning("No hay datos cargados en el sistema. Por favor cargue un archivo primero.")
        return
    
    st.success(f"📊 Base de datos cargada: {len(df_todas_operaciones):,} operaciones totales")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Monto Total", f"${df_todas_operaciones['MontoOpe'].sum():,.2f}")
    with col2:
        st.metric("Clientes Únicos", df_todas_operaciones['codunicocli_p'].nunique())
    with col3:
        if 'FechaOp' in df_todas_operaciones.columns:
            fecha_min = pd.to_datetime(df_todas_operaciones['FechaOp'].min()).strftime('%d/%m/%Y')
            fecha_max = pd.to_datetime(df_todas_operaciones['FechaOp'].max()).strftime('%d/%m/%Y')
            st.metric("Período", f"{fecha_min} a {fecha_max}")
    
    st.divider()
    
    filtros = aplicar_filtros_generales(df_todas_operaciones)
    
    df_operaciones = st.session_state.db_manager.get_todas_operaciones(filtros)
    
    if df_operaciones.empty:
        st.warning("No hay operaciones con los filtros aplicados. Intente ajustar los filtros.")
        return
    
    st.info(f"🔍 Operaciones después de filtros: {len(df_operaciones):,}")
    
    st.session_state.df_analisis = df_operaciones
    
    st.subheader("Seleccione el Reporte a Ejecutar")
    
    reportes_principales = [
        "1. Top 10 - Todas las Columnas",
        "2. Post Transferencia Internacional",
        "3. Ejecutantes Comunes",
        "4. Ordenantes Comunes",
        "5. Beneficiarios Comunes",
        "6. Porcentaje de Efectivo",
        "7. Cuentas Ordenantes Comunes",
        "8. Cuentas Beneficiarias Comunes",
        "9. Operaciones Simultáneas",
        "10. Ranking de Operaciones",
        "11. Actividad Ejecutantes",
        "12. Actividad Ordenantes",
        "13. Actividad Beneficiarios",
        "14. Consolidado Actividades",
        "15. Actividades de Riesgo",
        "16. Plaza Efectivo",
        "17. Origen Fondos (Sin Minería)",
        "18. Actividad Ejecutante + Minería",
        "19. Actividad Ordenante + Minería",
        "20. Actividad Beneficiario + Minería",
        "21. Consolidado Minería",
        "22. Misma Dirección",
        "23. Mismo Teléfono",
        "24. Nacionalidad Ejecutantes",
        "25. Nacionalidad Ordenantes",
        "26. Nacionalidad Beneficiarios",
        "27. Países Recepción Internacional",
        "28. Países Envío Internacional",
        "29. Operaciones Entre Clientes"
    ]
    
    analisis_sel = st.selectbox("Seleccione el reporte", reportes_principales, label_visibility="collapsed")
    
    if st.button("🚀 Ejecutar Análisis", type="primary", use_container_width=True):
        if st.session_state.df_analisis is not None and not st.session_state.df_analisis.empty:
            analizador = AnalizadorRO(st.session_state.df_analisis)
            viz = Visualizador()
            ejecutar_analisis(analisis_sel, analizador, viz, st.session_state.df_analisis)
        else:
            st.error("No hay datos para analizar. Por favor aplique los filtros primero.")

def ejecutar_analisis(tipo_analisis, analizador, viz, df_operaciones):
    st.divider()
    
    if tipo_analisis == "2. Post Transferencia Internacional":
        st.header("🌍 Reporte 2: Post Transferencia Internacional")
        ranking, stats = analizador.reporte_2_post_transferencia_internacional()
        
        if not ranking.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Recepciones", f"{stats['total_recepciones']:,}")
                st.metric("Con Operación Posterior", f"{stats['total_con_operacion_posterior']:,}")
                st.metric("Porcentaje", f"{stats['porcentaje']:.2f}%")
            
            with col2:
                fig = viz.crear_pie(
                    ranking.reset_index(),
                    'cantidad_operaciones',
                    'operacion_siguiente',
                    'Operaciones Posteriores a Transferencias Internacionales'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            st.subheader("Detalle del Ranking")
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_2_post_transf_internacional.xlsx")
        else:
            st.info("No se encontraron transferencias internacionales")
    
    elif tipo_analisis == "3. Ejecutantes Comunes":
        st.header("👤 Reporte 3: Ejecutantes Comunes")
        resultado = analizador.reporte_3_ejecutantes_comunes()
        
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_3_ejecutantes_comunes.xlsx")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocSol',
                    'cantidad_clientes',
                    'Top 20 Ejecutantes por Cantidad de Clientes',
                    'Documento',
                    'Cantidad de Clientes'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocSol',
                    'monto_total',
                    'Top 20 Ejecutantes por Monto Total',
                    'Documento',
                    'Monto Total'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            if len(resultado) > 0:
                st.subheader("Red de Relaciones")
                df_red = []
                for idx, row in resultado.head(30).iterrows():
                    for cliente in row['clientes_diferentes'][:10]:
                        df_red.append({
                            'ejecutante': str(idx)[:15],
                            'cliente': str(cliente)[:15],
                            'monto': row['monto_total']
                        })
                
                if df_red:
                    df_red = pd.DataFrame(df_red)
                    net = viz.crear_grafo_red(df_red, 'ejecutante', 'cliente', 'monto')
                    net.save_graph('temp_graph.html')
                    with open('temp_graph.html', 'r', encoding='utf-8') as f:
                        html_string = f.read()
                    components.html(html_string, height=800)
        else:
            st.info("No se encontraron ejecutantes comunes")
    
    elif tipo_analisis == "4. Ordenantes Comunes":
        st.header("💼 Reporte 4: Ordenantes Comunes")
        resultado = analizador.reporte_4_ordenantes_comunes()
        
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_4_ordenantes_comunes.xlsx")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocOrd',
                    'cantidad_clientes',
                    'Top 20 Ordenantes',
                    'Documento',
                    'Cantidad'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocOrd',
                    'monto_total',
                    'Top 20 Ordenantes - Monto',
                    'Documento',
                    'Monto'
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No se encontraron ordenantes comunes")
    
    elif tipo_analisis == "5. Beneficiarios Comunes":
        st.header("🎯 Reporte 5: Beneficiarios Comunes")
        resultado = analizador.reporte_5_beneficiarios_comunes()
        
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_5_beneficiarios_comunes.xlsx")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocBen',
                    'cantidad_clientes',
                    'Top 20 Beneficiarios',
                    'Documento',
                    'Cantidad'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = viz.crear_barras(
                    resultado.head(20).reset_index(),
                    'NroDocBen',
                    'monto_total',
                    'Top 20 Beneficiarios - Monto',
                    'Documento',
                    'Monto'
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No se encontraron beneficiarios comunes")
    
    elif tipo_analisis == "6. Porcentaje de Efectivo":
        st.header("💵 Reporte 6: Porcentaje de Efectivo")
        resultado = analizador.reporte_6_porcentaje_efectivo()
        
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_6_porcentaje_efectivo.xlsx")
            
            col1, col2 = st.columns(2)
            
            with col1:
                top = resultado.head(20).reset_index()
                fig = viz.crear_barras(
                    top,
                    'codunicocli_p',
                    'porcentaje_efectivo',
                    'Top 20 Clientes por % Efectivo',
                    'Cliente',
                    '% Efectivo'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                top = resultado.sort_values('porcentaje_monto_efectivo', ascending=False).head(20).reset_index()
                fig = viz.crear_barras(
                    top,
                    'codunicocli_p',
                    'porcentaje_monto_efectivo',
                    'Top 20 por % Monto en Efectivo',
                    'Cliente',
                    '% Efectivo'
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos")
    elif tipo_analisis == "7. Cuentas Ordenantes Comunes":
        st.header("🏦 Reporte 7: Cuentas Ordenantes Comunes")
        resultado = analizador.reporte_7_cuentas_ordenantes_comunes()
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_7_cuentas_ordenantes.xlsx")
            fig = viz.crear_barras(resultado.head(15).reset_index(), 'CtaOrd', 'cantidad_clientes', 'Top 15 Cuentas', 'Cuenta', 'Clientes')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay cuentas ordenantes comunes")
    
    elif tipo_analisis == "8. Cuentas Beneficiarias Comunes":
        st.header("🏦 Reporte 8: Cuentas Beneficiarias Comunes")
        resultado = analizador.reporte_8_cuentas_beneficiarias_comunes()
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_8_cuentas_beneficiarias.xlsx")
            fig = viz.crear_barras(resultado.head(15).reset_index(), 'CtaBen', 'cantidad_clientes', 'Top 15 Cuentas', 'Cuenta', 'Clientes')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay cuentas beneficiarias comunes")
    
    elif tipo_analisis == "9. Operaciones Simultáneas":
        st.header("⚡ Reporte 9: Operaciones Simultáneas")
        minutos = st.slider("Ventana de tiempo (minutos)", 5, 60, 30)
        resultado, stats = analizador.reporte_9_operaciones_simultaneas(minutos)
        if not resultado.empty:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Casos", f"{stats['total_casos']:,}")
            with col2:
                st.metric("Promedio % Dispuesto", f"{stats['promedio_porcentaje']:.2f}%")
            with col3:
                st.metric("Monto Total Dispuesto", f"${stats['monto_total_dispuesto']:,.2f}")
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_9_operaciones_simultaneas.xlsx")
        else:
            st.info("No se encontraron operaciones simultáneas")
    
    elif tipo_analisis == "10. Ranking de Operaciones":
        st.header("📋 Reporte 10: Ranking de Operaciones")
        ranking_cant, ranking_monto = analizador.reporte_10_ranking_operaciones()
        tab1, tab2 = st.tabs(["Por Cantidad", "Por Monto"])
        with tab1:
            st.dataframe(ranking_cant, use_container_width=True)
            descargar_excel(ranking_cant, "reporte_10_ranking_cantidad.xlsx")
            fig = viz.crear_barras(ranking_cant.head(15).reset_index(), 'TipoOpe', 'cantidad_operaciones', 'Top 15 Operaciones', 'Tipo', 'Cantidad')
            st.plotly_chart(fig, use_container_width=True)
        with tab2:
            st.dataframe(ranking_monto, use_container_width=True)
            descargar_excel(ranking_monto, "reporte_10_ranking_monto.xlsx")
            fig = viz.crear_barras(ranking_monto.head(15).reset_index(), 'TipoOpe', 'monto_total', 'Top 15 por Monto', 'Tipo', 'Monto')
            st.plotly_chart(fig, use_container_width=True)
    
    elif tipo_analisis == "11. Actividad Ejecutantes":
        st.header("💼 Reporte 11: Actividad Ejecutantes")
        ranking_cant, ranking_monto = analizador.reporte_11_actividad_ejecutantes()
        tab1, tab2 = st.tabs(["Por Cantidad", "Por Monto"])
        with tab1:
            st.dataframe(ranking_cant, use_container_width=True)
            descargar_excel(ranking_cant, "reporte_11_actividad_ejecutantes_cantidad.xlsx")
        with tab2:
            st.dataframe(ranking_monto, use_container_width=True)
            descargar_excel(ranking_monto, "reporte_11_actividad_ejecutantes_monto.xlsx")
    
    elif tipo_analisis == "12. Actividad Ordenantes":
        st.header("💼 Reporte 12: Actividad Ordenantes")
        ranking_cant, ranking_monto = analizador.reporte_12_actividad_ordenantes()
        tab1, tab2 = st.tabs(["Por Cantidad", "Por Monto"])
        with tab1:
            st.dataframe(ranking_cant, use_container_width=True)
            descargar_excel(ranking_cant, "reporte_12_actividad_ordenantes_cantidad.xlsx")
        with tab2:
            st.dataframe(ranking_monto, use_container_width=True)
            descargar_excel(ranking_monto, "reporte_12_actividad_ordenantes_monto.xlsx")
    
    elif tipo_analisis == "13. Actividad Beneficiarios":
        st.header("💼 Reporte 13: Actividad Beneficiarios")
        ranking_cant, ranking_monto = analizador.reporte_13_actividad_beneficiarios()
        tab1, tab2 = st.tabs(["Por Cantidad", "Por Monto"])
        with tab1:
            st.dataframe(ranking_cant, use_container_width=True)
            descargar_excel(ranking_cant, "reporte_13_actividad_beneficiarios_cantidad.xlsx")
        with tab2:
            st.dataframe(ranking_monto, use_container_width=True)
            descargar_excel(ranking_monto, "reporte_13_actividad_beneficiarios_monto.xlsx")
    
    elif tipo_analisis == "14. Consolidado Actividades":
        st.header("📊 Reporte 14: Consolidado Actividades")
        consolidado = analizador.reporte_14_consolidado_actividades()
        if not consolidado.empty:
            st.dataframe(consolidado, use_container_width=True)
            descargar_excel(consolidado, "reporte_14_consolidado_actividades.xlsx")
            fig = viz.crear_barras(consolidado.head(20).reset_index(), consolidado.index.name, 'cantidad_operaciones', 'Top 20 Actividades Consolidadas', 'Actividad', 'Operaciones')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "15. Actividades de Riesgo":
        st.header("⚠️ Reporte 15: Actividades de Riesgo")
        resultados = analizador.reporte_15_actividades_riesgo()
        tab1, tab2, tab3 = st.tabs(["Bombas/Compresores", "Seguridad Privada", "Transporte"])
        with tab1:
            if not resultados['bombas_compresores'].empty:
                st.dataframe(resultados['bombas_compresores'], use_container_width=True)
                descargar_excel(resultados['bombas_compresores'], "reporte_15_bombas.xlsx")
            else:
                st.info("No hay casos")
        with tab2:
            if not resultados['seguridad_privada'].empty:
                st.dataframe(resultados['seguridad_privada'], use_container_width=True)
                descargar_excel(resultados['seguridad_privada'], "reporte_15_seguridad.xlsx")
            else:
                st.info("No hay casos")
        with tab3:
            if not resultados['transporte'].empty:
                st.dataframe(resultados['transporte'], use_container_width=True)
                descargar_excel(resultados['transporte'], "reporte_15_transporte.xlsx")
            else:
                st.info("No hay casos")
    
    elif tipo_analisis == "16. Plaza Efectivo":
        st.header("🏙️ Reporte 16: Plaza Efectivo")
        ranking = analizador.reporte_16_ranking_plaza_efectivo()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_16_plaza_efectivo.xlsx")
            fig = viz.crear_barras(ranking.head(20).reset_index(), 'plaza', 'cantidad_operaciones', 'Top 20 Plazas', 'Plaza', 'Operaciones')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "17. Origen Fondos (Sin Minería)":
        st.header("💰 Reporte 17: Origen Fondos (Sin Minería)")
        ranking = analizador.reporte_17_origen_fondos_sin_mineria()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_17_origen_fondos.xlsx")
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "18. Actividad Ejecutante + Minería":
        st.header("⛏️ Reporte 18: Actividad Ejecutante + Minería")
        ranking = analizador.reporte_18_actividad_ejecutante_con_mineria()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_18_ejecutante_mineria.xlsx")
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "19. Actividad Ordenante + Minería":
        st.header("⛏️ Reporte 19: Actividad Ordenante + Minería")
        ranking = analizador.reporte_19_actividad_ordenante_con_mineria()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_19_ordenante_mineria.xlsx")
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "20. Actividad Beneficiario + Minería":
        st.header("⛏️ Reporte 20: Actividad Beneficiario + Minería")
        ranking = analizador.reporte_20_actividad_beneficiario_con_mineria()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_20_beneficiario_mineria.xlsx")
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "21. Consolidado Minería":
        st.header("⛏️ Reporte 21: Consolidado Minería")
        consolidado = analizador.reporte_21_consolidado_mineria()
        if not consolidado.empty:
            st.dataframe(consolidado, use_container_width=True)
            descargar_excel(consolidado, "reporte_21_consolidado_mineria.xlsx")
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "22. Misma Dirección":
        st.header("🏠 Reporte 22: Misma Dirección")
        resultado = analizador.reporte_22_misma_direccion()
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_22_misma_direccion.xlsx")
        else:
            st.info("No hay coincidencias")
    
    elif tipo_analisis == "23. Mismo Teléfono":
        st.header("📞 Reporte 23: Mismo Teléfono")
        resultado = analizador.reporte_23_mismo_telefono()
        if not resultado.empty:
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_23_mismo_telefono.xlsx")
        else:
            st.info("No hay coincidencias")
    
    elif tipo_analisis == "24. Nacionalidad Ejecutantes":
        st.header("🌏 Reporte 24: Nacionalidad Ejecutantes")
        ranking, stats_chinos = analizador.reporte_24_nacionalidad_ejecutantes()
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_24_nacionalidad_ejecutantes.xlsx")
        with col2:
            st.subheader("Estadísticas de Chinos (CN)")
            st.metric("Operaciones", f"{stats_chinos['operaciones']:,}")
            st.metric("Monto Total", f"${stats_chinos['monto_total']:,.2f}")
            st.metric("Personas Únicas", f"{stats_chinos['personas']:,}")
    
    elif tipo_analisis == "25. Nacionalidad Ordenantes":
        st.header("🌏 Reporte 25: Nacionalidad Ordenantes")
        ranking, stats_chinos = analizador.reporte_25_nacionalidad_ordenantes()
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_25_nacionalidad_ordenantes.xlsx")
        with col2:
            st.subheader("Estadísticas de Chinos (CN)")
            st.metric("Operaciones", f"{stats_chinos['operaciones']:,}")
            st.metric("Monto Total", f"${stats_chinos['monto_total']:,.2f}")
            st.metric("Personas Únicas", f"{stats_chinos['personas']:,}")
    
    elif tipo_analisis == "26. Nacionalidad Beneficiarios":
        st.header("🌏 Reporte 26: Nacionalidad Beneficiarios")
        ranking, stats_chinos = analizador.reporte_26_nacionalidad_beneficiarios()
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_26_nacionalidad_beneficiarios.xlsx")
        with col2:
            st.subheader("Estadísticas de Chinos (CN)")
            st.metric("Operaciones", f"{stats_chinos['operaciones']:,}")
            st.metric("Monto Total", f"${stats_chinos['monto_total']:,.2f}")
            st.metric("Personas Únicas", f"{stats_chinos['personas']:,}")
    
    elif tipo_analisis == "27. Países Recepción Internacional":
        st.header("🌍 Reporte 27: Países Recepción Internacional")
        ranking = analizador.reporte_27_paises_recepcion_internacional()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_27_paises_recepcion.xlsx")
            fig = viz.crear_barras(ranking.head(15).reset_index(), 'CodPaisOrigen', 'cantidad_operaciones', 'Top 15 Países Origen', 'País', 'Operaciones')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "28. Países Envío Internacional":
        st.header("🌍 Reporte 28: Países Envío Internacional")
        ranking = analizador.reporte_28_paises_envio_internacional()
        if not ranking.empty:
            st.dataframe(ranking, use_container_width=True)
            descargar_excel(ranking, "reporte_28_paises_envio.xlsx")
            fig = viz.crear_barras(ranking.head(15).reset_index(), 'CodPaisDestino', 'cantidad_operaciones', 'Top 15 Países Destino', 'País', 'Operaciones')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos")
    
    elif tipo_analisis == "29. Operaciones Entre Clientes":
        st.header("🔄 Reporte 29: Operaciones Entre Clientes")
        resultado, stats = analizador.reporte_29_operaciones_entre_clientes_muestra()
        if not resultado.empty:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Operaciones", f"{stats['total_operaciones_entre_clientes']:,}")
            with col2:
                st.metric("Monto Total", f"${stats['monto_total']:,.2f}")
            with col3:
                st.metric("Pares Únicos", f"{stats['pares_unicos']:,}")
            st.dataframe(resultado, use_container_width=True)
            descargar_excel(resultado, "reporte_29_operaciones_entre_clientes.xlsx")
        else:
            st.info("No hay operaciones entre clientes de la muestra")
    
    elif tipo_analisis == "1. Top 10 - Todas las Columnas":
        st.header("📊 Top 10 por Todas las Columnas")
        resultados = analizador.reporte_top_columnas()
        for nombre, df in resultados.items():
            st.subheader(f"Top 10 - {nombre.replace('_', ' ').title()}")
            col1, col2 = st.columns(2)
            with col1:
                st.dataframe(df, use_container_width=True)
                descargar_excel(df, f"top10_{nombre}.xlsx")
            with col2:
                if not df.empty:
                    fig = viz.crear_barras(df.reset_index(), df.index.name if df.index.name else 'index', 'cantidad', f'Top 10 - {nombre}', nombre, 'Cantidad')
                    st.plotly_chart(fig, use_container_width=True)
            st.divider()

def main():
    st.sidebar.title("🔍 Sistema Análisis RO")
    menu = st.sidebar.radio("Menú Principal", ["Carga de Datos", "Análisis"])
    
    if menu == "Carga de Datos":
        pagina_carga_datos()
    elif menu == "Análisis":
        pagina_analisis()

if __name__ == "__main__":
    main()