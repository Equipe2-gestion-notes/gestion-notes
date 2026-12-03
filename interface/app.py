
import streamlit as st

from database import (
    init_db,
    migrate_schema,
    get_academic_overview,
)

from students import show_students


# ============================================================
# CONFIGURATION GENERALE
# ============================================================

st.set_page_config(
    page_title="UNISCHOOL | Gestion académique",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# INITIALISATION DE LA BASE DE DONNEES
# ============================================================

try:
    init_db()
    migrate_schema()
except Exception as error:
    st.error(f"Erreur lors de l'initialisation de la base : {error}")
    st.stop()


# ============================================================
# STYLE DE L'APPLICATION
# ============================================================

st.markdown(
    """
    <style>
        .stApp {
            background-color: #f5f7fb;
        }

        [data-testid="stSidebar"] {
            background-color: #14213d;
        }

        [data-testid="stSidebar"] * {
            color: white;
        }

        .main-title {
            color: #14213d;
            font-size: 30px;
            font-weight: 700;
        }

        .subtitle {
            color: #64748b;
            font-size: 15px;
        }

        div[data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #e5e7eb;
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stMetricValue"] {
            color: #14213d;
        }

        .sidebar-brand {
            font-size: 27px;
            font-weight: bold;
            text-align: center;
            padding: 15px 0;
            color: white;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-brand">🎓 UNISCHOOL</div>',
        unsafe_allow_html=True,
    )

    st.caption("SYSTÈME DE GESTION ACADÉMIQUE")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Tableau de bord",
            "Étudiants",
            "Admissions",
            "Inscriptions",
            "Enseignants",
            "Départements et formations",
            "Classes et matières",
            "Notes et évaluations",
            "Résultats et classements",
            "Présences et absences",
            "Finances et paiements",
            "Documents",
            "Utilisateurs",
            "Rapports",
            "Notifications",
            "Paramètres",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.caption("UNISCHOOL — Version 1.1.0")
    st.caption("Gestion académique")


# ============================================================
# TABLEAU DE BORD
# ============================================================

if page == "Tableau de bord":

    st.markdown(
        '<div class="main-title">Tableau de bord académique</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="subtitle">Vue globale de l’établissement</div>',
        unsafe_allow_html=True,
    )

    st.write("")

    stats = get_academic_overview()

    # Première ligne d'indicateurs

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Étudiants",
        stats["total_students"],
    )

    col2.metric(
        "Enseignants",
        stats["total_teachers"],
    )

    col3.metric(
        "Classes",
        stats["total_classes"],
    )

    col4.metric(
        "Formations",
        stats["total_programs"],
    )

    st.write("")

    # Deuxième ligne d'indicateurs

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Inscriptions",
        stats["total_enrollments"],
    )

    col6.metric(
        "Évaluations",
        stats["total_assessments"],
    )

    col7.metric(
        "Paiements",
        stats["total_payments"],
    )

    col8.metric(
        "Absences",
        stats["total_absences"],
    )

    st.divider()

    st.subheader("Activité académique")

    st.info(
        "Les indicateurs sont actualisés à partir des données "
        "enregistrées dans la base de données."
    )


# ============================================================
# GESTION DES ETUDIANTS
# ============================================================

elif page == "Étudiants":

    show_students()


# ============================================================
# AUTRES MODULES
# ============================================================

else:

    st.title(page)

    st.caption("Module de gestion académique UNISCHOOL")

    modules = {
        "Admissions": (
            "Gestion des candidatures, des dossiers et des décisions "
            "d'admission."
        ),

        "Inscriptions": (
            "Gestion des inscriptions et réinscriptions des étudiants."
        ),

        "Enseignants": (
            "Gestion des enseignants et de leurs informations professionnelles."
        ),

        "Départements et formations": (
            "Organisation des départements, formations et niveaux d'études."
        ),

        "Classes et matières": (
            "Gestion des classes, unités d'enseignement et matières."
        ),

        "Notes et évaluations": (
            "Saisie et gestion des notes de contrôle continu, TP et examens."
        ),

        "Résultats et classements": (
            "Calcul des moyennes, validation des résultats et classements."
        ),

        "Présences et absences": (
            "Suivi des présences, retards et absences des étudiants."
        ),

        "Finances et paiements": (
            "Gestion des frais de scolarité, factures, paiements et reçus."
        ),

        "Documents": (
            "Gestion des relevés de notes, attestations et documents scolaires."
        ),

        "Utilisateurs": (
            "Gestion des comptes, rôles et autorisations d'accès."
        ),

        "Rapports": (
            "Production des rapports académiques et financiers."
        ),

        "Notifications": (
            "Gestion des notifications destinées aux étudiants et au personnel."
        ),

        "Paramètres": (
            "Configuration de l'établissement et des règles académiques."
        ),
    }

    st.info(
        modules.get(
            page,
            "Ce module sera développé dans les prochaines étapes.",
        )
    )

    st.warning(
        "Ce module est prévu dans l'architecture de l'application, "
        "mais ses fonctionnalités ne sont pas encore implémentées."
    )
