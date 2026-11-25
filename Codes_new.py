
import streamlit as st

# Configuration générale
st.set_page_config(
    page_title="Climate Finance Intelligence",
    page_icon="🌍",
    layout="wide"
)

# Définition des pages
pages = {
    "Présentation": [
        st.Page(
            "pages/accueil.py",
            title="Accueil",
            icon="🏠"
        )
    ],
    "Tableaux de bord": [
        st.Page(
            "pages/bailleurs.py",
            title="Bailleurs de fonds",
            icon="🏦"
        ),
        st.Page(
            "pages/financement.py",
            title="Financements climatiques",
            icon="📊"
        ),
        st.Page(
            "pages/reseaux.py",
            title="Analyse de réseaux",
            icon="🕸️"
        ),        
        st.Page(
            "pages/conseil_financement.py",
            title="Aide au financement",
            icon="🌱"
        ),
        st.Page(
            "pages/recommandations.py",
            title="Recommandations",
            icon="💡"
        ),
        st.Page(
            "pages/assistant_ia.py",
            title="Assistant IA",
            icon="🤖"
        ),
    ],
    
    "Travaux antérieurs": [
        st.Page(
            "pages/analyses_R.py",
            title="Analyses R - 2e année",
            icon="📚"
        )
    ]
}

# Affichage du menu
navigation = st.navigation(pages)

from data_utils import charger_donnees, filtrer_donnees

Aof = charger_donnees()

st.success("Base de données chargée avec succès !")

with st.expander("Aperçu de la base"):
    st.dataframe(Aof.head(10))
    st.write("Nombre d'observations :", Aof.shape[0])
    st.write("Variables disponibles :", Aof.columns.tolist())

# Filtres communs
st.sidebar.header("Filtres")

def filtre_multiple(nom, colonne):
    valeurs = sorted(Aof[colonne].dropna().unique().tolist())

    return st.sidebar.multiselect(
        nom,
        valeurs,
        default=valeurs
    )

Pays = filtre_multiple(
    "Pays bénéficiaires",
    "Recipient Name"
)

Secteur = filtre_multiple(
    "Secteurs",
    "Sector Name"
)

Adaptation = filtre_multiple(
    "Objectif adaptation",
    "Adaptation_Objective"
)

Mitigation = filtre_multiple(
    "Objectif atténuation",
    "Mitigation_Objective"
)

Climat = filtre_multiple(
    "Objectif climatique",
    "Climate_Objective"
)

annee_min = int(Aof["Year"].min())
annee_max = int(Aof["Year"].max())

if annee_min < annee_max:
    periode = st.sidebar.slider(
        "Période",
        min_value=annee_min,
        max_value=annee_max,
        value=(annee_min, annee_max)
    )
else:
    periode = (annee_min, annee_max)

# Appliquer les filtres
donnees = filtrer_donnees(
    Aof,
    Pays,
    Secteur,
    Adaptation,
    Mitigation,
    Climat,
    periode
)

# Partager les données entre les pages
st.session_state["donnees_filtrees"] = donnees

# Exécuter la page sélectionnée
navigation.run()