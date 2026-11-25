
import streamlit as st
import pandas as pd
from pathlib import Path
import streamlit.components.v1 as components

# ============================================
# 1. CONFIGURATION
# ============================================

st.title("📚 Analyses réalisées avec R — 2e année")

st.markdown("""
Cette page présente les analyses réalisées avec
le logiciel R durant la deuxième année du projet.

Elles constituent la base statistique des travaux
développés dans Climate Finance Intelligence (CFI-AO).
""")

# Dossier contenant les résultats R
DOSSIER_R = (
    Path(__file__).resolve().parent.parent
    / "resultats_R"
)

if not DOSSIER_R.exists():
    st.error("Le dossier resultats_R est introuvable.")
    st.stop()

# ============================================
# 2. ONGLETS
# ============================================

tab1, tab2, tab3 = st.tabs([
    "📈 Graphiques R",
    "📊 Tableaux R",
    "📄 Synthèse des analyses"
])

# ============================================
# ONGLET 1 : GRAPHIQUES R
# ============================================

with tab1:

    st.header("Visualisations réalisées avec R")

    st.write(
        "Cette section présente les graphiques "
        "statiques et les animations produits avec R."
    )

    # Rechercher PNG, GIF et HTML
    graphiques = sorted([
        fichier
        for fichier in DOSSIER_R.iterdir()
        if fichier.is_file()
        and fichier.suffix.lower() in [
            ".png", ".gif", ".html"
        ]
    ])

    if not graphiques:
        st.info(
            "Aucun graphique disponible dans resultats_R."
        )

    # Sélection du graphique à afficher
    if graphiques:

        choix = st.selectbox(
            "Choisir un graphique",
            options=graphiques,
            format_func=lambda fichier:
                fichier.stem.replace("_", " ").capitalize()
        )

        extension = choix.suffix.lower()

        st.subheader(
            choix.stem.replace("_", " ").capitalize()
        )

        # ------------------------------------
        # Images PNG et GIF
        # ------------------------------------

        if extension in [".png", ".gif"]:

            st.image(
                str(choix),
                use_container_width=True
            )

        # ------------------------------------
        # Graphiques HTML interactifs
        # ------------------------------------

        elif extension == ".html":

            try:
                html = choix.read_text(
                    encoding="utf-8"
                )

                components.html(
                    html,
                    height=650,
                    scrolling=True
                )

            except UnicodeDecodeError:

                st.error(
                    "Ce fichier HTML n'est pas "
                    "encodé en UTF-8."
                )

        # ------------------------------------
        # Télécharger le graphique
        # ------------------------------------

        mime_types = {
            ".png": "image/png",
            ".gif": "image/gif",
            ".html": "text/html"
        }

        st.download_button(
            label="📥 Télécharger ce graphique",
            data=choix.read_bytes(),
            file_name=choix.name,
            mime=mime_types[extension],
            key=f"download_{choix.name}"
        )

    st.caption(
        "Source : analyses réalisées avec R "
        "dans le cadre du projet de deuxième année."
    )

# ============================================
# ONGLET 2 : TABLEAUX R
# ============================================

with tab2:

    st.header("Résultats statistiques")

    fichiers_csv = sorted([
        fichier
        for fichier in DOSSIER_R.iterdir()
        if fichier.is_file()
        and fichier.suffix.lower() == ".csv"
    ])

    if not fichiers_csv:
        st.info("Aucun tableau CSV disponible.")

    else:

        choix_csv = st.selectbox(
            "Choisir un tableau",
            options=fichiers_csv,
            format_func=lambda fichier:
                fichier.stem.replace("_", " ").capitalize()
        )

        try:

            tableau = pd.read_csv(
                choix_csv,
                encoding="utf-8-sig"
            )

            st.dataframe(
                tableau,
                use_container_width=True
            )

            st.write(
                "Nombre de lignes :",
                tableau.shape[0]
            )

            st.write(
                "Nombre de colonnes :",
                tableau.shape[1]
            )

            st.download_button(
                label="📥 Télécharger le tableau",
                data=choix_csv.read_bytes(),
                file_name=choix_csv.name,
                mime="text/csv"
            )

        except Exception as e:

            st.error(
                f"Erreur de lecture : {e}"
            )

# ============================================
# ONGLET 3 : SYNTHESE
# ============================================

with tab3:

    st.header("Synthèse des travaux de deuxième année")

    st.markdown("""
    ### Objectif général

    Analyser les financements climatiques
    en Afrique de l'Ouest à partir des données OCDE.

    ### Dimensions étudiées

    - Évolution temporelle des financements.
    - Répartition par pays bénéficiaire.
    - Identification des bailleurs de fonds.
    - Répartition des financements par secteur.
    - Financements d'adaptation et d'atténuation.

    ### Prolongements en troisième année

    La plateforme Climate Finance Intelligence
    permet désormais :

    - D'explorer les données avec Streamlit.
    - De créer des tableaux de bord interactifs.
    - De visualiser les réseaux de financement.
    - De calculer les mesures de centralité.
    - De comparer les bailleurs et les bénéficiaires.
    """)

    st.info(
        "Ces résultats proviennent des travaux "
        "réalisés avec R en deuxième année."
    )