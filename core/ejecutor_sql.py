# aqui se reciben las instrucciones dadas por el interpretador y se ejecutan en la BD
import sqlite3
import re
from config.settings import DB_PATH
from nlp.interpretador import InterpretadorLenguajeNatural
from nlp.ia_interpretador import IAInterpretador


class EjecutorSQL:
    def __init__(self):
        self.interpretador = InterpretadorLenguajeNatural()
        self.ia_interpretador = IAInterpretador()

    def _extraer_parametros_ia(self, instruccion: str, sql: str) -> list:
        params = []
        placeholders = sql.count('?')
        if placeholders == 0:
            return []

        texto = instruccion.lower().strip()

        if match := re.search(r'\b(?:muestra|elimina|borra|actualiza)\s+(?:a|al)?\s*([a-záéíóúñ\s]+)', texto):
            nombre = ' '.join(w.capitalize() for w in match.group(1).strip().split())
            params.append(f"%{nombre}%")

        if match := re.search(r'\b(?:en|de)\s+(?:la\s+)?([a-záéíóúñ\s\-]+?)(?:\s+(?:ciudad))?$', texto):
            ciudad = match.group(1).strip().title()
            ciudad = re.sub(r'\bDe\b', '', ciudad).strip()
            params.append(f"%{ciudad}%")

        if match := re.search(r'\b(?:puesto|departamento)\s+([a-záéíóúñ\s]+)', texto):
            valor = match.group(1).strip().title()
            params.append(f"%{valor}%")

        if match := re.search(r'\b(\d{4,})\b', texto):
            params.append(match.group(1))

        return params[:placeholders]

    def ejecutar(self, instruccion_texto: str):
        try:
            conn = sqlite3.connect(DB_PATH, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Se ejecutan primero las reglas definidas
            estructura = self.interpretador.interpretar(instruccion_texto)
            sql = None
            params = None
            origen = "reglas"

            if estructura:
                sql, params = self._formar_sql(estructura, instruccion_texto)
            else:
                # Si no se encuentra una regla, se usa IA
                sql = self.ia_interpretador.generar_sql(instruccion_texto)
                origen = "Groq"
                if sql and '?' in sql:
                    params = self._extraer_parametros_ia(instruccion_texto, sql)

            if not sql:
                conn.close()
                return {"error": "No se pudo generar SQL"}

            sql_mostrar = sql
            if params:
                temp = sql
                for p in params:
                    temp = temp.replace("?", f"'{p}'", 1)
                sql_mostrar = temp
            print(f"Consulta procesada (fuente: {origen}):\n{sql_mostrar.strip()}")

            # EJECUTA
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            if sql.strip().upper().startswith("SELECT"):
                filas = cursor.fetchall()
                columnas = [desc[0] for desc in cursor.description]
                conn.close()
                return {
                    "origen": origen,
                    "consulta": sql_mostrar,
                    "filas": [dict(row) for row in filas],
                    "columnas": columnas
                }
            else:
                conn.commit()
                conn.close()
                return {"origen": origen, "consulta": sql_mostrar, "filas_afectadas": cursor.rowcount} #DEVUELVE INFO PARA LA UI, INCLUSO DEVUELVE QUIEN GENERÓ EL SQL PA VERIFICAR ERRORES SI LO HAY xd

        except Exception as e:
            return {"error": f"Error: {e}"}

        #RESULTADOS SEGÚN LO QUE DEVUELVEN LAS REGLAS
    def _formar_sql(self, estructura: dict, texto: str) -> tuple:
        accion = estructura.get("accion")
        params = []

        if accion == "select_all":
            return """
                SELECT 
                    e.id, 
                    e.nombre, 
                    COALESCE(p.nombre, 'Sin puesto') as puesto,
                    COALESCE(d.nombre, 'Sin depto') as departamento,
                    COALESCE(dir.calle, 'Sin dirección') as calle,
                    COALESCE(c.nombre, 'Sin ciudad') as ciudad,
                    COALESCE(p.salario_base, 0) as salario_base
                FROM empleados e
                LEFT JOIN puestos p ON e.puesto_id = p.id
                LEFT JOIN departamentos d ON e.departamento_id = d.id
                LEFT JOIN direcciones dir ON e.direccion_id = dir.id
                LEFT JOIN ciudades c ON dir.ciudad_id = c.id
                ORDER BY e.nombre;
            """, None

        if accion == "select_por_ciudad":
            ciudad = estructura["ciudad"]
            params = [f"%{ciudad}%"]
            return """
                SELECT 
                    e.id, e.nombre, 
                    COALESCE(p.nombre, 'Sin puesto') as puesto,
                    COALESCE(d.nombre, 'Sin depto') as departamento,
                    COALESCE(dir.calle, 'Sin dirección') as calle,
                    COALESCE(c.nombre, 'Sin ciudad') as ciudad
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                INNER JOIN departamentos d ON e.departamento_id = d.id
                INNER JOIN direcciones dir ON e.direccion_id = dir.id
                INNER JOIN ciudades c ON dir.ciudad_id = c.id
                WHERE c.nombre LIKE ?;
            """, params

        if accion == "select_por_puesto":
            puesto = estructura["puesto"]
            params = [f"%{puesto}%"]
            return """
                SELECT e.nombre, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                WHERE p.nombre LIKE ?;
            """, params

        if accion == "select_por_departamento":
            depto = estructura["depto"]
            params = [f"%{depto}%"]
            return """
                SELECT e.nombre, p.nombre as puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                INNER JOIN departamentos d ON e.departamento_id = d.id
                WHERE d.nombre LIKE ?;
            """, params

        if accion == "select_salario_mayor":
            salario = estructura["salario"]
            params = [salario]
            return """
                SELECT e.nombre, p.nombre as puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                WHERE p.salario_base > ?;
            """, params

        if accion == "top_pagados":
            n = estructura["n"]
            return f"""
                SELECT e.nombre, p.nombre as puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                ORDER BY p.salario_base DESC
                LIMIT {n};
            """, None

        if accion == "peor_pagados":
            n = estructura["n"]
            return f"""
                SELECT e.nombre, p.nombre as puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                ORDER BY p.salario_base ASC
                LIMIT {n};
            """, None

        if accion == "promedio_salario":
            return "SELECT AVG(p.salario_base) as promedio FROM puestos p;", None

        if accion == "salario_mayor_promedio":
            return """
                SELECT e.nombre, p.nombre AS puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                WHERE p.salario_base > (SELECT AVG(p2.salario_base) FROM puestos p2);
            """, None

        if accion == "mejor_pagado":
            return """
                SELECT e.nombre, p.nombre as puesto, p.salario_base
                FROM empleados e
                INNER JOIN puestos p ON e.puesto_id = p.id
                WHERE p.salario_base = (SELECT MAX(p2.salario_base) FROM puestos p2);
            """, None

        if accion == "select_ciudades":
            return estructura["sql"], None

        if accion == "insert_empleado":
            nombre = estructura["nombre"]
            puesto = estructura["puesto"]
            depto = estructura["departamento"]
            params = [nombre, f"{puesto}%", f"{depto}%"]
            return """
                INSERT INTO empleados (nombre, puesto_id, departamento_id, direccion_id)
                VALUES (?, 
                        (SELECT id FROM puestos WHERE nombre LIKE ?),
                        (SELECT id FROM departamentos WHERE nombre LIKE ?),
                        1
                );
            """, params

        if accion == "insert_empleado_completo":
            nombre = estructura["nombre"]
            puesto = estructura["puesto"]
            ciudad = estructura["ciudad"]
            params = [nombre, f"{puesto}%", f"{puesto}%", f"{ciudad}%"]
            return """
                INSERT INTO empleados (nombre, puesto_id, departamento_id, direccion_id)
                SELECT 
                    ?, 
                    p.id,
                    d.id,
                    dir.id
                FROM 
                    (SELECT ? AS puesto_buscar) pb,
                    (SELECT ? AS depto_buscar) db,
                    (SELECT ? AS ciudad_buscar) cb
                LEFT JOIN puestos p ON p.nombre LIKE pb.puesto_buscar
                LEFT JOIN departamentos d ON d.nombre LIKE db.depto_buscar
                LEFT JOIN (direcciones dir INNER JOIN ciudades c ON dir.ciudad_id = c.id) 
                          ON c.nombre LIKE cb.ciudad_buscar
                WHERE p.id IS NOT NULL 
                  AND d.id IS NOT NULL 
                  AND dir.id IS NOT NULL
                LIMIT 1;
            """, params

        if accion == "insert_puesto":
            puesto = estructura["puesto"]
            salario = estructura["salario"]
            params = [puesto, salario]
            return "INSERT INTO puestos (nombre, salario_base) VALUES (?, ?);", params

        if accion == "update_salario":
            salario = estructura["salario"]
            puesto = estructura["puesto"]
            params = [salario, f"%{puesto}%"]
            return "UPDATE puestos SET salario_base = ? WHERE nombre LIKE ?;", params

        if accion == "delete_empleado":
            nombre = estructura["nombre"]
            params = [f"%{nombre}%"]
            return "DELETE FROM empleados WHERE nombre LIKE ?;", params

        if accion == "delete_puesto":
            puesto = estructura["puesto"]
            params = [f"%{puesto}%"]
            return """
                DELETE FROM puestos 
                WHERE nombre LIKE ? 
                AND NOT EXISTS (SELECT 1 FROM empleados WHERE puesto_id = puestos.id);
            """, params

        return None, None