import sqlite3
import os

DB_PATH = "database/empresa.db"

def init_db():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for tabla in ["empleados", "direcciones", "puestos", "departamentos", "ciudades"]:
        cursor.execute(f"DROP TABLE IF EXISTS {tabla};")

    # === CREAR TABLAS ===
    cursor.execute("CREATE TABLE ciudades (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE NOT NULL);")
    cursor.execute("CREATE TABLE direcciones (id INTEGER PRIMARY KEY AUTOINCREMENT, calle TEXT, ciudad_id INTEGER, FOREIGN KEY (ciudad_id) REFERENCES ciudades(id));")
    cursor.execute("CREATE TABLE puestos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE NOT NULL, salario_base REAL DEFAULT 0);")
    cursor.execute("CREATE TABLE departamentos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE NOT NULL);")
    cursor.execute("""
        CREATE TABLE empleados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            puesto_id INTEGER,
            departamento_id INTEGER,
            direccion_id INTEGER,
            FOREIGN KEY (puesto_id) REFERENCES puestos(id),
            FOREIGN KEY (departamento_id) REFERENCES departamentos(id),
            FOREIGN KEY (direccion_id) REFERENCES direcciones(id)
        );
    """)

    ciudades_gt = [
        "Ciudad de Guatemala", "Quetzaltenango", "Escuintla", "Antigua Guatemala", "Huehuetenango",
        "Cobán", "Chiquimula", "Zacapa", "Jutiapa", "Santa Lucía Cotzumalguapa",
        "Puerto Barrios", "Chimaltenango", "Retalhuleu", "Salamá", "Flores",
        "Mazatenango", "Totonicapán", "Sololá", "San Marcos", "Livingston"
    ]
    for c in ciudades_gt:
        cursor.execute("INSERT INTO ciudades (nombre) VALUES (?);", (c,))

    puestos = [
        ("Desarrollador", 5500),
        ("Gerente", 9000),
        ("Analista", 4500),
        ("Vendedor", 3800),
        ("Asistente", 2800),
        ("Contador", 5000),
        ("Diseñador", 4200)
    ]
    for p, s in puestos:
        cursor.execute("INSERT INTO puestos (nombre, salario_base) VALUES (?, ?);", (p, s))


    departamentos = ["Tecnología", "Ventas", "RRHH", "Finanzas", "Marketing"]
    for d in departamentos:
        cursor.execute("INSERT INTO departamentos (nombre) VALUES (?);", (d,))


    direcciones = [
        ("10a Avenida 5-25 Zona 1", 1),  # Ciudad de Guatemala
        ("Calle Rodolfo Robles 12-34", 2),  # Quetzaltenango
        ("4a Calle 8-15 Zona 3", 3),  # Escuintla
        ("Calle del Arco 22", 4),  # Antigua Guatemala
        ("3a Avenida 10-20", 5),  # Huehuetenango
        ("Calle Principal 1-10", 6),  # Cobán
        ("Av. Central 7-89", 1),  # Ciudad de Guatemala
        ("Calle Real 3-45", 2),  # Quetzaltenango
        ("Calle del Comercio 9-12", 3),  # Escuintla
        ("Calle de los Volcanes 15-30", 4)  # Antigua Guatemala
    ]
    dir_ids = []
    for calle, cid in direcciones:
        cursor.execute("INSERT INTO direcciones (calle, ciudad_id) VALUES (?, ?);", (calle, cid))
        dir_ids.append(cursor.lastrowid)

    # === EMPLEADOS (10 con datos reales) ===
    empleados = [
        ("Juan Pérez", 2, 2, dir_ids[0]),      # Gerente, Ventas, Ciudad de Guatemala
        ("Ana Gómez", 1, 1, dir_ids[1]),       # Desarrollador, Tecnología, Quetzaltenango
        ("Luis Martínez", 4, 2, dir_ids[2]),   # Vendedor, Ventas, Escuintla
        ("Sofía López", 1, 1, dir_ids[3]),     # Desarrollador, Tecnología, Antigua Guatemala
        ("Carlos Ruiz", 3, 3, dir_ids[4]),     # Analista, RRHH, Huehuetenango
        ("María Torres", 1, 1, dir_ids[5]),    # Desarrollador, Tecnología, Cobán
        ("Pedro Sánchez", 5, 4, dir_ids[6]),   # Asistente, Finanzas, Ciudad de Guatemala
        ("Laura Morales", 6, 5, dir_ids[7]),   # Contador, Marketing, Quetzaltenango
        ("Diego Ramírez", 7, 1, dir_ids[8]),    # Diseñador, Tecnología, Escuintla
        ("Elena Castro", 4, 2, dir_ids[9])     # Vendedor, Ventas, Antigua Guatemala
    ]
    for e in empleados:
        cursor.execute("INSERT INTO empleados (nombre, puesto_id, departamento_id, direccion_id) VALUES (?, ?, ?, ?);", e)

    conn.commit()
    conn.close()
    print("Base de datos inicializada con ciudades de Guatemala.")
    print(f"   - {len(ciudades_gt)} ciudades")
    print(f"   - {len(puestos)} puestos")
    print(f"   - {len(departamentos)} departamentos")
    print(f"   - {len(direcciones)} direcciones")
    print(f"   - {len(empleados)} empleados")

if __name__ == "__main__":
    init_db()