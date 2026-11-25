
import streamlit as st
import pandas as pd
import plotly.express as px
import unicodedata

# =====================================================
# 1. PRESENTATION
# =====================================================

st.title("🌱 Assistant de financement climatique")

st.write(
    "Identifiez les secteurs les plus financés "
    "et les bailleurs historiquement actifs "
    "à partir des données OCDE."
)

# =====================================================
# 2. CHARGEMENT DES DONNEES
# =====================================================

if "donnees_filtrees" not in st.session_state:
    st.error("Les données ne sont pas disponibles.")
    st.stop()

donnees = st.session_state["donnees_filtrees"].copy()

montant_col = "Adaptation2024_Commitment_USD"

colonnes = [
    "Recipient Name",
    "Provider Name",
    "Sector Name",
    montant_col
]

manquantes = set(colonnes) - set(donnees.columns)

if manquantes:
    st.error(f"Colonnes manquantes : {sorted(manquantes)}")
    st.stop()

# =====================================================
# 3. FONCTION DE NORMALISATION
# =====================================================

def normaliser(texte):

    texte = unicodedata.normalize(
        "NFKD", str(texte)
    )

    return "".join(
        caractere
        for caractere in texte
        if not unicodedata.combining(caractere)
    ).lower().strip()

# =====================================================
# 4. DESCRIPTION DU PROJET
# =====================================================

st.header("1. Décrire votre projet")

pays_disponibles = sorted(
    donnees["Recipient Name"].dropna().unique().tolist()
)

if not pays_disponibles:
    st.warning("Aucun pays disponible.")
    st.stop()

index_benin = next(
    (
        i for i, p in enumerate(pays_disponibles)
        if normaliser(p) == "benin"
    ),
    0
)

pays = st.selectbox(
    "Pays d'intervention",
    pays_disponibles,
    index=index_benin
)

description = st.text_area(
    "Description de votre projet",
    value=(
        "Notre ONG souhaite développer une agriculture "
        "résiliente au changement climatique grâce "
        "à l'irrigation, à la gestion durable de l'eau "
        "et à l'amélioration des pratiques agricoles."
    ),
    height=130
)

st.caption(
    "Cette version utilise la description pour suggérer "
    "des secteurs par mots-clés. Elle ne réalise pas "
    "encore d'analyse sémantique par IA générative."
)

# =====================================================
# 5. PREPARER LES DONNEES DU PAYS
# =====================================================

df = donnees[
    donnees["Recipient Name"] == pays
].copy()

df[montant_col] = pd.to_numeric(
    df[montant_col],
    errors="coerce"
)

df = df.dropna(
    subset=["Provider Name", "Sector Name", montant_col]
)

df = df[df[montant_col] > 0].copy()

if df.empty:
    st.warning(
        "Aucun engagement positif d'adaptation "
        "pour le pays et les filtres sélectionnés."
    )
    st.stop()

# Conversion : milliers USD vers millions USD
df["Montant_M_USD"] = df[montant_col] / 1000

# =====================================================
# 6. IDENTIFIER LES SECTEURS PERTINENTS
# =====================================================

st.header("2. Sélectionner les secteurs pertinents")

# Correspondances indicatives à valider
mots_agriculture = [
    "agric", "crop", "livestock", "rural",
    "irrig", "water", "forest", "agro",
    "eau", "foret", "elevage"
]

secteurs_disponibles = sorted(
    df["Sector Name"].dropna().unique().tolist()
)

# Pré-sélection indicative pour un projet agricole
suggestions = [
    secteur
    for secteur in secteurs_disponibles
    if any(
        mot in normaliser(secteur)
        for mot in mots_agriculture
    )
]

secteurs_choisis = st.multiselect(
    "Secteurs à prendre en compte",
    options=secteurs_disponibles,
    default=suggestions
)

if not secteurs_choisis:
    st.info(
        "Sélectionnez au moins un secteur "
        "pour obtenir une recommandation."
    )
    st.stop()

# =====================================================
# 7. CLASSEMENT DES SECTEURS
# =====================================================

