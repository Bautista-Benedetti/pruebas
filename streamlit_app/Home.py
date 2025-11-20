import streamlit as st


st.title("Análisis de la Encuesta Permanente de Hogares (EPH)")
st.divider()
    
st.subheader("¿Qué es la EPH?")
st.write("""
    La EPH es un programa nacional de producción permanente de indicadores sociales cuyo objetivo 
    es conocer las características socioeconómicas de la población. Es realiza- da en forma conjunta 
    por el Instituto Nacional de Estadística y Censos (INDEC) y las Direcciones Provinciales de Estadística (DPE).
    """)

st.divider()
st.subheader("Integrantes del grupo")
col1, col2 = st.columns(2)
with col1:
        st.write("- Zubiria Hilario")
        st.write("- Nogueira Laspiur Ana Julia")
        st.write("- Bautista Benedetti")
        st.write("- Grau Mariana")
        st.write("- De La Cruz Damiani Juan")

with col2:
    st.write("") 
    
st.divider()
st.info("En la etapa 2 se agregarán las indicaciones de uso de la interfaz.")

