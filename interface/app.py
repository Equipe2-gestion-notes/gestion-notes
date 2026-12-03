import streamlit as st
import pandas as pd
import json
import uuid
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Gestion académique",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "donnees"
DOSSIER.mkdir(exist_ok=True)

FICHIER_ELEVES = DOSSIER / "eleves_app.csv"
FICHIER_INFOS = DOSSIER / "parametres_app.json"
FICHIER_AVIS = DOSSIER / "avis_utilisateurs.csv"

# =====================================================
# THEME GRAPHIQUE
# =====================================================

BLEU_FONCE = "#123B66"
BLEU = "#2563EB"
BLEU_CLAIR = "#DBEAFE"
VERT = "#16A34A"
ORANGE = "#F59E0B"
ROUGE = "#DC2626"
GRIS = "#64748B"

st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: "Times New Roman", serif !important;
}

.stApp {
    background-color: #0B1020;
    color: #F8FAFC;
}

[data-testid="stHeader"] {
    background: rgba(11,16,32,0.92);
}

[data-testid="stSidebar"] {
    background: #070B16;
    border-right: 2px solid #2563EB;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #CBD5E1 !important;
}

h1, h2, h3, h4 {
    color: #F8FAFC !important;
    font-family: "Times New Roman", serif !important;
}

p, label, .stMarkdown {
    font-size: 17px;
}

/* Cartes blanches : indicateurs */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 5px solid #2563EB;
    padding: 18px;
    border-radius: 13px;
    box-shadow: 0 3px 12px rgba(0, 0, 0, 0.35);
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #475569 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricValue"] * {
    color: #123B66 !important;
    font-weight: bold;
}

/* Boutons */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: #2563EB;
    color: #FFFFFF !important;
    border: none;
    border-radius: 9px;
    min-height: 42px;
    font-weight: bold;
    transition: 0.2s;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #1D4ED8;
    color: #FFFFFF !important;
}

/* Champs de saisie */
input, textarea {
    border-radius: 8px !important;
}

[data-baseweb="select"] {
    border-radius: 8px !important;
}

/* Tableaux, formulaires, avis */
[data-testid="stDataFrame"] {
    border: 1px solid #26324D;
    border-radius: 12px;
}

[data-testid="stForm"] {
    background: #131A2B;
    border: 1px solid #26324D;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stExpander"] {
    background: #131A2B;
    border: 1px solid #26324D;
    border-radius: 12px;
}

hr {
    border-color: #26324D;
}

/* Bandeau de titre blanc, comme sur la capture */
.bandeau {
    background: #FFFFFF;
    color: #123B66;
    border-left: 6px solid #2563EB;
    padding: 25px;
    border-radius: 14px;
    text-align: center;
    font-size: 29px;
    font-weight: bold;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.35);
}

.sous-titre {
    color: #94A3B8;
    font-size: 16px;
    margin-top: -8px;
}

.info-carte {
    background: #131A2B;
    border: 1px solid #26324D;
    border-radius: 12px;
    padding: 18px;
}

