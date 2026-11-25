
import streamlit as st
import pandas as pd
import plotly.express as px
import unicodedata

st.title("🌱 Aide à la recherche de financement")

st.write(
    "Identifier les secteurs et les bailleurs "
    "les plus pertinents pour un projet "
    "d'adaptation climatique au Bénin."
)

# 1. Charger les données filtrées
Aof = st.session_state["donnees_filtrees"].copy()

# 2. Vérifier les colonnes nécessaires
montant = "Adaptation2024_Commitment_USD"

colonnes = [
    "Recipient Name",
    "Sector Name",
    "Provider Name",
    montant
]

manquantes = set(colonnes) - set(Aof.columns)

if manquantes:
    st.error(f"Colonnes manquantes : {sorted(manquantes)}")
    st.stop()

# 3. Identifier le Bénin
def normaliser(texte):
    texte = unicodedata.normalize(
        "NFKD", str(texte)
    )
    return "".join(
        c for c in texte
        if not unicodedata.combining(c)
    ).lower().strip()

donnees = Aof[
    Aof["Recipient Name"]
    .apply(normaliser)
    .eq("benin")
].copy()

if donnees.empty:
    st.warning(
        "Aucune observation pour le Bénin. "
        "Vérifiez également les filtres généraux."
    )
    st.stop()

# 4. Préparer les montants d'adaptation
donnees[montant] = pd.to_numeric(
    donnees[montant],
    errors="coerce"
)

donnees = donnees[
    donnees[montant].notna()
    & (donnees[montant] > 0)
].copy()

if donnees.empty:
    st.warning(
        "Aucun engagement positif d'adaptation "
        "disponible pour cette sélection."
    )
    st.stop()

# 5. Agrégation par secteur
secteurs = (
    donnees.groupby("Sector Name", as_index=False)
    .agg(
        Engagements=(montant, "sum"),
        Observations=(montant, "size"),
        Bailleurs=("Provider Name", "nunique")
    )
)

# Conversion de milliers USD en millions USD
secteurs["Montant_M_USD"] = (
    secteurs["Engagements"] / 1000
)

secteurs = secteurs.sort_values(
    "Montant_M_USD",
    ascending=False
)

st.subheader("1. Secteurs financés au Bénin")

fig = px.bar(
    secteurs.head(15),
    x="Montant_M_USD",
    y="Sector Name",
    orientation="h",
    color="Bailleurs",
    hover_data=["Observations"],
    title="Engagements d'adaptation par secteur",
    labels={
        "Montant_M_USD": "Millions USD constants de 2024",
        "Sector Name": "Secteur",
        "Bailleurs": "Nombre de bailleurs"
    }
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    secteurs[
        ["Sector Name", "Montant_M_USD",
        "Observations", "Bailleurs"]
    ],
    use_container_width=True,
    hide_index=True
)

# 6. Identifier les secteurs liés au projet
st.subheader("2. Secteurs pertinents pour l'ONG")

mots_cles = [
    "agric",
    "water",
    "irrig",
    "rural",
    "forestry",
    "forest",
    "environment",
    "crop",
    "livestock",
    "eau",
    "foret",
    "elevage"
]

secteurs_pertinents = [
    s for s in secteurs["Sector Name"]
    if any(
        mot in normaliser(s)
        for mot in mots_cles
    )
]

choix_secteurs = st.multiselect(
    "Sélectionner les secteurs compatibles "
    "avec le projet de l'ONG",
    options=secteurs["Sector Name"].tolist(),
    default=secteurs_pertinents
)

selection = donnees[
    donnees["Sector Name"].isin(choix_secteurs)
].copy()

if selection.empty:
    st.info(
        "Sélectionnez au moins un secteur "
        "ayant des observations financières."
    )
    st.stop()

# 7. Identifier les bailleurs
st.subheader("3. Principaux bailleurs concernés")

bailleurs = (
    selection.groupby("Provider Name", as_index=False)
    .agg(
        Engagements=(montant, "sum"),
        Observations=(montant, "size"),
        Secteurs=("Sector Name", "nunique")
    )
)

bailleurs["Montant_M_USD"] = (
    bailleurs["Engagements"] / 1000
)

bailleurs = bailleurs.sort_values(
    "Montant_M_USD",
    ascending=False
)

st.dataframe(
    bailleurs[
        ["Provider Name", "Montant_M_USD",
        "Observations", "Secteurs"]
    ],
    use_container_width=True,
    hide_index=True
)

# 8. Synthèse descriptive
st.subheader("4. Synthèse pour l'ONG")

classement_pertinent = secteurs[
    secteurs["Sector Name"].isin(choix_secteurs)
].sort_values(
    "Montant_M_USD",
    ascending=False
)

premier_secteur = classement_pertinent.iloc[0]
premier_bailleur = bailleurs.iloc[0]

st.success(
    f"Parmi les secteurs sélectionnés, "
    f"« {premier_secteur['Sector Name']} » "
    f"présente le montant historique "
    f"d'engagements d'adaptation le plus élevé "
    f"({premier_secteur['Montant_M_USD']:,.2f} "
    f"millions USD constants de 2024). "
    f"Le bailleur ayant engagé le plus de fonds "
    f"sur cette sélection est "
    f"« {premier_bailleur['Provider Name']} »."
)

st.caption(
    "Cette analyse décrit les engagements "
    "historiques et ne constitue pas une "
    "probabilité d'obtention de financement. "
    "Une observation OCDE ne correspond pas "
    "nécessairement à une candidature ou à "
    "un projet distinct."
)