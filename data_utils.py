
import pandas as pd
import streamlit as st
from pathlib import Path


# =====================================================
# 1. CHEMIN DU FICHIER EXCEL
# =====================================================

CHEMIN = (
    Path(__file__).resolve().parent
    / "Aof_Rox_2024.xlsx"
)


# =====================================================
# 2. CHARGEMENT ET PREPARATION DES DONNEES
# =====================================================

@st.cache_data
def charger_donnees():

    # Vérifier l'existence du fichier
    if not CHEMIN.exists():
        st.error("Fichier Excel introuvable !")
        st.stop()

    # Charger le fichier Excel
    Aof = pd.read_excel(
        CHEMIN,
        sheet_name="All"
    )

    # Nettoyer les noms de colonnes
    Aof.columns = Aof.columns.astype(str).str.strip()

    # Renommer les colonnes OCDE
    Aof = Aof.rename(columns={
        "Climate objective (applies to Rio-marked data only) or climate component": "Climate_Objective",
        "Adaptation objective (applies to Rio-marked data only)": "Adaptation_Objective",
        "Mitigation objective (applies to Rio-marked data only)": "Mitigation_Objective",
        "Adaptation-related development finance (includes overlap) - Commitment - 2024 USD thousand": "Adaptation2024_Commitment_USD",
        "Mitigation-related development finance (includes overlap) - Commitment - 2024 USD thousand": "Mitigation2024_Commitment_USD",
        "Overlap - Commitment - 2024 USD thousand": "Overlap2024_Commitment_USD",
        "Climate-related development finance - Commitment - 2024 USD thousand": "Climate2024_Commitment_USD"
    })

    # Vérifier les colonnes indispensables
    required = {
        "Year",
        "Provider Name",
        "Sector Name",
        "Provider Type",
        "Recipient Name",
        "Recipient Region",
        "Adaptation_Objective",
        "Mitigation_Objective",
        "Climate_Objective",
        "Adaptation2024_Commitment_USD",
        "Mitigation2024_Commitment_USD",
        "Overlap2024_Commitment_USD",
        "Financial Instrument",
        "Long Description",
        "Environment",
        "Biodiversity",
        "Desertification",
        "Gender"
    }

    missing = required - set(Aof.columns)

    if missing:
        st.error(
            f"Colonnes manquantes : {sorted(missing)}"
        )
        st.stop()

    # Convertir les années
    Aof["Year"] = pd.to_numeric(
        Aof["Year"],
        errors="coerce"
    )

    # Supprimer les observations sans année
    Aof = Aof.dropna(subset=["Year"]).copy()

    if Aof.empty:
        st.warning("Aucune observation valide.")
        st.stop()

    Aof["Year"] = Aof["Year"].astype(int)

    # Convertir les montants financiers
    colonnes_montants = [
        "Adaptation2024_Commitment_USD",
        "Mitigation2024_Commitment_USD",
        "Overlap2024_Commitment_USD",
        "Climate2024_Commitment_USD"
    ]

    for col in colonnes_montants:
        Aof[col] = pd.to_numeric(
            Aof[col],
            errors="coerce"
        )

    # Nettoyer les variables catégorielles
    colonnes_categories = [
        "Recipient Name",
        "Sector Name",
        "Provider Name",
        "Adaptation_Objective",
        "Mitigation_Objective",
        "Climate_Objective"
    ]

    for col in colonnes_categories:
        Aof[col] = (
            Aof[col]
            .fillna("Non renseigné")
            .astype(str)
            .str.strip()
        )

    # Retourner les données préparées
    return Aof


# =====================================================
# 3. FONCTION DE FILTRAGE
# =====================================================

def filtrer_donnees(
    Aof,
    pays,
    secteurs,
    adaptation,
    mitigation,
    climat,
    periode
):

    donnees = Aof[
        Aof["Recipient Name"].isin(pays)
        & Aof["Sector Name"].isin(secteurs)
        & Aof["Adaptation_Objective"].isin(adaptation)
        & Aof["Mitigation_Objective"].isin(mitigation)
        & Aof["Climate_Objective"].isin(climat)
        & Aof["Year"].between(
            periode[0],
            periode[1]
        )
    ].copy()

    return donnees