.pied-page {
    text-align: center;
    color: #94A3B8;
    font-size: 13px;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# CHARGEMENT DES PARAMETRES
# =====================================================

def charger_infos():
    infos = {}

    if FICHIER_INFOS.exists():
        try:
            with open(FICHIER_INFOS, "r", encoding="utf-8") as f:
                infos = json.load(f)
        except (OSError, json.JSONDecodeError):
            infos = {}

    infos.setdefault("etablissement", "")
    infos.setdefault("annee", "2026-2027")
    infos.setdefault("filieres", [
        "Informatique",
        "Comptabilité",
        "Gestion"
    ])
    infos.setdefault("classes", [
        "Licence 1",
        "Licence 2",
        "Licence 3",
        "BTS 1",
        "BTS 2"
    ])
    infos.setdefault("matieres", [
        {"nom": "Français", "coefficient": 2},
        {"nom": "Mathématiques", "coefficient": 2},
        {"nom": "Anglais", "coefficient": 1}
    ])

    return infos


def sauvegarder_infos(infos):
    with open(FICHIER_INFOS, "w", encoding="utf-8") as f:
        json.dump(infos, f, ensure_ascii=False, indent=4)


infos = charger_infos()


# =====================================================
# DONNEES DES ETUDIANTS
# =====================================================

def colonnes_eleves():
    return (
        ["ID", "Nom", "Prenom", "Filiere", "Classe"]
        + ["Note - " + m["nom"] for m in infos["matieres"]]
    )


def charger_eleves():
    if FICHIER_ELEVES.exists():
        try:
            df = pd.read_csv(
                FICHIER_ELEVES,
                sep=";",
                encoding="utf-8-sig",
                dtype={"ID": str}
            )
        except (OSError, UnicodeDecodeError, pd.errors.ParserError):
            df = pd.DataFrame()
    else:
        df = pd.DataFrame()

    for col in ["Nom", "Prenom", "Filiere", "Classe"]:
        if col not in df.columns:
            df[col] = ""

    if "ID" not in df.columns:
        df["ID"] = [str(uuid.uuid4()) for _ in range(len(df))]

    df["ID"] = df["ID"].fillna("").astype(str)

    for i in df.index:
        if not df.loc[i, "ID"].strip():
            df.loc[i, "ID"] = str(uuid.uuid4())

    for col in colonnes_eleves():
        if col not in df.columns:
            df[col] = float("nan")

    autres_notes = [
        c for c in df.columns
        if c.startswith("Note - ") and c not in colonnes_eleves()
    ]

    return df[colonnes_eleves() + autres_notes]


def sauvegarder_eleves(df):
    df.to_csv(
        FICHIER_ELEVES,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )


eleves = charger_eleves()


# =====================================================
# GESTION DES AVIS
# =====================================================

COLONNES_AVIS = ["Date", "Utilisateur", "Note", "Commentaire"]


def charger_avis():
    if FICHIER_AVIS.exists():
        try:
            avis = pd.read_csv(
                FICHIER_AVIS,
                sep=";",
                encoding="utf-8-sig"
            )

            for col in COLONNES_AVIS:
                if col not in avis.columns:
                    avis[col] = ""

            return avis[COLONNES_AVIS]

        except (OSError, UnicodeDecodeError, pd.errors.ParserError):
            pass

    return pd.DataFrame(columns=COLONNES_AVIS)


def sauvegarder_avis(df):
    df.to_csv(
        FICHIER_AVIS,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )


avis = charger_avis()


# =====================================================
# CALCUL DES MOYENNES
# =====================================================

def calculer_moyenne(ligne):
    total = 0.0
    total_coefficients = 0.0

    for matiere in infos["matieres"]:
        colonne = "Note - " + matiere["nom"]

        try:
            note = float(ligne[colonne])
            coefficient = float(matiere["coefficient"])

            if 0 <= note <= 20 and coefficient > 0:
                total += note * coefficient
                total_coefficients += coefficient

        except (ValueError, TypeError, KeyError):
            continue

    if total_coefficients == 0:
        return None

    return total / total_coefficients


def creer_resultats(df):
    resultat = df[
        ["ID", "Nom", "Prenom", "Filiere", "Classe"]
    ].copy()

    resultat["Moyenne"] = [
        calculer_moyenne(row)
        for _, row in df.iterrows()
    ]

    resultat["Décision"] = resultat["Moyenne"].apply(
        lambda x: (
            "Admis"
            if pd.notna(x) and x is not None and x >= 10
            else "Remise à niveau"
            if pd.notna(x) and x is not None
            else "Moyenne indisponible"
        )
    )

    resultat = resultat.sort_values(
        "Moyenne",
        ascending=False,
        na_position="last"
    ).reset_index(drop=True)

    resultat.insert(0, "Rang", range(1, len(resultat) + 1))

    return resultat


def nom_complet(ligne):
    return f"{ligne['Nom']} {ligne['Prenom']}"


def obtenir_statistiques(df):
    resultats = creer_resultats(df)
    valides = resultats.dropna(subset=["Moyenne"])

    total = len(valides)

    if total == 0:
        return resultats, valides, 0, 0, 0, 0

    admis = int((valides["Moyenne"] >= 10).sum())
    remise = int((valides["Moyenne"] < 10).sum())

    pourcentage_admis = admis / total * 100
    pourcentage_remise = remise / total * 100

    return (
        resultats,
        valides,
        total,
        admis,
        remise,
        pourcentage_remise
    )


# =====================================================
# FONCTION POUR LES DIAGRAMMES CIRCULAIRES
# =====================================================

def diagramme_anneau(
    valeurs,
    labels,
    titre,
    centre,
    couleurs
):
    fig, ax = plt.subplots(figsize=(5, 4))

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    total = sum(valeurs)

    if total == 0:
        ax.text(
            0.5, 0.5,
            "Aucune donnée disponible",
            ha="center",
            va="center",
            fontsize=12,
            color=GRIS
        )
        ax.axis("off")

    else:
        ax.pie(
            valeurs,
            labels=None,
            colors=couleurs,
            startangle=90,
            counterclock=False,
            wedgeprops={
                "width": 0.34,
                "edgecolor": "white",
                "linewidth": 3
            }
        )

        ax.text(
            0, 0.08,
            centre,
            ha="center",
            va="center",
            fontsize=23,
            fontweight="bold",
            color=BLEU_FONCE
        )

        ax.text(
            0, -0.18,
            "des étudiants",
            ha="center",
            va="center",
            fontsize=10,
            color=GRIS
        )

        ax.legend(
            labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.12),
            ncol=2,
            frameon=False,
            fontsize=9
        )

        ax.set_title(
            titre,
            fontsize=13,
            fontweight="bold",
            color=BLEU_FONCE,
            pad=15
        )

    plt.tight_layout()
    return fig


