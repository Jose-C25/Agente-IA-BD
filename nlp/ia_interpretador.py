# POR SI LAS REGLAS FALLAN, SE EJECUTA ESTE CÓDIGO PARA QUE UNA IA RESPALDE
import os
import re
from dotenv import load_dotenv
from openai import OpenAI
from core.schema_utils import get_tables, get_table_info

load_dotenv()

class IAInterpretador:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY") #AQUI SE OBTIENE LA API KEY DE EL env
        self.client = OpenAI(api_key=self.api_key, base_url="https://api.groq.com/openai/v1") if self.api_key else None

    def generar_sql(self, instruccion: str) -> str:
        if not self.client:
            return None
        try:
            schema_parts = []
            alias_map = {"empleados": "e", "puestos": "p", "departamentos": "d", "direcciones": "dir", "ciudades": "c"}
            for table in get_tables():
                cols = get_table_info(table)
                if not cols: continue
                cols_str = ", ".join([f"{c['name']}" for c in cols])
                alias = alias_map.get(table, table[0])
                schema_parts.append(f"{table} AS {alias}: {cols_str}")
            schema_str = " | ".join(schema_parts)

            system_prompt = f"""
ERES UN EXPERTO EN SQLite.

ESQUEMA (usa estos alias):
{schema_str}

REGLAS:
1. Usa LIKE ? con %valor% para nombres, ciudades, puestos
2. En SUBCONSULTAS → usa p2, d2, etc.
3. Usa LEFT JOIN + COALESCE para mostrar datos incluso si faltan
4. calle → direcciones.calle
5. salario → puestos.salario_base
6. Solo SQL + ;

EJEMPLOS:
"Muestra a Alex" → WHERE e.nombre LIKE ?;
"Salario mayor promedio" → WHERE p.salario_base > (SELECT AVG(p2.salario_base) FROM puestos p2);

Cuando sea un UPDATE puedes ignorar el esquema de los alias  de las tablas {schema_str}en vez de ser por ejemplo empleados e, que sea para evitar errores de sintaxis
EJEMPLO UPDATE:
UPDATE empleados
"Modifica a José Chub, que su nombre sea Jocote Chub" 
SET nombre = 'Jocote Chub'
WHERE nombre LIKE 'José Chub';
SOLO SQL.
            """.strip()

            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": instruccion}
                ],
                max_tokens=500,
                temperature=0.0
            )

            sql = response.choices[0].message.content.strip()
            sql = re.sub(r'```sql|```', '', sql, flags=re.IGNORECASE).strip()
            if not sql.endswith(";"):
                sql += ";"

            if not re.search(r'\b(SELECT|INSERT|UPDATE|DELETE)\b', sql, re.I):
                return None

            print(f"Groq generó: {sql}")
            return sql

        except Exception as e:
            print(f"Error Groq: {e}")
            return None