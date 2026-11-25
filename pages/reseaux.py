import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px

# =====================================================
# 1. PAGE TITLE
# =====================================================

st.title("🕸️ Réseau des financements climatiques")

st.markdown("""
Explorez les relations entre :
- Les bailleurs de fonds
- Les pays bénéficiaires
- Les objectifs climatiques
- Les secteurs financés

L'épaisseur des liens représente les engagements financiers.
""")

# =====================================================
# 2. LOAD FILTERED DATA
# =====================================================

if "donnees_filtrees" not in st.session_state:
    st.error("Données filtrées indisponibles.")
    st.stop()

donnees = st.session_state["donnees_filtrees"].copy()

amount_col = "Climate2024_Commitment_USD"

columns = [
    "Provider Name",
    "Recipient Name",
    "Climate_Objective",
    "Sector Name",
    amount_col
]

missing = set(columns) - set(donnees.columns)

if missing:
    st.error(f"Colonnes manquantes : {sorted(missing)}")
    st.stop()

donnees = donnees[columns].copy()

# Convert financial amounts
donnees[amount_col] = pd.to_numeric(
    donnees[amount_col],
    errors="coerce"
)

# Keep positive commitments only
donnees = donnees.dropna(subset=[amount_col])
donnees = donnees[donnees[amount_col] > 0].copy()

if donnees.empty:
    st.warning("Aucun financement positif disponible.")
    st.stop()

# Clean categories
dimensions = [
    "Provider Name",
    "Recipient Name",
    "Climate_Objective",
    "Sector Name"
]

for col in dimensions:
    donnees[col] = (
        donnees[col]
        .fillna("Non renseigné")
        .astype(str)
        .str.strip()
        .replace("", "Non renseigné")
    )

# Original data are in thousand USD 2024
# Convert to million USD 2024
donnees["Montant_M_USD"] = donnees[amount_col] / 1000

# =====================================================
# ORGANISATION EN DEUX SECTIONS
# =====================================================

onglet_graphes, onglet_calculs = st.tabs([
    "🕸️ Graphiques des réseaux",
    "📊 Calculs des centralités"
])

# =====================================================
# SECTION 1 : GRAPHIQUES DES RESEAUX
# =====================================================

with onglet_graphes:

    st.header("🕸️ Visualisation des réseaux")

    st.write(
        "Cette section présente les relations entre "
        "les bailleurs, les pays bénéficiaires, "
        "les objectifs climatiques et les secteurs."
    )

# =====================================================
# 3. NETWORK FILTERS
# =====================================================

st.subheader("⚙️ Paramètres du réseau")

col1, col2 = st.columns(2)

with col1:
    top_n = st.slider(
        "Nombre maximum de bailleurs",
        min_value=1,
        max_value=30,
        value=10
    )

with col2:
    minimum = st.number_input(
        "Engagement minimum par observation (millions USD)",
        min_value=0.0,
        value=0.0,
        step=1.0
    )

donnees = donnees[donnees["Montant_M_USD"] >= minimum].copy()

if donnees.empty:
    st.warning("Aucune observation pour ce seuil.")
    st.stop()

# Select largest providers
top_providers = (
    donnees.groupby("Provider Name")["Montant_M_USD"]
    .sum()
    .nlargest(top_n)
    .index
)

donnees = donnees[donnees["Provider Name"].isin(top_providers)].copy()

# =====================================================
# 4. DEFINE NETWORK LAYERS
# =====================================================

layers = [
    ("Provider Name", "Bailleur"),
    ("Recipient Name", "Bénéficiaire"),
    ("Climate_Objective", "Objectif"),
    ("Sector Name", "Secteur")
]

# Create a unique ID for each node
node_keys = []
node_labels = []
node_colors = []

colors = {
    "Provider Name": "#2471A3",
    "Recipient Name": "#17A589",
    "Climate_Objective": "#D68910",
    "Sector Name": "#8E44AD"
}

