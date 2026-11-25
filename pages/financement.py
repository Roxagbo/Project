
import streamlit as st
import pandas as pd
import plotly.express as px

from data_utils import charger_donnees

st.title("📊 Financements climatiques")

# Récupérer les données filtrées
donnees = st.session_state["donnees_filtrees"]

if donnees.empty:
    st.warning("Aucune donnée pour les filtres choisis.")
    st.stop()

st.success("Base chargée avec succès !")

# Colonnes financières
col_adap = "Adaptation2024_Commitment_USD"
col_mitig = "Mitigation2024_Commitment_USD"
col_overlap = "Overlap2024_Commitment_USD"

# Convertir les milliers USD en USD
donnees = donnees.copy()

donnees["Adaptation_USD"] = donnees[col_adap] * 1000
donnees["Mitigation_USD"] = donnees[col_mitig] * 1000

donnees["Total_Calcule"] = (
    donnees["Adaptation2024_Commitment_USD"].fillna(0)
    + donnees["Mitigation2024_Commitment_USD"].fillna(0)
    - donnees["Overlap2024_Commitment_USD"].fillna(0)
)

donnees["Total_OCDE"] = donnees[
    "Climate2024_Commitment_USD"
]

# Comparaison des montants
comparaison = donnees[
    ["Total_Calcule", "Total_OCDE"]
].copy()

st.subheader("Vérification des montants climatiques")
st.dataframe(comparaison.head(10))

# 7. Indicateurs
st.subheader("Indicateurs clés")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
        "Adaptation (USD 2024)",
        f"{donnees[col_adap].sum():,.0f}"
    )

c2.metric(
        "Atténuation (USD 2024)",
        f"{donnees[col_mitig].sum():,.0f}"
    )

c3.metric(
        "Total climatique (USD 2024)",
        f"{donnees['Climate2024_Commitment_USD'].sum():,.0f}"
    )

c4.metric(
        "Pays bénéficiaires",
        donnees["Recipient Name"].nunique()
    )

c5.metric(
        "Bailleurs",
        donnees["Provider Name"].nunique()
    )

    #8. Évolution temporelle financement climatique à l'adaptation
st.subheader("Évolution des financements")

evolution = (
    donnees.groupby("Year", as_index=False)
    [["Adaptation_USD", "Mitigation_USD"]]
    .sum()
)

fig1 = px.line(
        evolution,
        x="Year",
        y=["Adaptation_USD", "Mitigation_USD"],
        markers=True,
        title="Évolution des financements climatiques",
        labels={
            "Year": "Année",
            "value": "Montant (USD constants 2024)",
            "variable": "Type de financement"
        }
    )

st.plotly_chart(fig1, use_container_width=True)

    #9. Répartition sectorielle
st.subheader("Répartition par secteur")

secteurs = (
    donnees.groupby("Sector Name", as_index=False)
    [["Adaptation_USD", "Mitigation_USD"]]
    .sum()
)
    
fig2 = px.bar(
        secteurs,
        x="Sector Name",
        y=["Adaptation_USD", "Mitigation_USD"],
        barmode="group",
        title="Financements par secteur"
    )

st.plotly_chart(fig2, use_container_width=True)