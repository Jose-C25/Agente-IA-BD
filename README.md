# Agente IA BD – Lenguaje Natural a SQL

**Convierte instrucciones en español a consultas SQL usando reglas + IA (Groq).**  
**Base de datos de prueba incluida** → funciona al clonar.

---

## Funcionalidades

| Instrucción | Ejemplo |
|------------|--------|
| Mostrar todos | `Muestra a todos los empleados` |
| Filtrar por Nombre | `Muestra a Ana` |
| Filtrar por puesto | `Empleados con puesto de vendedor` |
| Insertar completo | `Agrega a Alex Poc como vendedor en Cobán` |
| Insertar básico | `Agrega empleado Ana en Ventas` |
| Salario promedio | `¿Cuál es el salario promedio?` |
| Eliminar | `Elimina al empleado Ana López` |
| Top / Promedio | `Top 3 mejor pagados`, `Empleados con salario mayor al promedio` |
| Listar ciudades | `Muestra las ciudades` |

---


## Requisitos y ejecución
**-Se debe crear un archivo .env donde se incluya una API KEY de groq.**

```bash
Python 3.8+
pip install python-dotenv openai
streamlit run main.py