for column, label in layers:
    values = sorted(donnees[column].unique())

    for value in values:
        node_keys.append((column, value))
        node_labels.append(str(value))
        node_colors.append(colors[column])

# Map node to numeric index
node_index = {
    key: i for i, key in enumerate(node_keys)
}

# =====================================================
# 5. BUILD FINANCIAL LINKS
# =====================================================

sources = []
targets = []
values = []
link_labels = []

for i in range(len(layers) - 1):

    source_col = layers[i][0]
    target_col = layers[i + 1][0]

    # Aggregate amounts by relationship
    grouped = (
        donnees.groupby(
            [source_col, target_col],
            as_index=False
        )["Montant_M_USD"]
        .sum()
    )

    for _, row in grouped.iterrows():

        source_id = node_index[
            (source_col, row[source_col])
        ]

        target_id = node_index[
            (target_col, row[target_col])
        ]

        sources.append(source_id)
        targets.append(target_id)
        values.append(float(row["Montant_M_USD"]))

        link_labels.append(
            f"{row[source_col]} → {row[target_col]}"
        )

# =====================================================
# 6. DRAW THE SANKEY NETWORK
# =====================================================

fig = go.Figure(
    data=[
        go.Sankey(
            arrangement="snap",
            node=dict(
                pad=18,
                thickness=18,
                line=dict(
                    color="white",
                    width=0.5
                ),
                label=node_labels,
                color=node_colors,
                customdata=[
                    key[0] for key in node_keys
                ],
                hovertemplate=(
                    "<b>%{label}</b>"
                    "<br>Flux associé : "
                    "%{value:,.2f} M USD 2024"
                    "<extra></extra>"
                )
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values,
                customdata=link_labels,
                color="rgba(100,130,170,0.25)",
                hovertemplate=(
                    "%{customdata}"
                    "<br>Engagements : "
                    "%{value:,.2f} M USD 2024"
                    "<extra></extra>"
                )
            ),
            valueformat=".2f",
            valuesuffix=" M USD"
        )
    ]
)

fig.update_layout(
    title="Flux des financements climatiques",
    font_size=11,
    height=750,
    margin=dict(
        l=20, r=20,
        t=65, b=25
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Source : données OCDE filtrées. "
    "Montants en millions d'USD constants de 2024. "
    "Les liens entre couches sont des associations "
    "financières, et non des transferts successifs."
)

# =====================================================
# 7. FINANCIAL NETWORK INDICATORS
# =====================================================

st.subheader("📊 Indicateurs du réseau")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Bailleurs",
    donnees["Provider Name"].nunique()
)

c2.metric(
    "Pays bénéficiaires",
    donnees["Recipient Name"].nunique()
)

c3.metric(
    "Secteurs",
    donnees["Sector Name"].nunique()
)

c4.metric(
    "Engagements (M USD)",
    f"{donnees['Montant_M_USD'].sum():,.2f}"
)

# =====================================================
# 8. DETAIL OF FINANCIAL RELATIONSHIPS
# =====================================================

st.subheader("📋 Relations entre acteurs")

relations = (
    donnees.groupby(
        [
            "Provider Name",
            "Recipient Name",
            "Climate_Objective",
            "Sector Name"
        ],
        as_index=False
    )["Montant_M_USD"]
    .sum()
    .sort_values(
        "Montant_M_USD",
        ascending=False
    )
)

st.dataframe(
    relations,
    use_container_width=True
)

# =====================================================
# 9. DOWNLOAD RESULTS
# =====================================================

csv = relations.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    "📥 Télécharger les relations",
    data=csv,
    file_name="reseau_finance_climatique.csv",
    mime="text/csv"
)
# =====================================================
# SECTION 2 : CALCULS DES CENTRALITES
# =====================================================

