#PRIMERAS REGLAS QUE FUNCIONAN CON EXPRESIONES REGULARES 
import re
import unicodedata

class InterpretadorLenguajeNatural:
    def __init__(self):
        self.irrelevantes = [
            "por favor", "dime", "muéstrame", "muestra", "enséñame", "a todos",
            "que viva", "que vivan", "vive", "viven", "viviendo", "en la", "en el",
            "del", "de la", "de los", "de las", "con", "y", "o", "los", "las",
            "un", "una", "unos", "unas", "al", "a la", "a los", "a las"
        ]

    def normalizar(self, texto):
        texto = texto.lower()
        texto = ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')
        for p in self.irrelevantes:
            texto = re.sub(rf'\b{p}\b', ' ', texto)
        return re.sub(r'\s+', ' ', texto).strip()

    def interpretar(self, instruccion):
        texto = self.normalizar(instruccion)
        print(f"Interpretando: '{texto}'")

        # 1. INSERT EMPLEADO COMPLETO (NOMBRE + PUESTO + CIUDAD) 
        if match := re.search(r'\b(agrega|añade|inserta|crea)\s+(?:a?\s+)?empleado\s+(?:llamado\s+|)\s*([a-záéíóúñ\s]+?)\s+(?:el\s+puesto\s+de\s+)?([a-záéíóúñ\s]+?)\s+(?:en|de)\s+([a-záéíóúñ\s\-]+)', texto):
            nombre = match.group(2).strip().title()
            puesto = match.group(3).strip().title()
            ciudad = match.group(4).strip().title()
            ciudad = re.sub(r'\bDe\b', '', ciudad).strip()
            return {
                "accion": "insert_empleado_completo", #CADA UNO LE MANDA AL EJECUTOR LO QUE DEBE HACER JUNTO A LOS DATOS
                "nombre": nombre,
                "puesto": puesto,
                "ciudad": ciudad
            }

        # 2. INSERT EMPLEADO BÁSICO (NOMBRE + PUESTO/DEPTO) 
        if match := re.search(r'\b(agrega|añade|inserta|crea)\s+(?:empleado|trabajador)\s+([a-záéíóúñ\s]+?)\s+(?:en|como)\s+([a-záéíóúñ\s]+)', texto):
            nombre = match.group(2).strip().title()
            puesto_depto = match.group(3).strip().title()
            return {
                "accion": "insert_empleado",
                "nombre": nombre,
                "puesto": puesto_depto,
                "departamento": puesto_depto
            }

        # 3. INSERT PUESTO 
        if match := re.search(r'\b(agrega|crea)\s+puesto\s+([a-záéíóúñ\s]+?)\s+con\s+salario\s+(\d+)', texto):
            puesto = match.group(2).strip().title()
            salario = match.group(3)
            return {"accion": "insert_puesto", "puesto": puesto, "salario": salario}

        # 4. ACTUALIZAR SALARIO 
        if match := re.search(r'\b(actualiza|cambia)\s+salario\s+de\s+([a-záéíóúñ\s]+?)\s+a\s+(\d+)', texto):
            puesto = match.group(1).strip().title()
            salario = match.group(2)
            return {"accion": "update_salario", "puesto": puesto, "salario": salario}

        # 5. ELIMINAR EMPLEADO 
        if match := re.search(r'\b(elimina|borra)\s+(?:al?\s+)?empleado\s+([a-záéíóúñ\s]+)', texto):
            nombre = match.group(1).strip().title()
            return {"accion": "delete_empleado", "nombre": nombre}

        # 6. EMPLEADOS POR PUESTO
        if match := re.search(r'\bempleados?\s+(?:en|del|con)\s+puesto\s+([a-záéíóúñ\s]+)', texto):
            puesto = match.group(1).strip().title()
            return {"accion": "select_por_puesto", "puesto": puesto}

        # 7. EMPLEADOS POR DEPARTAMENTO
        if match := re.search(r'\bempleados?\s+(?:en|del)\s+departamento\s+([a-záéíóúñ\s]+)', texto):
            depto = match.group(1).strip().title()
            return {"accion": "select_por_departamento", "depto": depto}

        # 8. EMPLEADOS POR CIUDAD
        if match := re.search(r'\bempleados?\s+(?:de|en)\s+(?:la\s+)?([a-záéíóúñ\s\-]+?)(?:\s+(?:ciudad|municipio))?$', texto):
            ciudad = match.group(1).strip().title()
            ciudad = re.sub(r'\bDe\b', '', ciudad).strip()
            return {"accion": "select_por_ciudad", "ciudad": ciudad}

        # 9. SALARIO MAYOR A X
        if match := re.search(r'\bempleados?\s+salario\s+mayor\s+a\s+(\d+)', texto):
            salario = match.group(1)
            return {"accion": "select_salario_mayor", "salario": salario}

        # 10. TOP N MEJOR PAGADOS
        if match := re.search(r'\btop\s+(\d+)\s+pagados?', texto):
            n = match.group(1)
            return {"accion": "top_pagados", "n": n}

        # 11. TOP N PEOR PAGADOS
        if match := re.search(r'\b(top\s+(\d+)\s+peor|(\d+)\s+peor)\s+pagados?', texto):
            n = match.group(2) or match.group(3)
            return {"accion": "peor_pagados", "n": n}

        # 12. PROMEDIO SALARIO
        if re.search(r'\bpromedio\s+salario', texto):
            return {"accion": "promedio_salario"}

        # 13. SALARIO > PROMEDIO
        if re.search(r'\bempleados?\s+salario\s+(?:mayor|alto)\s+(?:que\s+)?promedio', texto):
            return {"accion": "salario_mayor_promedio"}

        # 14. MEJOR PAGADO
        if re.search(r'\b(mejor|quien)\s+pagado', texto):
            return {"accion": "mejor_pagado"}

        # 15. LISTAR CIUDADES
        if re.search(r'\bciudades?\b', texto) and "empleados" not in texto:
            return {"accion": "select_ciudades", "sql": "SELECT nombre FROM ciudades ORDER BY nombre;"}

        # 16. TODOS LOS EMPLEADOS
        if "empleados" in texto and not any(x in texto for x in ["ciudad", "calle", "puesto", "departamento", "salario", "top", "mayor", "promedio", "elimina", "agrega", "actualiza"]):
            return {"accion": "select_all"}

        print("→ No hay regla → usando Groq") #PARA SABER QUIÉN GENERA EL SQL Y VERIFICAR EN CASO DE ERRORES
        return None