def afficher_repartition(valides):
    total = len(valides)

    if total == 0:
        st.info("Aucune moyenne disponible pour construire le graphique.")
        return

    admis = int((valides["Moyenne"] >= 10).sum())
    remise = int((valides["Moyenne"] < 10).sum())

    pct_remise = remise / total * 100
    pct_admis = admis / total * 100

    col1, col2 = st.columns([1.2, 1])

    with col1:
        fig = diagramme_anneau(
            [admis, remise],
            [
                f"Admis : {admis}",
                f"Remise à niveau : {remise}"
            ],
            "Situation académique",
            f"{pct_remise:.1f}%",
            [VERT, ROUGE]
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with col2:
        st.markdown("### Résumé des résultats")

        st.metric(
            "Étudiants admis",
            f"{admis} ({pct_admis:.1f} %)"
        )

        st.metric(
            "Étudiants à remettre à niveau",
            f"{remise} ({pct_remise:.1f} %)"
        )

        st.caption(
            "La remise à niveau concerne les étudiants "
            "ayant une moyenne inférieure à 10/20."
        )


# =====================================================
# MENU LATERAL
# =====================================================

st.sidebar.markdown(
    "<h1 style='text-align:center;'>🎓 GESTION ACADÉMIQUE</h1>",
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "MENU PRINCIPAL",
    [
        "🏠 Tableau de bord",
        "👨‍🎓 Liste des étudiants",
        "➕ Ajouter un étudiant",
        "✏️ Modifier un étudiant",
        "🗑️ Supprimer un étudiant",
        "🏆 Classements",
        "📊 Statistiques et graphiques",
        "💬 Avis des utilisateurs",
        "🏫 Paramètres"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🏫 Établissement")
st.sidebar.write(infos["etablissement"] or "Non renseigné")

st.sidebar.markdown("### 📅 Année académique")
st.sidebar.write(infos["annee"])

st.sidebar.markdown("---")
st.sidebar.caption("Gestion académique | Version 4.0")


# =====================================================
# TABLEAU DE BORD
# =====================================================

if page == "🏠 Tableau de bord":

    st.markdown(
        "<div class='bandeau'>🎓 TABLEAU DE BORD ACADÉMIQUE</div>",
        unsafe_allow_html=True
    )

    st.write("")
    st.markdown(
        "<p class='sous-titre'>Vue générale des performances de votre établissement.</p>",
        unsafe_allow_html=True
    )

    (
        resultats,
        valides,
        total,
        admis,
        remise,
        pct_remise
    ) = obtenir_statistiques(eleves)

    moyenne_generale = (
        valides["Moyenne"].mean()
        if not valides.empty else 0
    )

    pct_admis = (
        admis / total * 100
        if total else 0
    )

    a, b, c, d = st.columns(4)

    a.metric("👨‍🎓 Étudiants inscrits", len(eleves))
    b.metric("📊 Moyenne générale", f"{moyenne_generale:.2f}/20")
    c.metric("🏆 Taux de réussite", f"{pct_admis:.1f}%")
    d.metric("⚠️ Remise à niveau", f"{pct_remise:.1f}%")

    st.divider()

    st.subheader("📈 Situation académique")

    if not valides.empty:
        afficher_repartition(valides)
    else:
        st.info("Ajoutez des notes pour afficher les statistiques.")

    st.divider()

    st.subheader("🏆 Les meilleurs étudiants")

    if not resultats.empty:
        st.dataframe(
            resultats[
                ["Rang", "Nom", "Prenom", "Filiere", "Classe", "Moyenne"]
            ].head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Aucun étudiant enregistré.")

    st.divider()

    st.subheader("📚 Répartition par filière")

    if not valides.empty:
        par_filiere = (
            valides.groupby("Filiere")["Moyenne"]
            .mean()
            .round(2)
            .sort_values(ascending=False)
        )

        st.bar_chart(par_filiere, color=BLEU)

    else:
        st.info("Aucune donnée disponible.")


# =====================================================
# LISTE DES ETUDIANTS
# =====================================================

elif page == "👨‍🎓 Liste des étudiants":

    st.title("👨‍🎓 Liste des étudiants")

    if eleves.empty:
        st.info("Aucun étudiant enregistré.")

    else:
        recherche = st.text_input("🔎 Rechercher par nom ou prénom")

        affichage = eleves.copy()

        if recherche.strip():
            masque = (
                affichage["Nom"].astype(str).str.contains(
                    recherche, case=False, na=False
                )
                |
                affichage["Prenom"].astype(str).str.contains(
                    recherche, case=False, na=False
                )
            )
            affichage = affichage[masque]

        st.write(f"Nombre d'étudiants : {len(affichage)}")

        st.dataframe(
            affichage.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Télécharger la liste",
            data=affichage.drop(columns=["ID"]).to_csv(
                sep=";", index=False
            ).encode("utf-8-sig"),
            file_name="liste_etudiants.csv",
            mime="text/csv"
        )


# =====================================================
# AJOUTER UN ETUDIANT
# =====================================================

elif page == "➕ Ajouter un étudiant":

    st.title("➕ Enregistrer un étudiant")

    with st.form("ajouter_etudiant"):

        st.subheader("👤 Identité")

        col1, col2 = st.columns(2)

        nom = col1.text_input("Nom")
        prenom = col2.text_input("Prénom")

        st.subheader("🎓 Parcours académique")

        col1, col2 = st.columns(2)

        filiere = col1.selectbox("Filière", infos["filieres"])
        classe = col2.selectbox("Classe", infos["classes"])

        st.divider()
        st.subheader("📚 Notes")

        notes = {}
        colonnes = st.columns(2)

        for i, matiere in enumerate(infos["matieres"]):
            notes[matiere["nom"]] = colonnes[i % 2].number_input(
                f"{matiere['nom']} /20",
                min_value=0.0,
                max_value=20.0,
                step=0.5,
                key="ajout_" + matiere["nom"]
            )

        enregistrer = st.form_submit_button(
            "💾 ENREGISTRER L'ÉTUDIANT",
            use_container_width=True
        )

        if enregistrer:

            if not nom.strip() or not prenom.strip():
                st.error("Le nom et le prénom sont obligatoires.")

            else:
                noms = eleves["Nom"].fillna("").astype(str).str.strip().str.casefold()
                prenoms = eleves["Prenom"].fillna("").astype(str).str.strip().str.casefold()

                doublon = eleves[
                    (noms == nom.strip().casefold())
                    &
                    (prenoms == prenom.strip().casefold())
                    &
                    (eleves["Filiere"].fillna("").astype(str) == filiere)
                    &
                    (eleves["Classe"].fillna("").astype(str) == classe)
                ]

                if not doublon.empty:
                    st.error(
                        "Cet étudiant existe déjà dans cette filière et cette classe."
                    )

                else:
                    nouveau = {
                        "ID": str(uuid.uuid4()),
                        "Nom": nom.strip(),
                        "Prenom": prenom.strip(),
                        "Filiere": filiere,
                        "Classe": classe
                    }

                    for matiere, note in notes.items():
                        nouveau["Note - " + matiere] = note

                    eleves = pd.concat(
                        [eleves, pd.DataFrame([nouveau])],
                        ignore_index=True
                    )

                    sauvegarder_eleves(eleves)

                    st.success("Étudiant enregistré avec succès.")
                    st.rerun()


# =====================================================
# MODIFIER UN ETUDIANT
# =====================================================

elif page == "✏️ Modifier un étudiant":

    st.title("✏️ Modifier un étudiant")

    if eleves.empty:
        st.warning("Aucun étudiant à modifier.")

    else:
        choix = st.selectbox(
            "Sélectionner un étudiant",
            eleves["ID"].tolist(),
            format_func=lambda identifiant: nom_complet(
                eleves[eleves["ID"] == identifiant].iloc[0]
            )
        )

        position = eleves.index[eleves["ID"] == choix][0]
        eleve = eleves.loc[position]

        with st.form("modifier_etudiant"):

            col1, col2 = st.columns(2)

            nom = col1.text_input("Nom", str(eleve["Nom"]))
            prenom = col2.text_input("Prénom", str(eleve["Prenom"]))

            col1, col2 = st.columns(2)

            filieres = list(dict.fromkeys(
                infos["filieres"] + [str(eleve["Filiere"])]
            ))

            classes = list(dict.fromkeys(
                infos["classes"] + [str(eleve["Classe"])]
            ))

            filiere = col1.selectbox(
                "Filière",
                filieres,
                index=filieres.index(str(eleve["Filiere"]))
            )

            classe = col2.selectbox(
                "Classe",
                classes,
                index=classes.index(str(eleve["Classe"]))
            )

            notes = {}
            colonnes = st.columns(2)

            for i, matiere in enumerate(infos["matieres"]):
                colonne = "Note - " + matiere["nom"]

                try:
                    valeur = float(eleve[colonne])
                except (ValueError, TypeError):
                    valeur = 0.0

                if pd.isna(valeur):
                    valeur = 0.0

                notes[matiere["nom"]] = colonnes[i % 2].number_input(
                    f"{matiere['nom']} /20",
                    min_value=0.0,
                    max_value=20.0,
                    value=max(0.0, min(20.0, valeur)),
                    step=0.5,
                    key="modif_" + matiere["nom"]
                )

            modifier = st.form_submit_button(
                "💾 ENREGISTRER LES MODIFICATIONS",
                use_container_width=True
            )

            if modifier:

                if not nom.strip() or not prenom.strip():
                    st.error("Nom et prénom obligatoires.")

                else:
                    noms = eleves["Nom"].fillna("").astype(str).str.strip().str.casefold()
                    prenoms = eleves["Prenom"].fillna("").astype(str).str.strip().str.casefold()

                    doublons = (
                        (noms == nom.strip().casefold())
                        &
                        (prenoms == prenom.strip().casefold())
                        &
                        (eleves["Filiere"].fillna("").astype(str) == filiere)
                        &
                        (eleves["Classe"].fillna("").astype(str) == classe)
                        &
                        (eleves["ID"] != choix)
                    )

                    if doublons.any():
                        st.error("Un autre étudiant possède déjà ces informations dans cette classe.")

                    else:
                        eleves.loc[position, "Nom"] = nom.strip()
                        eleves.loc[position, "Prenom"] = prenom.strip()
                        eleves.loc[position, "Filiere"] = filiere
                        eleves.loc[position, "Classe"] = classe

                        for matiere, note in notes.items():
                            eleves.loc[
                                position, "Note - " + matiere
                            ] = note

                        sauvegarder_eleves(eleves)

                        st.success("Modifications enregistrées.")
                        st.rerun()


# =====================================================
# SUPPRIMER UN ETUDIANT
# =====================================================

elif page == "🗑️ Supprimer un étudiant":

    st.title("🗑️ Supprimer un étudiant")

    if eleves.empty:
        st.warning("Aucun étudiant enregistré.")

    else:
        choix = st.selectbox(
            "Sélectionner l'étudiant",
            eleves["ID"].tolist(),
            format_func=lambda identifiant: nom_complet(
                eleves[eleves["ID"] == identifiant].iloc[0]
            )
        )

        position = eleves.index[eleves["ID"] == choix][0]
        eleve = eleves.loc[position]

        st.warning(f"Étudiant sélectionné : {nom_complet(eleve)}")

        confirmer = st.checkbox(
            "Je confirme la suppression définitive."
        )

        if st.button("🗑️ SUPPRIMER"):

            if confirmer:
                eleves = eleves[
                    eleves["ID"] != choix
                ].reset_index(drop=True)

                sauvegarder_eleves(eleves)

                st.success("Étudiant supprimé.")
                st.rerun()

            else:
                st.error("Veuillez confirmer la suppression.")


# =====================================================
# CLASSEMENTS
# =====================================================

elif page == "🏆 Classements":

    st.title("🏆 Classements académiques")

    if eleves.empty:
        st.info("Aucun étudiant disponible.")

    else:
        resultats = creer_resultats(eleves)

        st.subheader("🔎 Filtrer le classement")

        col1, col2 = st.columns(2)

        filieres_disponibles = [
            "Toutes les filières"
        ] + sorted(eleves["Filiere"].dropna().unique().tolist())

        classes_disponibles = [
            "Toutes les classes"
        ] + sorted(eleves["Classe"].dropna().unique().tolist())

        filiere = col1.selectbox(
            "Choisir une filière",
            filieres_disponibles
        )

        classe = col2.selectbox(
            "Choisir une classe",
            classes_disponibles
        )

        filtre = resultats.copy()

        if filiere != "Toutes les filières":
            filtre = filtre[filtre["Filiere"] == filiere]

        if classe != "Toutes les classes":
            filtre = filtre[filtre["Classe"] == classe]

        filtre = filtre.reset_index(drop=True)
        filtre["Rang"] = range(1, len(filtre) + 1)

        st.subheader("🥇 Classement")

        st.dataframe(
            filtre[
                ["Rang", "Nom", "Prenom", "Filiere",
                 "Classe", "Moyenne", "Décision"]
            ],
            use_container_width=True,
            hide_index=True
        )

        if not filtre.empty and filtre["Moyenne"].notna().any():
            premier = filtre.dropna(subset=["Moyenne"]).iloc[0]

            st.success(
                f"🏆 Premier : {premier['Nom']} "
                f"{premier['Prenom']} — "
                f"{premier['Moyenne']:.2f}/20"
            )

        st.download_button(
            "📥 Télécharger ce classement",
            data=filtre.to_csv(
                sep=";", index=False
            ).encode("utf-8-sig"),
            file_name="classement_academique.csv",
            mime="text/csv"
        )


# =====================================================
# STATISTIQUES ET GRAPHIQUES
# =====================================================

elif page == "📊 Statistiques et graphiques":

    st.title("📊 Statistiques et graphiques")

    st.markdown(
        "<p class='sous-titre'>Analyse détaillée des résultats scolaires.</p>",
        unsafe_allow_html=True
    )

    if eleves.empty:
        st.info("Ajoutez des étudiants pour obtenir des statistiques.")

    else:
        (
            resultats,
            valides,
            total,
            admis,
            remise,
            pct_remise
        ) = obtenir_statistiques(eleves)

        if valides.empty:
            st.info("Aucune moyenne calculable. Ajoutez des notes aux étudiants.")

        else:
            pct_admis = admis / total * 100
            moyenne_generale = valides["Moyenne"].mean()

            # INDICATEURS
            st.subheader("📌 Indicateurs principaux")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Moyenne générale", f"{moyenne_generale:.2f}/20")
            c2.metric("Étudiants évalués", total)
            c3.metric("Taux de réussite", f"{pct_admis:.1f}%")
            c4.metric("Remise à niveau", f"{pct_remise:.1f}%")

            st.divider()

            # SITUATION ACADEMIQUE
            st.subheader("🥧 Répartition des étudiants")

            afficher_repartition(valides)

            st.divider()

            # DISTRIBUTION DES MOYENNES
            st.subheader("📊 Répartition par tranche de moyenne")

            categories = [
                int((valides["Moyenne"] >= 16).sum()),
                int(((valides["Moyenne"] >= 14) & (valides["Moyenne"] < 16)).sum()),
                int(((valides["Moyenne"] >= 12) & (valides["Moyenne"] < 14)).sum()),
                int(((valides["Moyenne"] >= 10) & (valides["Moyenne"] < 12)).sum()),
                int((valides["Moyenne"] < 10).sum())
            ]

            labels = [
                "16 à 20",
                "14 à 15,99",
                "12 à 13,99",
                "10 à 11,99",
                "Moins de 10"
            ]

            couleurs = [
                "#123B66",
                "#2563EB",
                "#60A5FA",
                "#F59E0B",
                "#DC2626"
            ]

            fig, ax = plt.subplots(figsize=(9, 4))
            fig.patch.set_facecolor("white")

            barres = ax.bar(
                labels,
                categories,
                color=couleurs,
                width=0.62
            )

            ax.set_title(
                "Nombre d'étudiants par tranche de moyenne",
                color=BLEU_FONCE,
                fontsize=14,
                fontweight="bold",
                pad=15
            )

            ax.set_ylabel("Nombre d'étudiants", color=GRIS)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#CBD5E1")
            ax.spines["bottom"].set_color("#CBD5E1")
            ax.grid(axis="y", alpha=0.2)
            ax.set_axisbelow(True)

            for barre in barres:
                hauteur = barre.get_height()
                ax.text(
                    barre.get_x() + barre.get_width() / 2,
                    hauteur,
                    str(int(hauteur)),
                    ha="center",
                    va="bottom",
                    fontweight="bold",
                    color=BLEU_FONCE
                )

            plt.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

            st.divider()

            # MOYENNE PAR FILIERE
            st.subheader("🎓 Performance par filière")

            par_filiere = (
                valides.groupby("Filiere")["Moyenne"]
                .mean()
                .sort_values(ascending=False)
                .round(2)
            )

            if not par_filiere.empty:
                st.bar_chart(par_filiere, color=BLEU)

            st.divider()

            # MOYENNE PAR CLASSE
            st.subheader("📚 Performance par classe")

            par_classe = (
                valides.groupby("Classe")["Moyenne"]
                .mean()
                .sort_values(ascending=False)
                .round(2)
            )

            if not par_classe.empty:
                st.bar_chart(par_classe, color=VERT)

            st.divider()

            # LISTE DES ETUDIANTS A REMETTRE A NIVEAU
            st.subheader("⚠️ Étudiants nécessitant une remise à niveau")

            etudiants_remise = resultats[
                (resultats["Moyenne"].notna())
                & (resultats["Moyenne"] < 10)
            ].copy()

            if not etudiants_remise.empty:
                st.warning(
                    f"{len(etudiants_remise)} étudiant(s), "
                    f"soit {pct_remise:.1f}% des étudiants évalués, "
                    "ont une moyenne inférieure à 10/20."
                )

                st.dataframe(
                    etudiants_remise[
                        ["Nom", "Prenom", "Filiere", "Classe", "Moyenne"]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "📥 Télécharger la liste de remise à niveau",
                    data=etudiants_remise.to_csv(
                        sep=";", index=False
                    ).encode("utf-8-sig"),
                    file_name="etudiants_remise_a_niveau.csv",
                    mime="text/csv"
                )

            else:
                st.success(
                    "Tous les étudiants évalués ont une moyenne "
                    "supérieure ou égale à 10/20."
                )


# =====================================================
# AVIS DES UTILISATEURS
# =====================================================

elif page == "💬 Avis des utilisateurs":

    st.title("💬 Avis et suggestions")

    st.write("Votre opinion nous aide à améliorer le logiciel.")

    with st.form("formulaire_avis"):

        utilisateur = st.text_input("👤 Votre nom ou pseudonyme")

        note = st.slider(
            "⭐ Note attribuée à l'application",
            min_value=1,
            max_value=5,
            value=5
        )

        commentaire = st.text_area(
            "📝 Votre avis ou suggestion",
            placeholder="Écrivez votre commentaire ici..."
        )

        envoyer = st.form_submit_button(
            "📨 ENVOYER MON AVIS",
            use_container_width=True
        )

        if envoyer:

            if not commentaire.strip():
                st.error("Veuillez écrire un commentaire.")

            else:
                nouvel_avis = pd.DataFrame([{
                    "Date": pd.Timestamp.now().strftime("%d/%m/%Y %H:%M"),
                    "Utilisateur": utilisateur.strip() or "Anonyme",
                    "Note": note,
                    "Commentaire": commentaire.strip()
                }])

                avis = pd.concat(
                    [avis, nouvel_avis],
                    ignore_index=True
                )

                sauvegarder_avis(avis)

                st.success("Merci ! Votre avis a été enregistré.")
                st.rerun()

    st.divider()
    st.subheader("⭐ Avis enregistrés")

    if not avis.empty:

        moyenne_avis = pd.to_numeric(
            avis["Note"], errors="coerce"
        ).mean()

        c1, c2 = st.columns(2)

        c1.metric("Nombre d'avis", len(avis))
        c2.metric("Note moyenne", f"{moyenne_avis:.1f}/5")

        for _, ligne in avis.iloc[::-1].iterrows():

            with st.expander(
                f"⭐ {ligne['Note']}/5 — {ligne['Utilisateur']}"
            ):
                st.caption(ligne["Date"])
                st.write(ligne["Commentaire"])

    else:
        st.info("Aucun avis pour le moment.")


# =====================================================
# PARAMETRES DE L'ETABLISSEMENT
# =====================================================

elif page == "🏫 Paramètres":

    st.title("🏫 Paramètres de l'établissement")

    st.subheader("Informations générales")

    with st.form("parametres_etablissement"):

        etablissement = st.text_input(
            "Nom de l'établissement",
            value=infos["etablissement"]
        )

        annee = st.text_input(
            "Année académique",
            value=infos["annee"]
        )

        enregistrer = st.form_submit_button("💾 ENREGISTRER")

        if enregistrer:
            infos["etablissement"] = etablissement.strip()
            infos["annee"] = annee.strip()

            sauvegarder_infos(infos)

            st.success("Paramètres enregistrés.")
            st.rerun()

    st.divider()

    # FILIERES
    st.subheader("🎓 Gestion des filières")

    with st.form("ajouter_filiere"):

        nouvelle_filiere = st.text_input("Nom de la nouvelle filière")
        ajouter = st.form_submit_button("➕ AJOUTER")

        if ajouter:

            if not nouvelle_filiere.strip():
                st.error("Saisissez le nom de la filière.")

            elif nouvelle_filiere.strip().casefold() in [
                f.casefold() for f in infos["filieres"]
            ]:
                st.error("Cette filière existe déjà.")

            else:
                infos["filieres"].append(nouvelle_filiere.strip())
                sauvegarder_infos(infos)
                st.success("Filière ajoutée.")
                st.rerun()

    for i, filiere in enumerate(infos["filieres"]):

        c1, c2 = st.columns([4, 1])
        c1.write("🎓 " + filiere)

        if c2.button("🗑️", key=f"del_filiere_{i}"):

            utilisee = (
                eleves["Filiere"].astype(str) == filiere
            ).any()

            if utilisee:
                st.error(
                    "Impossible : des étudiants sont encore inscrits "
                    "dans cette filière."
                )
            else:
                infos["filieres"].remove(filiere)
                sauvegarder_infos(infos)
                st.rerun()

    st.divider()

    # CLASSES
    st.subheader("📚 Gestion des classes")

    with st.form("ajouter_classe"):

        nouvelle_classe = st.text_input("Nom de la nouvelle classe")
        ajouter = st.form_submit_button("➕ AJOUTER LA CLASSE")

        if ajouter:

            if not nouvelle_classe.strip():
                st.error("Saisissez le nom de la classe.")

            elif nouvelle_classe.strip().casefold() in [
                c.casefold() for c in infos["classes"]
            ]:
                st.error("Cette classe existe déjà.")

            else:
                infos["classes"].append(nouvelle_classe.strip())
                sauvegarder_infos(infos)
                st.success("Classe ajoutée.")
                st.rerun()

    for i, classe in enumerate(infos["classes"]):

        c1, c2 = st.columns([4, 1])
        c1.write("📚 " + classe)

        if c2.button("🗑️", key=f"del_classe_{i}"):

            utilisee = (
                eleves["Classe"].astype(str) == classe
            ).any()

            if utilisee:
                st.error(
                    "Impossible : des étudiants sont encore "
                    "inscrits dans cette classe."
                )
            else:
                infos["classes"].remove(classe)
                sauvegarder_infos(infos)
                st.rerun()

    st.divider()

    # MATIERES
    st.subheader("📖 Gestion des matières")

    with st.form("ajouter_matiere"):

        nom_matiere = st.text_input("Nom de la matière")

        coefficient = st.number_input(
            "Coefficient",
            min_value=1,
            max_value=20,
            value=1
        )

        ajouter = st.form_submit_button("➕ AJOUTER LA MATIÈRE")

        if ajouter:

            if not nom_matiere.strip():
                st.error("Saisissez le nom de la matière.")

            elif any(
                m["nom"].casefold() == nom_matiere.strip().casefold()
                for m in infos["matieres"]
            ):
                st.error("Cette matière existe déjà.")

            else:
                infos["matieres"].append({
                    "nom": nom_matiere.strip(),
                    "coefficient": coefficient
                })

                sauvegarder_infos(infos)
                st.success("Matière ajoutée.")
                st.rerun()

    for i, matiere in enumerate(infos["matieres"]):

        c1, c2, c3 = st.columns([3, 1, 1])

        c1.write("📘 " + matiere["nom"])
        c2.write("Coef. " + str(matiere["coefficient"]))

        if c3.button("🗑️", key=f"del_matiere_{i}"):
            st.session_state["matiere_a_supprimer"] = matiere["nom"]

    if "matiere_a_supprimer" in st.session_state:

        nom_a_supprimer = st.session_state["matiere_a_supprimer"]

        st.warning(
            f"Supprimer la matière {nom_a_supprimer} ? "
            "Ses notes ne seront plus prises en compte dans les moyennes."
        )

        c1, c2 = st.columns(2)

        if c1.button("Oui, supprimer la matière"):

            infos["matieres"] = [
                m for m in infos["matieres"]
                if m["nom"] != nom_a_supprimer
            ]

            sauvegarder_infos(infos)

            del st.session_state["matiere_a_supprimer"]
            st.rerun()

        if c2.button("Annuler"):
            del st.session_state["matiere_a_supprimer"]
            st.rerun()


# =====================================================
# PIED DE PAGE
# =====================================================

st.markdown("""
<div class="pied-page">
    Gestion académique • Suivi des étudiants et des performances
</div>
""", unsafe_allow_html=True)