with onglet_calculs:
    import networkx as nx
    import plotly.express as px

    st.header("📊 Calculs des centralités")

    st.write(
        "Cette section présente les mesures de "
        "centralité des bailleurs et des pays "
        "bénéficiaires."
        "Plus précisément, elle analyse:"
        "la connectivité, la proximité "
        "l'intermédiarité des (1) bailleurs et "
        "(2) pays bénéficiaires."
    )

    # ================================================
    # 1. PRÉPARER LES DONNÉES
    # ================================================

    colonnes = [
        "Provider Name",
        "Recipient Name",
        amount_col
    ]

    colonnes_manquantes = set(colonnes) - set(donnees.columns)

    if colonnes_manquantes:
        st.error(
            f"Colonnes manquantes : {sorted(colonnes_manquantes)}"
        )
        st.stop()

    donnees = donnees[colonnes].copy()

    donnees[amount_col] = pd.to_numeric(
        donnees[amount_col],
        errors="coerce"
    )

    donnees = donnees[donnees[amount_col].notnull()].copy()

    # Conserver uniquement les montants positifs
    donnees = donnees[donnees[amount_col] > 0].copy()

    for col in ["Provider Name", "Recipient Name"]:
        donnees[col] = donnees[col].astype(str).str.strip()
        donnees = donnees[donnees[col] != ""]

    if donnees.empty:
        st.warning("Aucune relation financière disponible.")
        st.stop()

    # Montants en millions USD constants de 2024
    donnees["Montant_M_USD"] = donnees[amount_col] / 1000

    # ================================================
    # 2. CONSTRUIRE LE RÉSEAU BIPARTI
    # ================================================

    G = nx.Graph()

    liens = (
        donnees.groupby(
            ["Provider Name", "Recipient Name"],
            as_index=False
        )["Montant_M_USD"]
        .sum()
    )

    for _, ligne in liens.iterrows():

        bailleur = ("Bailleur", ligne["Provider Name"])
        pays = ("Pays", ligne["Recipient Name"])
        montant = float(ligne["Montant_M_USD"])

        G.add_node(
            bailleur,
            categorie="Bailleur"
        )

        G.add_node(
            pays,
            categorie="Pays"
        )

        G.add_edge(
            bailleur,
            pays,
            weight=montant,
            distance=1.0 / montant
        )

    # ================================================
    # 3. DEGRÉ ET FORCE
    # ================================================

    degre = dict(G.degree())

    force = dict(
        G.degree(weight="weight")
    )

    degre_normalise = nx.degree_centrality(G)

    # ================================================
    # 4. CLOSENESS
    # ================================================

    closeness = nx.closeness_centrality(
        G,
        wf_improved=True
    )

    closeness_ponderee = nx.closeness_centrality(
        G,
        distance="distance",
        wf_improved=True
    )

    # ================================================
    # 5. CENTRALITÉ HARMONIQUE
    # ================================================

    harmonique = nx.harmonic_centrality(G)

    harmonique_ponderee = nx.harmonic_centrality(
        G,
        distance="distance"
    )

    # ================================================
    # 6. INTERMÉDIARITÉ
    # ================================================

    intermediarite = nx.betweenness_centrality(
        G,
        normalized=True,
        weight=None
    )

    intermediarite_ponderee = nx.betweenness_centrality(
        G,
        normalized=True,
        weight="distance"
    )

    # ================================================
    # 7. TABLEAU DES RÉSULTATS
    # ================================================

    resultats = []

    for noeud in G.nodes():

        categorie, nom = noeud

        resultats.append({
            "Catégorie": categorie,
            "Acteur": nom,
            "Degré": degre[noeud],
            "Degré normalisé": degre_normalise[noeud],
            "Force (M USD)": force[noeud],
            "Closeness": closeness[noeud],
            "Closeness pondérée": closeness_ponderee[noeud],
            "Harmonique": harmonique[noeud],
            "Harmonique pondérée": harmonique_ponderee[noeud],
            "Intermédiarité": intermediarite[noeud],
            "Intermédiarité pondérée": intermediarite_ponderee[noeud]
        })

    centralites = pd.DataFrame(resultats)

    # ================================================
    # 8. INDICATEURS DU RÉSEAU
    # ================================================

    st.subheader("1. Caractéristiques du réseau")

    nb_bailleurs = donnees["Provider Name"].nunique()
    nb_pays = donnees["Recipient Name"].nunique()

    nb_liens_possibles = nb_bailleurs * nb_pays

    densite_bipartie = (
        G.number_of_edges() / nb_liens_possibles
        if nb_liens_possibles > 0 else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Nœuds", G.number_of_nodes())
    c2.metric("Relations", G.number_of_edges())
    c3.metric(
        "Composantes",
        nx.number_connected_components(G)
    )
    c4.metric(
        "Densité bipartie",
        f"{densite_bipartie:.3f}"
    )

    # ================================================
    # 9. SÉLECTION DES MESURES
    # ================================================

    st.subheader("2. Classement des acteurs")

    col1, col2 = st.columns(2)

    with col1:
        mesure = st.selectbox(
            "Choisir une mesure",
            [
                "Degré",
                "Degré normalisé",
                "Force (M USD)",
                "Closeness",
                "Closeness pondérée",
                "Harmonique",
                "Harmonique pondérée",
                "Intermédiarité",
                "Intermédiarité pondérée"
            ],
            key="mesure_centralite"
        )

    with col2:
        categorie = st.selectbox(
            "Choisir les acteurs",
            ["Tous", "Bailleur", "Pays"],
            key="categorie_centralite"
        )

    classement = centralites.copy()

    if categorie != "Tous":
        classement = classement[
            classement["Catégorie"] == categorie
        ]

    classement = classement.sort_values(
        mesure,
        ascending=False
    )

    st.dataframe(
        classement,
        use_container_width=True,
        hide_index=True
    )

    # ================================================
    # 10. TOP 10 DES ACTEURS
    # ================================================

    st.subheader("3. Visualisation des centralités")

    top10 = classement.head(10).sort_values(mesure)

    fig = px.bar(
        top10,
        x=mesure,
        y="Acteur",
        color="Catégorie",
        orientation="h",
        title=f"Classement selon : {mesure}",
        hover_data=["Catégorie"]
    )

    fig.update_layout(
        height=500,
        yaxis_title="",
        xaxis_title=mesure
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ================================================
    # 11. DEGRÉ ET FORCE
    # ================================================

    st.subheader("4. Relation entre degré et force")

    fig_df = px.scatter(
        centralites,
        x="Degré",
        y="Force (M USD)",
        color="Catégorie",
        hover_name="Acteur",
        title="Connectivité et volume des financements",
        labels={
            "Degré": "Nombre de partenaires directs",
            "Force (M USD)": "Engagements (M USD 2024)"
        }
    )

    st.plotly_chart(
        fig_df,
        use_container_width=True
    )

    # ================================================
    # 12. CLOSENESS ET HARMONIQUE
    # ================================================

    st.subheader("5. Proximité et centralité harmonique")

    fig_proximite = px.scatter(
        centralites,
        x="Closeness",
        y="Harmonique",
        color="Catégorie",
        hover_name="Acteur",
        title="Comparaison des mesures de proximité"
    )

    st.plotly_chart(
        fig_proximite,
        use_container_width=True
    )

    # ================================================
    # 13. INTERMÉDIARITÉ
    # ================================================

    st.subheader("6. Centralité d'intermédiarité")

    top_inter = (
        centralites.sort_values(
            "Intermédiarité",
            ascending=False
        )
        .head(10)
        .sort_values("Intermédiarité")
    )

    fig_inter = px.bar(
        top_inter,
        x="Intermédiarité",
        y="Acteur",
        color="Catégorie",
        orientation="h",
        title="Top 10 des acteurs par intermédiarité"
    )

    st.plotly_chart(
        fig_inter,
        use_container_width=True
    )

    # ================================================
    # 14. TÉLÉCHARGEMENT DES RÉSULTATS
    # ================================================

    st.subheader("7. Télécharger les résultats")

    csv = centralites.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Télécharger les centralités (CSV)",
        data=csv,
        file_name="centralites_CFI_AO.csv",
        mime="text/csv",
        key="download_centralites"
    )
