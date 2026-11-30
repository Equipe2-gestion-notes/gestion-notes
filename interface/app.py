
import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Gestion des notes",
    page_icon="📚",
    layout="wide"
)

# Titre principal
st.title("📚 Gestion des notes")

# Présentation
st.write(
    "Bienvenue sur votre plateforme de gestion "
    "des notes et des résultats académiques."
)

# Première section
st.header("Tableau de bord")

# Indicateurs provisoires
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Étudiants", "6")

with col2:
    st.metric("Moyenne générale", "13,06/20")

with col3:
    st.metric("Meilleure moyenne", "17,00/20")
