# Sistema de Análisis RO - Registro de Operaciones SBS

Sistema completo de análisis del Registro de Operaciones (RO) para detección de patrones sospechosos según normativa SBS.

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements_ro.txt
```

2. Crear la base de datos:
```bash
python create_database_ro.py
```

3. Ejecutar la aplicación:
```bash
streamlit run app_ro_complete.py
```

O usar el script automático:
```bash
python iniciar_sistema_ro.py
```

## Estructura del Sistema

- `create_database_ro.py`: Crea base de datos SQLite con columnas del RO
- `db_manager_ro.py`: Gestión de base de datos y filtros
- `analizador_ro.py`: Los 29 reportes de análisis + tops por columnas
- `visualizador_ro.py`: Gráficos interactivos (Plotly + NetworkX)
- `generador_informe_ro.py`: Generación de informes PDF
- `app_ro_complete.py`: Aplicación Streamlit completa

## Columnas del RO Soportadas

### Información General
- CodUbigeo, FechaOp, HoraOp
- TipoFondo, TipoOpe, DesTipOpe
- OrigenFondos, MonedaUtilizada, MontoOpe
- AlcanceOpe, FormaOpe, IntermediarioOpe

### Ejecutante/Solicitante
- TipDocSol, NroDocSol, RUC_Sol
- Nombres, Apellidos, OcupSol, CIIUOcupSol
- Dirección, Departamento, Provincia, Distrito
- TelefonoSol

### Ordenante
- TipRelOrd, CondResidenciaOrd, TipPerOrd
- TipDocOrd, NroDocOrd, RUC_Ord
- Nombres, Apellidos, OcupOrd, CIIUOcupOrd
- Dirección, Departamento, Provincia, Distrito
- TelefonoOrd, CtaOrd

### Beneficiario
- TipDocBen, NroDocBen, RUC_Ben
- Nombres, Apellidos, OcupBen, CIIUOcupBen
- Dirección, Departamento, Provincia, Distrito
- TelefonoBen, CtaBen

### Operaciones Internacionales
- CodPaisOrigen, CodPaisDestino
- EntidadExtOrd, EntidadExtBen

### Identificadores
- codunicocli_p (cliente principal)
- codunicocli_b (cliente beneficiario)
- destipclasifpartyrelacionado

## Los 29 Reportes Principales

### 🌍 Transferencias Internacionales
2. Post Transferencia Internacional
27. Países Recepción Internacional
28. Países Envío Internacional

### 👥 Análisis de Actores Comunes
3. Ejecutantes Comunes
4. Ordenantes Comunes
5. Beneficiarios Comunes
7. Cuentas Ordenantes Comunes
8. Cuentas Beneficiarias Comunes

### 💰 Análisis de Operaciones
6. Porcentaje de Efectivo
9. Operaciones Simultáneas
10. Ranking de Operaciones
29. Operaciones Entre Clientes de la Muestra

### 🎯 Actividades Económicas
11. Actividad Ejecutantes
12. Actividad Ordenantes
13. Actividad Beneficiarios
14. Consolidado Actividades

### ⚠️ Análisis de Riesgo
15. Actividades de Riesgo (Bombas, Seguridad, Transporte)
16. Ranking Plaza Efectivo
17. Origen Fondos (Sin Minería)
18. Actividad Ejecutante + Minería
19. Actividad Ordenante + Minería
20. Actividad Beneficiario + Minería
21. Consolidado Minería

### 🔗 Análisis de Conexiones
22. Misma Dirección (Sol-Ord-Ben)
23. Mismo Teléfono (Sol-Ord-Ben)

### 🌏 Análisis de Nacionalidad
24. Nacionalidad Ejecutantes (CN=China)
25. Nacionalidad Ordenantes (CN=China)
26. Nacionalidad Beneficiarios (CN=China)

### 📊 Tops Generales
- Top 10 por TODAS las columnas relevantes
- Rankings detallados con cantidad y montos

## Filtros Generales Disponibles

### Obligatorios del Requerimiento
- MonedaUtilizada
- TipoFondo (efectivo/no efectivo)
- FormaOpe
- Rango de fechas (FechaOp)
- Rango de montos (MontoOpe)
- TipoOpe

### Adicionales (<20 valores únicos)
- TipDocSol
- TipRelOrd
- CondResidenciaOrd
- TipPerOrd
- TipDocOrd
- TipDocBen
- AlcanceOpe
- IntermediarioOpe
- MonedaUtilizadaCambio
- destipclasifpartyrelacionado

## Características del Sistema

### Visualizaciones
- Gráficos de barras interactivos con hover
- Gráficos circulares para distribuciones
- Grafos de red con zoom y navegación
- Escalas logarítmicas cuando es necesario
- Colores diferenciados por categoría

### Exportación
- Todas las tablas se exportan a Excel
- Gráficos copiables
- Informes PDF completos (en desarrollo)

### Análisis Especiales
- Detección de minería (oro, auri, mine, mina)
- Identificación de chinos (CN)
- Actividades de riesgo (dragas, seguridad, transporte)
- Operaciones simultáneas configurables
- Conexiones por dirección y teléfono

## Uso Básico

1. **Cargar Datos**: Subir Excel del RO con el formato SBS
2. **Seleccionar Carga**: Elegir la carga a analizar
3. **Aplicar Filtros**: Usar sidebar para filtrar operaciones
4. **Ejecutar Reportes**: Seleccionar categoría y tipo de análisis
5. **Exportar**: Descargar Excel de cada reporte

## Columnas para Búsquedas Específicas

### Minería
- Campo: OrigenFondos
- Palabras clave: oro, auri, mine, mina

### Actividades de Riesgo
- Bombas/Compresores: BOMBAS, COMPRESORES, GRIFOS, VALVULAS, FABC
- Seguridad: SEGURIDAD PRIVADA, ACTIVIDS.CSEGURIDAD
- Transporte: TRANSP

### Nacionalidad China
- Campos: CIIUOcupSol, CIIUOcupOrd, CIIUOcupBen
- Valor: CN

## Notas Técnicas

- Base de datos: SQLite con índices optimizados
- Gráficos: Plotly (interactivos)
- Grafos: NetworkX + PyVis
- Formato RO: Según Instructivo SBS Enero 2021
- Encoding: UTF-8
- Montos: Formato decimal con 2 decimales

## Soporte

Sistema diseñado para análisis UIF según normativa SBS de Perú.
Adaptable a otros registros de operaciones similares.
