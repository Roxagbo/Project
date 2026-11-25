
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("🏦 Analyse des bailleurs")

# Récupérer les données filtrées depuis Codes_new.py

donnees = st.session_state["donnees_filtrees"]

if donnees.empty:
    st.warning("Aucune donnée pour les filtres sélectionnés.")
    st.stop()

st.info(
    "Les graphiques des bailleurs "
    "seront intégrés ici."
)

    #10. Principaux bailleurs
st.subheader("Principaux bailleurs de fonds")

col_adap = "Adaptation2024_Commitment_USD"
# Classer les bailleurs
bailleurs = (
    donnees.groupby(
        "Provider Name",
        as_index=False
    )[col_adap]
    .sum()
    .sort_values(col_adap, ascending=False)
    .head(10)
)

# Graphique
fig1 = px.bar(
    bailleurs,
    x=col_adap,
    y="Provider Name",
    orientation="h",
    title="Top 10 des bailleurs - Adaptation"
)

st.plotly_chart(fig1, use_container_width=True)

# Tableau
st.dataframe(bailleurs)

#Mitigation
col_mitig = "Mitigation2024_Commitment_USD"
# Classer les bailleurs

bailleurs = (
    donnees.groupby(
        "Provider Name",
        as_index=False
    )[col_mitig]
    .sum()
    .sort_values(col_mitig, ascending=False)
    .head(10)
)

# Graphique
fig2 = px.bar(
    bailleurs,
    x=col_mitig,
    y="Provider Name",
    orientation="h",
    title="Top 10 des bailleurs - Atténuation"
)

st.plotly_chart(fig2, use_container_width=True)

# Tableau
st.dataframe(bailleurs, use_container_width=True)

    # 11. Aperçu de la base
st.subheader("Données utilisées")

st.write("Dimensions :", donnees.shape)
st.dataframe(donnees.head(20))