analyse = df[
    df["Sector Name"].isin(secteurs_choisis)
].copy()

secteurs = (
    analyse.groupby("Sector Name", as_index=False)
    .agg(
        Montant_M_USD=("Montant_M_USD", "sum"),
        Nombre_observations=("Montant_M_USD", "size"),
        Nombre_bailleurs=("Provider Name", "nunique")
    )
    .sort_values("Montant_M_USD", ascending=False)
)

if secteurs.empty:
    st.warning("Aucun financement pour cette sélection.")
    st.stop()

secteur_recommande = secteurs.iloc[0]["Sector Name"]

st.subheader("Classement des secteurs")

fig = px.bar(
    secteurs,
    x="Montant_M_USD",
    y="Sector Name",
    orientation="h",
    color="Nombre_bailleurs",
    title="Financement historique de l'adaptation par secteur",
    labels={
        "Montant_M_USD": "Millions USD constants de 2024",
        "Sector Name": "Secteur",
        "Nombre_bailleurs": "Nombre de bailleurs"
    }
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    secteurs,
    hide_index=True,
    use_container_width=True
)

# =====================================================
# 8. IDENTIFIER LES TROIS PRINCIPAUX BAILLEURS
# =====================================================

st.header("3. Trois bailleurs potentiels")

# Les bailleurs sont classés dans le secteur retenu
selection_bailleurs = analyse[
    analyse["Sector Name"] == secteur_recommande
].copy()

bailleurs = (
    selection_bailleurs.groupby(
        "Provider Name",
        as_index=False
    )
    .agg(
        Montant_M_USD=("Montant_M_USD", "sum"),
        Nombre_observations=("Montant_M_USD", "size")
    )
    .sort_values("Montant_M_USD", ascending=False)
    .head(3)
)

for rang, (_, ligne) in enumerate(
    bailleurs.iterrows(), start=1
):

    with st.container(border=True):

        st.subheader(
            f"{rang}. {ligne['Provider Name']}"
        )

        st.metric(
            "Engagements historiques",
            f"{ligne['Montant_M_USD']:,.2f} M USD"
        )

        st.write(
            "Nombre d'observations :",
            ligne["Nombre_observations"]
        )

# =====================================================
# 9. RECOMMANDATION AUTOMATIQUE
# =====================================================

st.header("4. Recommandation pour votre ONG")

montant_secteur = float(
    secteurs.iloc[0]["Montant_M_USD"]
)

nombre_bailleurs = int(
    secteurs.iloc[0]["Nombre_bailleurs"]
)

noms_bailleurs = bailleurs["Provider Name"].tolist()

liste_bailleurs = "\n".join(
    f"- {nom}" for nom in noms_bailleurs
)

recommandation = f"""
## Recommandation fondée sur les données OCDE

**Pays :** {pays}

**Projet :** {description}

**Secteur présentant les engagements les plus élevés
parmi les secteurs sélectionnés :**
{secteur_recommande}

Ce secteur représente **{montant_secteur:,.2f} millions
d'USD constants de 2024** d'engagements historiques
d'adaptation dans la sélection étudiée.

Il est associé à **{nombre_bailleurs} bailleur(s)**.

### Trois bailleurs à examiner

{liste_bailleurs}

### Interprétation

Ces bailleurs ont historiquement financé des activités
associées à ce secteur et à ce pays dans les données
disponibles.

L'ONG devrait ensuite vérifier :
- l'existence d'appels actuellement ouverts ;
- les critères d'éligibilité des ONG béninoises ;
- les domaines et activités effectivement financés ;
- les montants accessibles et les conditions de candidature.

**Limite :** les engagements OCDE ne permettent pas
de calculer la probabilité d'acceptation d'une demande
de subvention ni de garantir un financement direct.
"""

st.markdown(recommandation)

# =====================================================
# 10. TELECHARGEMENT
# =====================================================

st.download_button(
    "📥 Télécharger la recommandation",
    data=recommandation.encode("utf-8"),
    file_name="recommandation_CFI_AO.md",
    mime="text/markdown"
)