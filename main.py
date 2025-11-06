#INTERFAZ SIMPLE CON STREAMLIT
import streamlit as st
from core.ejecutor_sql import EjecutorSQL

if "ejecutor" not in st.session_state:
    st.session_state.ejecutor = EjecutorSQL()

ejecutor = st.session_state.ejecutor

st.title("Agente NL to SQL")
st.markdown("Escribe una instrucción en lenguaje natural.")

instruccion = st.text_area("Instrucción", height=100, placeholder="Ej: Lista Empleados")

if st.button("Ejecutar"):
    if not instruccion.strip():
        st.warning("Escribe una instrucción.")
        st.stop()

    resultado = ejecutor.ejecutar(instruccion)

    if "error" in resultado:
        st.error(resultado["error"])
    else:
        st.success(f"Fuente: {resultado['origen'].upper()}")
        st.code(resultado["consulta"], language="sql")

        if "filas" in resultado:
            filas = resultado["filas"]
            if filas:
                st.write("**Resultados:**")
                st.dataframe(filas) 
            else:
                st.info("**No se encontraron resultados.**")
                if "columnas" in resultado:
                    st.dataframe({col: [] for col in resultado["columnas"]})
        elif "filas_afectadas" in resultado:
            st.success(f"{resultado['filas_afectadas']} filas afectadas")