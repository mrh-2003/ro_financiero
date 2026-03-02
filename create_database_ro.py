import sqlite3

def create_database():
    conn = sqlite3.connect('ro_analysis.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS cargas (
        id_carga INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_carga TEXT UNIQUE NOT NULL,
        fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        archivo_nombre TEXT,
        total_registros INTEGER
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS operaciones (
        id_operacion INTEGER PRIMARY KEY AUTOINCREMENT,
        id_carga INTEGER,
        CodUbigeo TEXT,
        FechaOp DATE,
        HoraOp TIME,
        TipDocSol TEXT,
        NroDocSol TEXT,
        RUC_Sol TEXT,
        ApPaternoSol TEXT,
        ApMaternoSol TEXT,
        NombresSol TEXT,
        OcupSol TEXT,
        CIIUOcupSol TEXT,
        DireccionSol TEXT,
        DepSol TEXT,
        ProvSol TEXT,
        DisSol TEXT,
        TelefonoSol TEXT,
        TipRelOrd TEXT,
        CondResidenciaOrd TEXT,
        TipPerOrd TEXT,
        TipDocOrd TEXT,
        NroDocOrd TEXT,
        RUC_Ord TEXT,
        ApPaternoOrd TEXT,
        ApMaternoOrd TEXT,
        NombresOrd TEXT,
        OcupOrd TEXT,
        CIIUOcupOrd TEXT,
        DesOcupOrd TEXT,
        CargoOrd TEXT,
        DireccionOrd TEXT,
        DepOrd TEXT,
        ProvOrd TEXT,
        DisOrd TEXT,
        TelefonoOrd TEXT,
        TipDocBen TEXT,
        NroDocBen TEXT,
        RUC_Ben TEXT,
        ApPaternoBen TEXT,
        ApMaternoBen TEXT,
        NombresBen TEXT,
        OcupBen TEXT,
        CIIUOcupBen TEXT,
        DireccionBen TEXT,
        DepBen TEXT,
        ProvBen TEXT,
        DisBen TEXT,
        TelefonoBen TEXT,
        TipoFondo TEXT,
        TipoOpe TEXT,
        DesTipOpe TEXT,
        OrigenFondos TEXT,
        MonedaUtilizada TEXT,
        MonedaUtilizadaCambio TEXT,
        MontoOpe REAL,
        MontoOpeCambio REAL,
        EmpresaSupOrd TEXT,
        TipoCtaOrd TEXT,
        CtaOrd TEXT,
        EntidadExtOrd TEXT,
        EmpresaSupBen TEXT,
        TipoCtaBen TEXT,
        CtaBen TEXT,
        EntidadExtBen TEXT,
        AlcanceOpe TEXT,
        CodPaisOrigen TEXT,
        CodPaisDestino TEXT,
        IntermediarioOpe TEXT,
        FormaOpe TEXT,
        DesFormaOpe TEXT,
        CodigoGenerado_Sol TEXT,
        CodigoGenerado_Ord TEXT,
        CodigoGenerado_Ben TEXT,
        codunicocli_p TEXT,
        codunicocli_b TEXT,
        destipclasifpartyrelacionado TEXT,
        FOREIGN KEY (id_carga) REFERENCES cargas(id_carga)
    )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_operaciones_carga ON operaciones(id_carga)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_operaciones_fecha ON operaciones(FechaOp)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_operaciones_cliente_p ON operaciones(codunicocli_p)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_operaciones_cliente_b ON operaciones(codunicocli_b)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_operaciones_tipo ON operaciones(TipoOpe)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_doc_sol ON operaciones(NroDocSol)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_doc_ord ON operaciones(NroDocOrd)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_doc_ben ON operaciones(NroDocBen)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cta_ord ON operaciones(CtaOrd)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cta_ben ON operaciones(CtaBen)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_direccion_sol ON operaciones(DireccionSol)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_direccion_ord ON operaciones(DireccionOrd)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_direccion_ben ON operaciones(DireccionBen)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_telefono_sol ON operaciones(TelefonoSol)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_telefono_ord ON operaciones(TelefonoOrd)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_telefono_ben ON operaciones(TelefonoBen)')
    
    conn.commit()
    conn.close()
    print("Base de datos RO creada exitosamente")

if __name__ == "__main__":
    create_database()
