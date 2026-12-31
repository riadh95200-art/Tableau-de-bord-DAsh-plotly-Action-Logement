import os
import base64
from itertools import accumulate
import numpy as np
import pandas as pd

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go

# ------------------------------------------------------------------------------
# 1. INITIALISATION DE L'APPLICATION
# ------------------------------------------------------------------------------
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap",
        "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css"
    ],
    suppress_callback_exceptions=True
)
server = app.server

# ------------------------------------------------------------------------------
# 2. CHARGEMENT ET PRÉPARATION DES DONNÉES
# ------------------------------------------------------------------------------
EXCEL_FILE = "ACTIONLOGEMENTSUIVIV1.xlsx"

if os.path.exists(EXCEL_FILE):
    df = pd.read_excel(EXCEL_FILE, engine="openpyxl")
else:
    # Données simulées pour démonstration si le fichier est absent
    dates = pd.date_range(start="2022-01-01", end="2024-12-31", freq="D")
    np.random.seed(42)
    n = len(dates)
    df = pd.DataFrame({
        "prop_collecteur": np.random.choice(["ALIN", "ASTRIA", "SOLENDI", "CILGERE"], n),
        "logt_statut": np.random.choice(["ACCORD CAL", "RESTITUE - REFUS CAL", "EN COURS D'ETUDE"], n),
        "prop_typo": np.random.choice(["T1", "T2", "T3", "T4", "T5"], n),
        "prop_dpt": np.random.choice([75, 92, 93, 94, 77, 78, 91, 95], n),
        "prop_date": dates,
        "Date d'effet du bail": dates + pd.to_timedelta(np.random.randint(10, 60, n), unit="D"),
        "Date CAL": dates + pd.to_timedelta(np.random.randint(5, 30, n), unit="D"),
        "BPI": np.random.choice(["Oui", "Non", "Oui(IRF)"], n, p=[0.2, 0.7, 0.1]),
        "Nb de personnes relogées": np.random.randint(1, 5, n),
        "prop_loyer cc": np.random.normal(650, 150, n).round()
    })

# Nettoyage textuel
text_cols = ["prop_collecteur", "logt_statut", "prop_typo"]
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.upper()

# Conversion des dates
date_cols = ["Date d'effet du bail", "prop_date", "Date CAL"]
for col in date_cols:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

departements = [{"label": f"Dpt {int(d)}", "value": d} for d in sorted(df["prop_dpt"].dropna().unique())]
annees_prop = [{"label": str(int(a)), "value": int(a)} for a in sorted(df["prop_date"].dropna().dt.year.unique())]
collecteurs = [{"label": str(c), "value": c} for c in sorted(df["prop_collecteur"].dropna().unique())]

list_mois = [
    "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
    "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
]

# ------------------------------------------------------------------------------
# 3. PALETTE ET STYLES MODERNES
# ------------------------------------------------------------------------------
COLORS = {
    "primary": "#003366",      # Bleu Action Logement
    "secondary": "#00A3E0",    # Cyan dynamique
    "accent": "#E2001A",       # Corail / Rouge
    "slate": "#64748B",        # Gris neutre
    "light_bg": "#F8FAFC",
    "card_bg": "#FFFFFF",
    "border": "#E2E8F0"
}

PLOT_TEMPLATE = dict(
    layout=go.Layout(
        font=dict(family="Inter, sans-serif", color="#334155", size=12),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=False, linecolor="#CBD5E1"),
        yaxis=dict(showgrid=True, gridcolor="#F1F5F9", linecolor="#CBD5E1")
    )
)

def create_card_container(title, icon_class, children):
    """Encapsule un graphique ou un tableau dans une carte blanche élégante"""
    return dbc.Card([
        dbc.CardHeader([
            html.I(className=f"{icon_class} me-2 text-primary"),
            html.Span(title, className="fw-semibold text-dark")
        ], className="bg-white border-0 pt-3 pb-2 px-3 border-bottom"),
        dbc.CardBody(children, className="p-3")
    ], className="shadow-sm border-0 mb-4 rounded-3")

def style_datatable(columns, data, merge_duplicate_headers=True):
    """Formatteur universel pour des tables Dash modernes"""
    return dash_table.DataTable(
        columns=columns,
        data=data,
        merge_duplicate_headers=merge_duplicate_headers,
        style_table={'overflowX': 'auto'},
        style_cell={
            'fontFamily': 'Inter, sans-serif',
            'fontSize': '13px',
            'padding': '10px 14px',
            'color': '#1E293B',
            'border': '1px solid #F1F5F9'
        },
        style_header={
            'backgroundColor': '#0F172A',
            'color': '#FFFFFF',
            'fontWeight': '600',
            'textAlign': 'center',
            'fontSize': '12px',
            'textTransform': 'uppercase',
            'letterSpacing': '0.5px'
        },
        style_data_conditional=[
            {
                'if': {'row_index': 'odd'},
                'backgroundColor': '#F8FAFC'
            },
            {
                'if': {'filter_query': '{mois} eq "TOTAL" || {collecteur} eq "TOTAUX" || {departements} eq "TOTAUX" || {typologies} eq "TOTAUX" || {typ} eq "TOTAL" || {cumuls} eq "TOTAL"'},
                'backgroundColor': '#E2E8F0',
                'fontWeight': 'bold',
                'color': '#0F172A'
            }
        ]
    )

# ------------------------------------------------------------------------------
# 4. LAYOUT PRINCIPAL
# ------------------------------------------------------------------------------
app.layout = html.Div(style={"backgroundColor": "#F1F5F9", "minHeight": "100vh", "fontFamily": "Inter, sans-serif"}, children=[

    # --- NAVBAR / HEADER ---
    dbc.Navbar(
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="bi bi-buildings-fill text-white fs-3 me-3"),
                        html.Div([
                            html.H4("ACTION LOGEMENT", className="text-white fw-bold mb-0 tracking-wide"),
                            html.Small("Tableau de bord de suivi & statistiques d'activité", className="text-white-50")
                        ])
                    ], className="d-flex align-items-center")
                ])
            ], align="center", className="w-100"),
        ], fluid=True, className="px-4"),
        color="#002D62",
        dark=True,
        className="py-3 shadow"
    ),

    dbc.Container([

        # --- BARRE DE FILTRES SUPÉRIEURS ---
        dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.Label([html.I(className="bi bi-calendar3 me-2 text-primary"), "Année d'analyse :"], className="fw-semibold text-secondary small mb-1"),
                        dcc.Dropdown(
                            id="annee",
                            options=annees_prop,
                            value=annees_prop[-1]["value"] if annees_prop else 2023,
                            clearable=False,
                            className="dash-bootstrap"
                        )
                    ], md=4, sm=12, className="mb-2 mb-md-0"),

                    dbc.Col([
                        html.Label([html.I(className="bi bi-geo-alt me-2 text-danger"), "Département :"], className="fw-semibold text-secondary small mb-1"),
                        dcc.Dropdown(
                            id="dept",
                            options=departements,
                            value=departements[0]["value"] if departements else None,
                            placeholder="Tous les départements",
                            className="dash-bootstrap"
                        )
                    ], md=4, sm=12, className="mb-2 mb-md-0"),

                    dbc.Col([
                        html.Label([html.I(className="bi bi-person-badge me-2 text-success"), "Collecteur :"], className="fw-semibold text-secondary small mb-1"),
                        dcc.Dropdown(
                            id="collecteur",
                            options=collecteurs,
                            value=collecteurs[0]["value"] if collecteurs else None,
                            placeholder="Sélectionner un collecteur",
                            className="dash-bootstrap"
                        )
                    ], md=4, sm=12)
                ], className="align-items-center")
            ], className="py-3")
        ], className="shadow-sm border-0 my-4 rounded-3 bg-white"),

        # --- ONGLETS PRINCIPAUX ---
            dbc.Tabs(id="tabs", active_tab="tab-1", className="nav-pills custom-pills mb-4", children=[
            dbc.Tab(label="📈 Traitement des Propositions", tab_id="tab-1", active_label_class_name="fw-bold text-white bg-primary"),
            dbc.Tab(label="🎯 Attributions (CAL)", tab_id="tab-2", active_label_class_name="fw-bold text-white bg-primary"),
            dbc.Tab(label="✍️ Baux Signés", tab_id="tab-3", active_label_class_name="fw-bold text-white bg-primary"),
            dbc.Tab(label="📍 Détail & Typologies", tab_id="tab-4", active_label_class_name="fw-bold text-white bg-primary"),
            dbc.Tab(label="🏢 Collecteurs", tab_id="tab-5", active_label_class_name="fw-bold text-white bg-primary"),
            # ═══ ONGLET DÉPARTEMENTS (remplace l'ancien tab-6) ═══
            dbc.Tab(label="🗺️ Départements", tab_id="tab-6", active_label_class_name="fw-bold text-white bg-primary"),
        ]),

        # --- CONTENU DES ONGLETS ---
        html.Div(id="tab-content")

    ], fluid=True, className="px-4 pb-5"),

    # --- FOOTER ---
    html.Footer(
        dbc.Container([
            dbc.Row([
                dbc.Col(html.Span("Action Logement Statistiques © 2024 — Direction Suivi & Performance", className="text-muted small"), md=6),
                dbc.Col(html.Span("Développé avec Dash & Plotly", className="text-muted small text-md-end"), md=6)
            ])
        ], fluid=True, className="px-4"),
        className="py-3 bg-white border-top mt-auto"
    )
])

# ------------------------------------------------------------------------------
# 5. GESTION DES ONGLETS
# ------------------------------------------------------------------------------
@app.callback(
    Output("tab-content", "children"),
    [Input("tabs", "active_tab")]
)
def render_tab_content(active_tab):
    if active_tab == "tab-1":
        return html.Div([
            dbc.Row([
                dbc.Col(create_card_container("Évolution Mensuelle des Propositions", "bi bi-table", html.Div(id="propositions_mensuel_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique Comparatif N vs N-1", "bi bi-bar-chart-fill", dcc.Graph(id="propositions_mensuel")), lg=6, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Répartition par Collecteur", "bi bi-people-fill", html.Div(id="collecteur_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Volume de Propositions par Collecteur", "bi bi-pie-chart-fill", dcc.Graph(id="collecteur_graph")), lg=6, md=12),
            ])
        ])

    elif active_tab == "tab-2":
        return html.Div([
            dbc.Row([
                dbc.Col(create_card_container("Attributions Mensuelles (CAL)", "bi bi-calendar-check", html.Div(id="attributions_mensuel_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Évolution Comparée des Attributions", "bi bi-graph-up-arrow", dcc.Graph(id="attributions_mensuel_graph")), lg=6, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Suivi des BPI & Missions Spécifiques", "bi bi-shield-check", html.Div(id="attributions_mensuel_tab_bpi")), lg=12)
            ])
        ])

    elif active_tab == "tab-3":
        return html.Div([
            dbc.Row([
                dbc.Col(create_card_container("Baux Signés par Mois", "bi bi-pen", html.Div(id="baux_signees_mensuel_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Comparatif Annuel des Signatures", "bi bi-bar-chart", dcc.Graph(id="baux_signees_mensuel_graph")), lg=6, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Baux BPI & Personnes Relogées", "bi bi-house-heart", html.Div(id="bpi_mensuel_tab")), lg=12)
            ])
        ])

    elif active_tab == "tab-4":
        return html.Div([
            dbc.Row([
                dbc.Col(create_card_container("Propositions par Département", "bi bi-map", html.Div(id="proposition_dept")), lg=7, md=12),
                dbc.Col(create_card_container("Répartition Géographique IDF", "bi bi-pie-chart", dcc.Graph(id="proposition_dept_idf_graph")), lg=5, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Synthèse par Zone IDF", "bi bi-pin-map", html.Div(id="proposition_dept_idf")), lg=6, md=12),
                dbc.Col(create_card_container("Accords CAL et Logements Restitués", "bi bi-card-checklist", html.Div(id="proposition_typo_cal")), lg=6, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Loyers Moyens par Typologie", "bi bi-currency-euro", html.Div(id="proposition_typo_loyer")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique des Loyers Moyens (€ CC)", "bi bi-bar-chart-steps", dcc.Graph(id="proposition_typo_loyer_graph")), lg=6, md=12),
            ]),
            dbc.Row([
                dbc.Col(create_card_container("Détail des Loyers selon le Statut du Logement", "bi bi-table", html.Div(id="proposition_typo_loyer_moyen")), lg=12)
            ])
        ])
    elif active_tab == "tab-5":
        return html.Div([
            # Ligne 1 : Propositions par collecteur
            dbc.Row([
                dbc.Col(create_card_container("Propositions Reçues par Collecteur", "bi bi-inbox", html.Div(id="stats_col_prop_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique des Propositions par Collecteur", "bi bi-bar-chart-fill", dcc.Graph(id="stats_col_prop_graph")), lg=6, md=12),
            ]),
            # Ligne 2 : Baux signés par collecteur
            dbc.Row([
                dbc.Col(create_card_container("Baux Signés par Collecteur", "bi bi-pen", html.Div(id="stats_col_baux_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique des Baux par Collecteur", "bi bi-bar-chart", dcc.Graph(id="stats_col_baux_graph")), lg=6, md=12),
            ]),
            # Ligne 3 : Loyers + Parts de marché
            dbc.Row([
                dbc.Col(create_card_container("Loyer Moyen (CC) par Collecteur", "bi bi-currency-euro", dcc.Graph(id="stats_col_loyer_graph")), lg=6, md=12),
                dbc.Col(create_card_container("Part des Propositions par Collecteur", "bi bi-pie-chart-fill", dcc.Graph(id="stats_col_part_graph")), lg=6, md=12),
            ]),
            # Ligne 4 : Suivi mensuel du collecteur sélectionné dans le filtre
            dbc.Row([
                dbc.Col(create_card_container("Suivi Mensuel du Collecteur Sélectionné (filtre Collecteur ci-dessus)", "bi bi-calendar3", html.Div(id="stats_col_mensuel_tab")), lg=12),
            ]),
        ])

    elif active_tab == "tab-6":
        return html.Div([
            # Ligne 1 : Propositions par département
            dbc.Row([
                dbc.Col(create_card_container("Propositions Reçues par Département", "bi bi-inbox", html.Div(id="stats_dept_prop_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique des Propositions par Département", "bi bi-bar-chart-fill", dcc.Graph(id="stats_dept_prop_graph")), lg=6, md=12),
            ]),
            # Ligne 2 : Baux signés par département
            dbc.Row([
                dbc.Col(create_card_container("Baux Signés par Département", "bi bi-pen", html.Div(id="stats_dept_baux_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Graphique des Baux par Département", "bi bi-bar-chart", dcc.Graph(id="stats_dept_baux_graph")), lg=6, md=12),
            ]),
            # Ligne 3 : Zones IDF + Loyers moyens
            dbc.Row([
                dbc.Col(create_card_container("Synthèse par Zone IDF", "bi bi-pin-map", html.Div(id="stats_dept_idf_tab")), lg=6, md=12),
                dbc.Col(create_card_container("Loyer Moyen (CC) par Département", "bi bi-currency-euro", dcc.Graph(id="stats_dept_loyer_graph")), lg=6, md=12),
            ]),
            # Ligne 4 : BPI par département
            dbc.Row([
                dbc.Col(create_card_container("Baux BPI par Département", "bi bi-house-heart", html.Div(id="stats_dept_bpi_tab")), lg=12),
            ]),
            # Ligne 5 : Suivi mensuel du département sélectionné dans le filtre
            dbc.Row([
                dbc.Col(create_card_container("Suivi Mensuel du Département Sélectionné (filtre Département ci-dessus)", "bi bi-calendar3", html.Div(id="stats_dept_mensuel_tab")), lg=12),
            ]),
        ])
    

# ------------------------------------------------------------------------------
# 6. CALLBACKS : TRAITEMENT DES PROPOSITIONS (ONGLET 1)
# ------------------------------------------------------------------------------
@app.callback(
    Output("propositions_mensuel_tab", 'children'),
    [Input("annee", 'value')]
)
def update_propositions_mensuel_tab(annee):
    mois = list(range(1, 13))
    eff_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in mois]
    eff_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in mois]

    cum_n = list(accumulate(eff_n))
    cum_n_1 = list(accumulate(eff_n_1))

    columns = [
        {'name': ["Mois", ""], "id": "mois"},
        {'name': [f"Année {annee}", "Effectifs"], "id": "effectifs_annee"},
        {'name': [f"Année {annee}", "Cumul"], "id": 'cumul_annee'},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": 'effectifs_annee-1'},
        {'name': [f"Année {annee-1}", "Cumul"], "id": 'cumul_annee-1'},
        {'name': ["Évolution", "Annuelle"], 'id': 'evolution'}
    ]

    data = []
    for lm, v, v1, c, c1 in zip(list_mois, eff_n, eff_n_1, cum_n, cum_n_1):
        evo = f"{round(((c - c1) / c1 * 100), 1)}%" if c1 > 0 else "-"
        data.append({
            'mois': lm,
            'effectifs_annee': v,
            'cumul_annee': c,
            'effectifs_annee-1': v1,
            'cumul_annee-1': c1,
            'evolution': evo
        })

    data.append({
        'mois': 'TOTAL',
        'effectifs_annee': f"Moy: {round(np.mean(eff_n))}",
        'cumul_annee': f"Total: {cum_n[-1]}",
        'effectifs_annee-1': f"Moy: {round(np.mean(eff_n_1))}",
        'cumul_annee-1': f"Total: {cum_n_1[-1]}",
        'evolution': ''
    })

    return style_datatable(columns, data)

@app.callback(
    Output("propositions_mensuel", 'figure'),
    [Input("annee", 'value')]
)
def update_propositions_mensuel_graph(annee):
    mois = list(range(1, 13))
    eff_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in mois]
    eff_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in mois]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=list_mois, y=eff_n, name=f"Année {annee}", marker_color=COLORS["primary"]))
    fig.add_trace(go.Bar(x=list_mois, y=eff_n_1, name=f"Année {annee-1}", marker_color=COLORS["secondary"]))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode='group',
        title=f"Comparatif Mensuel des Propositions ({annee} vs {annee-1})"
    )
    return fig

@app.callback(
    Output("collecteur_tab", 'children'),
    [Input("annee", "value")]
)
def update_collecteur_tab(annee):
    cols = sorted(df["prop_collecteur"].dropna().unique())
    col_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_collecteur'] == c)]['prop_collecteur'].count() for c in cols]
    col_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df['prop_collecteur'] == c)]['prop_collecteur'].count() for c in cols]

    columns = [
        {'name': ["Collecteur"], "id": "collecteur"},
        {'name': [f"Année {annee} (en cours)"], "id": 'col_annee'},
        {'name': [f"Année {annee-1}"], "id": 'col_annee_1'},
    ]

    data = [{'collecteur': c, 'col_annee': n, 'col_annee_1': n1} for c, n, n1 in zip(cols, col_n, col_n_1)]
    data.append({'collecteur': 'TOTAUX', 'col_annee': sum(col_n), 'col_annee_1': sum(col_n_1)})

    return style_datatable(columns, data, merge_duplicate_headers=False)

@app.callback(
    Output("collecteur_graph", 'figure'),
    [Input('dept', 'value'), Input('annee', 'value')]
)
def update_collecteur_graph(dept, annee):
    dff = df[df["prop_dpt"] == dept] if dept else df
    cols = sorted(dff["prop_collecteur"].dropna().unique())
    y_n = [dff[(dff["prop_date"].dt.year == annee) & (dff['prop_collecteur'] == c)]['prop_collecteur'].count() for c in cols]
    y_n_1 = [dff[(dff["prop_date"].dt.year == annee - 1) & (dff['prop_collecteur'] == c)]['prop_collecteur'].count() for c in cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=cols, y=y_n, name=f"{annee}", marker_color=COLORS["primary"]))
    fig.add_trace(go.Bar(x=cols, y=y_n_1, name=f"{annee-1}", marker_color=COLORS["slate"]))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode='group',
        title="Volume par Collecteur"
    )
    return fig

# ------------------------------------------------------------------------------
# 7. CALLBACKS : ATTRIBUTIONS (ONGLET 2)
# ------------------------------------------------------------------------------
@app.callback(
    Output("attributions_mensuel_tab", 'children'),
    [Input("annee", 'value')]
)
def update_attributions_mensuel_tab(annee):
    mois = list(range(1, 13))
    eff_n = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m)]["Date CAL"].count() for m in mois]
    eff_n_1 = [df[(df["Date CAL"].dt.year == annee - 1) & (df["Date CAL"].dt.month == m)]["Date CAL"].count() for m in mois]

    cum_n = list(accumulate(eff_n))
    cum_n_1 = list(accumulate(eff_n_1))

    columns = [
        {'name': ["Mois", ""], "id": "mois"},
        {'name': [f"Attributions {annee}", "Effectifs"], "id": "eff_annee"},
        {'name': [f"Attributions {annee}", "Cumul"], "id": 'cum_annee'},
        {'name': [f"Attributions {annee-1}", "Effectifs"], "id": 'eff_annee_1'},
        {'name': [f"Attributions {annee-1}", "Cumul"], "id": 'cum_annee_1'},
        {'name': ["Évolution", ""], 'id': 'evolution'}
    ]

    data = []
    for lm, v, v1, c, c1 in zip(list_mois, eff_n, eff_n_1, cum_n, cum_n_1):
        evo = f"{round(((c - c1) / c1 * 100), 1)}%" if c1 > 0 else "-"
        data.append({'mois': lm, 'eff_annee': v, 'cum_annee': c, 'eff_annee_1': v1, 'cum_annee_1': c1, 'evolution': evo})

    data.append({
        'mois': 'TOTAL',
        'eff_annee': f"Moy: {round(np.mean(eff_n))}",
        'cum_annee': f"Total: {cum_n[-1]}",
        'eff_annee_1': f"Moy: {round(np.mean(eff_n_1))}",
        'cum_annee_1': f"Total: {cum_n_1[-1]}",
        'evolution': ''
    })

    return style_datatable(columns, data)

@app.callback(
    Output("attributions_mensuel_graph", 'figure'),
    [Input("annee", 'value')]
)
def update_attributions_mensuel_graph(annee):
    mois = list(range(1, 13))
    y_n = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m)]["prop_collecteur"].count() for m in mois]
    y_n_1 = [df[(df["Date CAL"].dt.year == annee - 1) & (df["Date CAL"].dt.month == m)]["prop_collecteur"].count() for m in mois]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=list_mois, y=y_n, name=f"{annee}", marker_color=COLORS["secondary"]))
    fig.add_trace(go.Bar(x=list_mois, y=y_n_1, name=f"{annee-1}", marker_color=COLORS["slate"]))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode='group',
        title=f"Attributions Prononcées en CAL ({annee} vs {annee-1})"
    )
    return fig

@app.callback(
    Output("attributions_mensuel_tab_bpi", 'children'),
    [Input("annee", 'value')]
)
def update_attributions_mensuel_tab_bpi(annee):
    mois = list(range(1, 13))
    bpi_m = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] != 'Non')]["BPI"].count() for m in mois]
    bpi_p = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] != 'Non')]["Nb de personnes relogées"].sum() for m in mois]
    irf_m = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] == 'Oui(IRF)')]["BPI"].count() for m in mois]
    irf_p = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] == 'Oui(IRF)')]["Nb de personnes relogées"].sum() for m in mois]

    cum_bpi_m = list(accumulate(bpi_m))
    cum_bpi_p = list(accumulate(bpi_p))

    columns = [
        {'name': ["Mois", ""], "id": "mois"},
        {'name': ["BPI Global", "Ménages"], "id": "bpi_m"},
        {'name': ["BPI Global", "Personnes"], "id": "bpi_p"},
        {'name': ["Mission IRF", "Ménages"], "id": "irf_m"},
        {'name': ["Mission IRF", "Personnes"], "id": "irf_p"},
        {'name': ["Cumul BPI", "Ménages"], "id": "cum_bpi_m"},
        {'name': ["Cumul BPI", "Personnes"], "id": "cum_bpi_p"},
    ]

    data = [
        {'mois': m, 'bpi_m': bm, 'bpi_p': bp, 'irf_m': im, 'irf_p': ip, 'cum_bpi_m': cbm, 'cum_bpi_p': cbp}
        for m, bm, bp, im, ip, cbm, cbp in zip(list_mois, bpi_m, bpi_p, irf_m, irf_p, cum_bpi_m, cum_bpi_p)
    ]

    data.append({
        'mois': 'TOTAL',
        'bpi_m': sum(bpi_m),
        'bpi_p': sum(bpi_p),
        'irf_m': sum(irf_m),
        'irf_p': sum(irf_p),
        'cum_bpi_m': cum_bpi_m[-1],
        'cum_bpi_p': cum_bpi_p[-1]
    })

    return style_datatable(columns, data)

# ------------------------------------------------------------------------------
# 8. CALLBACKS : BAUX SIGNÉS (ONGLET 3)
# ------------------------------------------------------------------------------
@app.callback(
    Output("baux_signees_mensuel_tab", 'children'),
    [Input("annee", 'value')]
)
def update_baux_signees_mensuel_tab(annee):
    mois = list(range(1, 13))
    col_date = "Date d'effet du bail"
    eff_n = [df[(df[col_date].dt.year == annee) & (df[col_date].dt.month == m)]["prop_collecteur"].count() for m in mois]
    eff_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df[col_date].dt.month == m)]["prop_collecteur"].count() for m in mois]

    cum_n = list(accumulate(eff_n))
    cum_n_1 = list(accumulate(eff_n_1))

    columns = [
        {'name': ["Mois", ""], "id": "mois"},
        {'name': [f"Baux {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Baux {annee}", "Cumul"], "id": "cum_n"},
        {'name': [f"Baux {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': [f"Baux {annee-1}", "Cumul"], "id": "cum_n_1"},
        {'name': ["Évolution", ""], "id": "evolution"}
    ]

    data = []
    for lm, v, v1, c, c1 in zip(list_mois, eff_n, eff_n_1, cum_n, cum_n_1):
        evo = f"{round(((c - c1) / c1 * 100), 1)}%" if c1 > 0 else "-"
        data.append({'mois': lm, 'eff_n': v, 'cum_n': c, 'eff_n_1': v1, 'cum_n_1': c1, 'evolution': evo})

    data.append({
        'mois': 'TOTAL',
        'eff_n': f"Moy: {round(np.mean(eff_n))}",
        'cum_n': f"Total: {cum_n[-1]}",
        'eff_n_1': f"Moy: {round(np.mean(eff_n_1))}",
        'cum_n_1': f"Total: {cum_n_1[-1]}",
        'evolution': ''
    })

    return style_datatable(columns, data)

@app.callback(
    Output("baux_signees_mensuel_graph", 'figure'),
    [Input("annee", 'value')]
)
def update_baux_signees_mensuel_graph(annee):
    mois = list(range(1, 13))
    col_date = "Date d'effet du bail"
    y_n = [df[(df[col_date].dt.year == annee) & (df[col_date].dt.month == m)]["prop_collecteur"].count() for m in mois]
    y_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df[col_date].dt.month == m)]["prop_collecteur"].count() for m in mois]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=list_mois, y=y_n, name=f"{annee}", marker_color=COLORS["primary"]))
    fig.add_trace(go.Bar(x=list_mois, y=y_n_1, name=f"{annee-1}", marker_color=COLORS["secondary"]))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode='group',
        title=f"Baux Signés Mensuels ({annee} vs {annee-1})"
    )
    return fig

@app.callback(
    Output("bpi_mensuel_tab", 'children'),
    [Input("annee", 'value')]
)
def update_bpi_mensuel_tab(annee):
    return update_attributions_mensuel_tab_bpi(annee)

# ------------------------------------------------------------------------------
# 9. CALLBACKS : DÉTAIL & TYPOLOGIES (ONGLET 4)
# ------------------------------------------------------------------------------
@app.callback(
    Output("proposition_dept", 'children'),
    [Input("annee", "value")]
)
def update_proposition_dept(annee):
    dpts = sorted(df["prop_dpt"].dropna().unique())
    eff_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_dpt'] == d)]['prop_dpt'].count() for d in dpts]
    eff_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df['prop_dpt'] == d)]['prop_dpt'].count() for d in dpts]
    eff_n_2 = [df[(df["prop_date"].dt.year == annee - 2) & (df['prop_dpt'] == d)]['prop_dpt'].count() for d in dpts]

    total_n = sum(eff_n) or 1
    total_n_1 = sum(eff_n_1) or 1

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Année {annee}", "Effectifs"], "id": 'eff_n'},
        {'name': [f"Année {annee}", "Part (%)"], "id": 'pct_n'},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": 'eff_n_1'},
        {'name': [f"Année {annee-1}", "Part (%)"], "id": 'pct_n_1'},
        {'name': [f"Année {annee-2}", "Effectifs"], "id": 'eff_n_2'},
    ]

    data = [
        {
            'departements': f"Dpt {int(d)}",
            'eff_n': n,
            'pct_n': f"{round((n/total_n)*100, 1)}%",
            'eff_n_1': n1,
            'pct_n_1': f"{round((n1/total_n_1)*100, 1)}%",
            'eff_n_2': n2,
        } for d, n, n1, n2 in zip(dpts, eff_n, eff_n_1, eff_n_2)
    ]

    data.append({
        'departements': 'TOTAUX',
        'eff_n': sum(eff_n),
        'pct_n': '100%',
        'eff_n_1': sum(eff_n_1),
        'pct_n_1': '100%',
        'eff_n_2': sum(eff_n_2),
    })

    return style_datatable(columns, data)

@app.callback(
    Output("proposition_dept_idf", 'children'),
    [Input("annee", "value")]
)
def update_proposition_dept_idf(annee):
    zones = {'Paris': [75], 'Petite Couronne': [92, 93, 94], 'Grande Couronne': [77, 78, 91, 95]}

    def count_zone(yr, dpts):
        return df[(df["prop_date"].dt.year == yr) & (df['prop_dpt'].isin(dpts))]["prop_dpt"].count()

    columns = [
        {'name': ["Zone Géographique"], "id": "cumuls"},
        {'name': [f"Année {annee}"], "id": 'nb_annee'},
        {'name': [f"Année {annee-1}"], "id": 'nb_annee_1'},
        {'name': [f"Année {annee-2}"], "id": 'nb_annee_2'},
    ]

    data = [
        {
            'cumuls': z,
            'nb_annee': count_zone(annee, d_list),
            'nb_annee_1': count_zone(annee - 1, d_list),
            'nb_annee_2': count_zone(annee - 2, d_list),
        } for z, d_list in zones.items()
    ]

    data.append({
        'cumuls': 'TOTAL',
        'nb_annee': sum(d['nb_annee'] for d in data),
        'nb_annee_1': sum(d['nb_annee_1'] for d in data),
        'nb_annee_2': sum(d['nb_annee_2'] for d in data),
    })

    return style_datatable(columns, data, merge_duplicate_headers=False)

@app.callback(
    Output("proposition_dept_idf_graph", 'figure'),
    [Input("annee", 'value')]
)
def update_proposition_dept_idf_graph(annee):
    zones = {'Paris': [75], 'Petite Couronne': [92, 93, 94], 'Grande Couronne': [77, 78, 91, 95]}
    labels = list(zones.keys())
    values = [df[(df["prop_date"].dt.year == annee) & (df['prop_dpt'].isin(dpts))]["prop_dpt"].count() for dpts in zones.values()]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.45,
        marker=dict(colors=[COLORS["primary"], COLORS["secondary"], COLORS["slate"]])
    )])

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Répartition par Zone ({annee})"
    )
    return fig

@app.callback(
    Output("proposition_typo_cal", 'children'),
    [Input("annee", 'value')]
)
def update_proposition_typo_cal(annee):
    typos = sorted(df["prop_typo"].dropna().unique())
    dff = df[df["prop_date"].dt.year == annee]

    accord_stats = ['ACCORD CAL', 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    restit_stats = ['RESTITUE - PAS DE CANDIDATS', 'RESTITUE - REFUS CAL', 'RESTITUE - REPRIS PAR LE COLLECTEUR', 'RESTITUE 48H']

    eff_accord = [dff[(dff["prop_typo"] == t) & (dff["logt_statut"].isin(accord_stats))]["prop_typo"].count() for t in typos]
    eff_restit = [dff[(dff["prop_typo"] == t) & (dff["logt_statut"].isin(restit_stats))]["prop_typo"].count() for t in typos]
    eff_cours = [dff[(dff["prop_typo"] == t) & (~dff["logt_statut"].isin(accord_stats + restit_stats))]["prop_typo"].count() for t in typos]

    columns = [
        {'name': ["Typologie"], "id": "typ"},
        {'name': ["Accord CAL"], "id": "eff_acc"},
        {'name': ["Restitués"], "id": "eff_rest"},
        {'name': ["En cours / Autres"], "id": "eff_cour"},
    ]

    data = [
        {'typ': t, 'eff_acc': a, 'eff_rest': r, 'eff_cour': c}
        for t, a, r, c in zip(typos, eff_accord, eff_restit, eff_cours)
    ]

    data.append({
        'typ': 'TOTAL',
        'eff_acc': sum(eff_accord),
        'eff_rest': sum(eff_restit),
        'eff_cour': sum(eff_cours)
    })

    return style_datatable(columns, data, merge_duplicate_headers=False)

@app.callback(
    Output("proposition_typo_loyer", 'children'),
    [Input("annee", "value")]
)
def update_proposition_typo_loyer(annee):
    typos = sorted(df["prop_typo"].dropna().unique())

    def get_typo_stats(yr):
        dff = df[df["prop_date"].dt.year == yr]
        eff = [dff[dff['prop_typo'] == t]['prop_typo'].count() for t in typos]
        loy = [round(dff[dff['prop_typo'] == t]['prop_loyer cc'].mean(), 0) if dff[dff['prop_typo'] == t]['prop_typo'].count() > 0 else 0 for t in typos]
        return eff, loy

    eff_n, loy_n = get_typo_stats(annee)
    eff_n_1, loy_n_1 = get_typo_stats(annee - 1)
    eff_n_2, loy_n_2 = get_typo_stats(annee - 2)

    columns = [
        {'name': ["Typologie", ""], "id": "typologies"},
        {'name': [f"Année {annee}", "Effectifs"], "id": 'eff_n'},
        {'name': [f"Année {annee}", "Loyer Moyen"], "id": 'loy_n'},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": 'eff_n_1'},
        {'name': [f"Année {annee-1}", "Loyer Moyen"], "id": 'loy_n_1'},
        {'name': [f"Année {annee-2}", "Effectifs"], "id": 'eff_n_2'},
        {'name': [f"Année {annee-2}", "Loyer Moyen"], "id": 'loy_n_2'},
    ]

    data = [
        {
            'typologies': t,
            'eff_n': en, 'loy_n': f"{int(ln)} €" if ln > 0 else "-",
            'eff_n_1': en1, 'loy_n_1': f"{int(ln1)} €" if ln1 > 0 else "-",
            'eff_n_2': en2, 'loy_n_2': f"{int(ln2)} €" if ln2 > 0 else "-"
        } for t, en, ln, en1, ln1, en2, ln2 in zip(typos, eff_n, loy_n, eff_n_1, loy_n_1, eff_n_2, loy_n_2)
    ]

    data.append({
        'typologies': 'TOTAUX',
        'eff_n': sum(eff_n), 'loy_n': f"{round(np.mean([l for l in loy_n if l > 0]))} €",
        'eff_n_1': sum(eff_n_1), 'loy_n_1': f"{round(np.mean([l for l in loy_n_1 if l > 0]))} €",
        'eff_n_2': sum(eff_n_2), 'loy_n_2': f"{round(np.mean([l for l in loy_n_2 if l > 0]))} €",
    })

    return style_datatable(columns, data)

@app.callback(
    Output("proposition_typo_loyer_graph", 'figure'),
    [Input('dept', 'value'), Input('annee', 'value')]
)
def update_proposition_typo_loyer_graph(dept, annee):
    dff = df[df["prop_dpt"] == dept] if dept else df
    dff = dff[dff["prop_date"].dt.year == annee]
    typos = sorted(dff["prop_typo"].dropna().unique())
    loyers = [round(dff[dff['prop_typo'] == t]['prop_loyer cc'].mean(), 0) for t in typos]

    fig = go.Figure(data=[go.Bar(
        x=typos,
        y=loyers,
        marker_color=COLORS["primary"],
        text=[f"{int(l)} €" if not np.isnan(l) else "" for l in loyers],
        textposition="outside"
    )])

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Loyer Moyen Charges Comprises ({annee})"
    )
    return fig

@app.callback(
    Output("proposition_typo_loyer_moyen", 'children'),
    [Input("annee", "value")]
)
def update_proposition_typo_loyer_moyen(annee):
    typos = sorted(df["prop_typo"].dropna().unique())
    dff = df[df["prop_date"].dt.year == annee]

    accord_stats = ['ACCORD CAL', 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    restit_stats = ['RESTITUE - PAS DE CANDIDATS', 'RESTITUE - REFUS CAL', 'RESTITUE - REPRIS PAR LE COLLECTEUR', 'RESTITUE 48H']

    loy_cal = [round(dff[(dff['prop_typo'] == t) & (dff['logt_statut'].isin(accord_stats))]['prop_loyer cc'].mean(), 0) for t in typos]
    loy_rest = [round(dff[(dff['prop_typo'] == t) & (dff['logt_statut'].isin(restit_stats))]['prop_loyer cc'].mean(), 0) for t in typos]
    loy_enc = [round(dff[(dff['prop_typo'] == t) & (~dff['logt_statut'].isin(accord_stats + restit_stats))]['prop_loyer cc'].mean(), 0) for t in typos]

    columns = [
        {'name': ["Typologie", ""], "id": "typologies"},
        {'name': [f"Loyer Moyen {annee}", "Accords CAL"], "id": 'loy_cal'},
        {'name': [f"Loyer Moyen {annee}", "Logements Repris"], "id": 'loy_rest'},
        {'name': [f"Loyer Moyen {annee}", "En Cours"], "id": 'loy_enc'},
    ]

    data = [
        {
            'typologies': t,
            'loy_cal': f"{int(c)} €" if not np.isnan(c) else "-",
            'loy_rest': f"{int(r)} €" if not np.isnan(r) else "-",
            'loy_enc': f"{int(e)} €" if not np.isnan(e) else "-",
        } for t, c, r, e in zip(typos, loy_cal, loy_rest, loy_enc)
    ]

    return style_datatable(columns, data)


# ==============================================================================
# 10. CALLBACKS : ONGLET COLLECTEURS (TAB 5)
# ==============================================================================

# ---------- Tableau : Propositions par collecteur ----------
@app.callback(
    Output("stats_col_prop_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_col_prop_tab(annee):
    cols = sorted(df["prop_collecteur"].dropna().unique())
    eff_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_collecteur"] == c)]["prop_collecteur"].count() for c in cols]
    eff_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_collecteur"] == c)]["prop_collecteur"].count() for c in cols]

    total_n = sum(eff_n) or 1

    columns = [
        {'name': ["Collecteur", ""], "id": "collecteur"},
        {'name': [f"Année {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Année {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': ["Évolution", "N / N-1"], "id": "evolution"},
    ]

    data = []
    for c, n, n1 in zip(cols, eff_n, eff_n_1):
        evo = f"{round((n - n1) / n1 * 100, 1)}%" if n1 > 0 else "-"
        data.append({
            "collecteur": c,
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "eff_n_1": n1,
            "evolution": evo,
        })
    data.append({
        "collecteur": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "eff_n_1": sum(eff_n_1),
        "evolution": "",
    })
    return style_datatable(columns, data)


# ---------- Graphique : Propositions par collecteur ----------
@app.callback(
    Output("stats_col_prop_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_col_prop_graph(annee):
    cols = sorted(df["prop_collecteur"].dropna().unique())
    y_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_collecteur"] == c)]["prop_collecteur"].count() for c in cols]
    y_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_collecteur"] == c)]["prop_collecteur"].count() for c in cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=cols, y=y_n, name=str(annee), marker_color=COLORS["primary"], text=y_n, textposition="outside"))
    fig.add_trace(go.Bar(x=cols, y=y_n_1, name=str(annee - 1), marker_color=COLORS["secondary"], text=y_n_1, textposition="outside"))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode="group",
        title=f"Propositions par Collecteur ({annee} vs {annee-1})"
    )
    return fig


# ---------- Tableau : Baux signés par collecteur ----------
@app.callback(
    Output("stats_col_baux_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_col_baux_tab(annee):
    col_date = "Date d'effet du bail"
    cols = sorted(df["prop_collecteur"].dropna().unique())
    eff_n = [df[(df[col_date].dt.year == annee) & (df["prop_collecteur"] == c)][col_date].count() for c in cols]
    eff_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_collecteur"] == c)][col_date].count() for c in cols]

    total_n = sum(eff_n) or 1

    columns = [
        {'name': ["Collecteur", ""], "id": "collecteur"},
        {'name': [f"Baux {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Baux {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Baux {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': ["Évolution", "N / N-1"], "id": "evolution"},
    ]

    data = []
    for c, n, n1 in zip(cols, eff_n, eff_n_1):
        evo = f"{round((n - n1) / n1 * 100, 1)}%" if n1 > 0 else "-"
        data.append({
            "collecteur": c,
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "eff_n_1": n1,
            "evolution": evo,
        })
    data.append({
        "collecteur": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "eff_n_1": sum(eff_n_1),
        "evolution": "",
    })
    return style_datatable(columns, data)


# ---------- Graphique : Baux signés par collecteur ----------
@app.callback(
    Output("stats_col_baux_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_col_baux_graph(annee):
    col_date = "Date d'effet du bail"
    cols = sorted(df["prop_collecteur"].dropna().unique())
    y_n = [df[(df[col_date].dt.year == annee) & (df["prop_collecteur"] == c)][col_date].count() for c in cols]
    y_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_collecteur"] == c)][col_date].count() for c in cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=cols, y=y_n, name=str(annee), marker_color=COLORS["primary"], text=y_n, textposition="outside"))
    fig.add_trace(go.Bar(x=cols, y=y_n_1, name=str(annee - 1), marker_color=COLORS["slate"], text=y_n_1, textposition="outside"))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode="group",
        title=f"Baux Signés par Collecteur ({annee} vs {annee-1})"
    )
    return fig


# ---------- Graphique : Loyer moyen par collecteur ----------
@app.callback(
    Output("stats_col_loyer_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_col_loyer_graph(annee):
    cols = sorted(df["prop_collecteur"].dropna().unique())
    dff = df[df["prop_date"].dt.year == annee]

    loyers = []
    for c in cols:
        sub = dff[dff["prop_collecteur"] == c]["prop_loyer cc"]
        loyers.append(round(sub.mean(), 0) if sub.count() > 0 else 0)

    fig = go.Figure(data=[go.Bar(
        x=cols,
        y=loyers,
        marker_color=COLORS["accent"],
        text=[f"{int(l)} €" if l > 0 else "-" for l in loyers],
        textposition="outside"
    )])

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Loyer Moyen Charges Comprises par Collecteur ({annee})"
    )
    return fig


# ---------- Graphique : Parts de marché (camembert) ----------
@app.callback(
    Output("stats_col_part_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_col_part_graph(annee):
    cols = sorted(df["prop_collecteur"].dropna().unique())
    values = [df[(df["prop_date"].dt.year == annee) & (df["prop_collecteur"] == c)]["prop_collecteur"].count() for c in cols]

    palette = [COLORS["primary"], COLORS["secondary"], COLORS["accent"], COLORS["slate"], "#38BDF8", "#94A3B8", "#F59E0B"]

    fig = go.Figure(data=[go.Pie(
        labels=cols,
        values=values,
        hole=0.45,
        marker=dict(colors=palette[:len(cols)]),
        textinfo="label+percent"
    )])

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Répartition des Propositions par Collecteur ({annee})"
    )
    return fig


# ---------- Tableau : Suivi mensuel du collecteur sélectionné ----------
@app.callback(
    Output("stats_col_mensuel_tab", "children"),
    [Input("annee", "value"), Input("collecteur", "value")]
)
def update_stats_col_mensuel_tab(annee, collecteur):
    if not collecteur:
        return html.Div(
            [html.I(className="bi bi-info-circle me-2"),
             "Sélectionnez un collecteur dans le filtre en haut de page pour voir son suivi mensuel."],
            className="text-muted fst-italic p-3"
        )

    dff = df[df["prop_collecteur"] == collecteur]
    mois = list(range(1, 13))
    col_date = "Date d'effet du bail"

    prop = [dff[(dff["prop_date"].dt.year == annee) & (dff["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in mois]
    cal = [dff[(dff["Date CAL"].dt.year == annee) & (dff["Date CAL"].dt.month == m)]["Date CAL"].count() for m in mois]
    baux = [dff[(dff[col_date].dt.year == annee) & (dff[col_date].dt.month == m)][col_date].count() for m in mois]

    columns = [
        {'name': ["Mois"], "id": "mois"},
        {'name': [f"Propositions {annee}"], "id": "prop"},
        {'name': [f"Attributions CAL {annee}"], "id": "cal"},
        {'name': [f"Baux Signés {annee}"], "id": "baux"},
    ]

    data = [{"mois": m, "prop": p, "cal": c, "baux": b} for m, p, c, b in zip(list_mois, prop, cal, baux)]
    data.append({"mois": "TOTAL", "prop": sum(prop), "cal": sum(cal), "baux": sum(baux)})

    return style_datatable(columns, data, merge_duplicate_headers=False)


# ==============================================================================
# 11. CALLBACKS : ONGLET BAUX SIGNÉS - DÉTAIL (TAB 6)
# ==============================================================================

# ---------- Tableau : Baux par département ----------
@app.callback(
    Output("baux_departement_tab", "children"),
    [Input("annee", "value")]
)
def update_baux_departement_tab(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())
    eff_n = [df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]
    eff_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]

    total_n = sum(eff_n) or 1
    total_n_1 = sum(eff_n_1) or 1

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Année {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Année {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': [f"Année {annee-1}", "Part (%)"], "id": "pct_n_1"},
    ]

    data = [
        {
            "departements": f"Dpt {int(d)}",
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "eff_n_1": n1,
            "pct_n_1": f"{round(n1 / total_n_1 * 100, 1)}%",
        } for d, n, n1 in zip(dpts, eff_n, eff_n_1)
    ]
    data.append({
        "departements": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "eff_n_1": sum(eff_n_1),
        "pct_n_1": "100%",
    })
    return style_datatable(columns, data)


# ---------- Graphique : Baux par département ----------
@app.callback(
    Output("baux_departement_graph", "figure"),
    [Input("annee", "value")]
)
def update_baux_departement_graph(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())
    labels = [f"Dpt {int(d)}" for d in dpts]
    y_n = [df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]
    y_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=labels, y=y_n, name=str(annee), marker_color=COLORS["primary"], text=y_n, textposition="outside"))
    fig.add_trace(go.Bar(x=labels, y=y_n_1, name=str(annee - 1), marker_color=COLORS["secondary"], text=y_n_1, textposition="outside"))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode="group",
        title=f"Baux Signés par Département ({annee} vs {annee-1})"
    )
    return fig


# ---------- Graphique : Évolution cumulée (courbes) ----------
@app.callback(
    Output("baux_cumul_graph", "figure"),
    [Input("annee", "value")]
)
def update_baux_cumul_graph(annee):
    col_date = "Date d'effet du bail"
    mois = list(range(1, 13))
    eff_n = [df[(df[col_date].dt.year == annee) & (df[col_date].dt.month == m)][col_date].count() for m in mois]
    eff_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df[col_date].dt.month == m)][col_date].count() for m in mois]

    cum_n = list(accumulate(eff_n))
    cum_n_1 = list(accumulate(eff_n_1))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list_mois, y=cum_n, name=f"Cumul {annee}",
        mode="lines+markers",
        line=dict(color=COLORS["primary"], width=3),
        fill="tozeroy", fillcolor="rgba(0, 51, 102, 0.08)"
    ))
    fig.add_trace(go.Scatter(
        x=list_mois, y=cum_n_1, name=f"Cumul {annee-1}",
        mode="lines+markers",
        line=dict(color=COLORS["secondary"], width=3, dash="dash")
    ))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Évolution Cumulée des Baux Signés ({annee} vs {annee-1})"
    )
    return fig


# ---------- Tableau : BPI par département ----------
@app.callback(
    Output("baux_bpi_dept_tab", "children"),
    [Input("annee", "value")]
)
def update_baux_bpi_dept_tab(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())

    rows = []
    for d in dpts:
        dff = df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)]
        total = dff[col_date].count()
        bpi = dff[dff["BPI"] != "Non"]["BPI"].count()
        irf = dff[dff["BPI"] == "Oui(IRF)"]["BPI"].count()
        pers = dff[dff["BPI"] != "Non"]["Nb de personnes relogées"].sum()
        rows.append((d, total, bpi, irf, pers))

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Baux {annee}", "Total"], "id": "total"},
        {'name': [f"Baux {annee}", "Dont BPI"], "id": "bpi"},
        {'name': [f"Baux {annee}", "Dont IRF"], "id": "irf"},
        {'name': [f"BPI {annee}", "Pers. relogées"], "id": "pers"},
    ]

    data = [
        {"departements": f"Dpt {int(d)}", "total": t, "bpi": b, "irf": i, "pers": p}
        for d, t, b, i, p in rows
    ]
    data.append({
        "departements": "TOTAUX",
        "total": sum(r[1] for r in rows),
        "bpi": sum(r[2] for r in rows),
        "irf": sum(r[3] for r in rows),
        "pers": sum(r[4] for r in rows),
    })
    return style_datatable(columns, data)


# ---------- Tableau : Baux par typologie ----------
@app.callback(
    Output("baux_typo_tab", "children"),
    [Input("annee", "value")]
)
def update_baux_typo_tab(annee):
    col_date = "Date d'effet du bail"
    typos = sorted(df["prop_typo"].dropna().unique())
    dff = df[df[col_date].dt.year == annee]
    dff_1 = df[df[col_date].dt.year == annee - 1]

    eff_n = [dff[dff["prop_typo"] == t][col_date].count() for t in typos]
    eff_n_1 = [dff_1[dff_1["prop_typo"] == t][col_date].count() for t in typos]

    loyers = []
    for t in typos:
        sub = dff[dff["prop_typo"] == t]["prop_loyer cc"]
        loyers.append(round(sub.mean(), 0) if sub.count() > 0 else None)

    total_n = sum(eff_n) or 1

    columns = [
        {'name': ["Typologie", ""], "id": "typologies"},
        {'name': [f"Baux {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Baux {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Baux {annee}", "Loyer Moyen"], "id": "loy_n"},
        {'name': [f"Baux {annee-1}", "Effectifs"], "id": "eff_n_1"},
    ]

    data = []
    for t, n, n1, l in zip(typos, eff_n, eff_n_1, loyers):
        data.append({
            "typologies": t,
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "loy_n": f"{int(l)} €" if l else "-",
            "eff_n_1": n1,
        })
    data.append({
        "typologies": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "loy_n": "-",
        "eff_n_1": sum(eff_n_1),
    })
    return style_datatable(columns, data)

# ==============================================================================
# 11. CALLBACKS : ONGLET DÉPARTEMENTS (TAB 6)
# ==============================================================================

# ---------- Tableau : Propositions par département ----------
@app.callback(
    Output("stats_dept_prop_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_dept_prop_tab(annee):
    dpts = sorted(df["prop_dpt"].dropna().unique())
    eff_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_dpt"] == d)]["prop_dpt"].count() for d in dpts]
    eff_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_dpt"] == d)]["prop_dpt"].count() for d in dpts]

    total_n = sum(eff_n) or 1

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Année {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Année {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Année {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': ["Évolution", "N / N-1"], "id": "evolution"},
    ]

    data = []
    for d, n, n1 in zip(dpts, eff_n, eff_n_1):
        evo = f"{round((n - n1) / n1 * 100, 1)}%" if n1 > 0 else "-"
        data.append({
            "departements": f"Dpt {int(d)}",
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "eff_n_1": n1,
            "evolution": evo,
        })
    data.append({
        "departements": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "eff_n_1": sum(eff_n_1),
        "evolution": "",
    })
    return style_datatable(columns, data)


# ---------- Graphique : Propositions par département ----------
@app.callback(
    Output("stats_dept_prop_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_dept_prop_graph(annee):
    dpts = sorted(df["prop_dpt"].dropna().unique())
    labels = [f"Dpt {int(d)}" for d in dpts]
    y_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_dpt"] == d)]["prop_dpt"].count() for d in dpts]
    y_n_1 = [df[(df["prop_date"].dt.year == annee - 1) & (df["prop_dpt"] == d)]["prop_dpt"].count() for d in dpts]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=labels, y=y_n, name=str(annee), marker_color=COLORS["primary"], text=y_n, textposition="outside"))
    fig.add_trace(go.Bar(x=labels, y=y_n_1, name=str(annee - 1), marker_color=COLORS["secondary"], text=y_n_1, textposition="outside"))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode="group",
        title=f"Propositions par Département ({annee} vs {annee-1})"
    )
    return fig


# ---------- Tableau : Baux signés par département ----------
@app.callback(
    Output("stats_dept_baux_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_dept_baux_tab(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())
    eff_n = [df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]
    eff_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]

    total_n = sum(eff_n) or 1
    total_n_1 = sum(eff_n_1) or 1

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Baux {annee}", "Effectifs"], "id": "eff_n"},
        {'name': [f"Baux {annee}", "Part (%)"], "id": "pct_n"},
        {'name': [f"Baux {annee-1}", "Effectifs"], "id": "eff_n_1"},
        {'name': [f"Baux {annee-1}", "Part (%)"], "id": "pct_n_1"},
    ]

    data = [
        {
            "departements": f"Dpt {int(d)}",
            "eff_n": n,
            "pct_n": f"{round(n / total_n * 100, 1)}%",
            "eff_n_1": n1,
            "pct_n_1": f"{round(n1 / total_n_1 * 100, 1)}%",
        } for d, n, n1 in zip(dpts, eff_n, eff_n_1)
    ]
    data.append({
        "departements": "TOTAUX",
        "eff_n": sum(eff_n),
        "pct_n": "100%",
        "eff_n_1": sum(eff_n_1),
        "pct_n_1": "100%",
    })
    return style_datatable(columns, data)


# ---------- Graphique : Baux signés par département ----------
@app.callback(
    Output("stats_dept_baux_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_dept_baux_graph(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())
    labels = [f"Dpt {int(d)}" for d in dpts]
    y_n = [df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]
    y_n_1 = [df[(df[col_date].dt.year == annee - 1) & (df["prop_dpt"] == d)][col_date].count() for d in dpts]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=labels, y=y_n, name=str(annee), marker_color=COLORS["primary"], text=y_n, textposition="outside"))
    fig.add_trace(go.Bar(x=labels, y=y_n_1, name=str(annee - 1), marker_color=COLORS["slate"], text=y_n_1, textposition="outside"))

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        barmode="group",
        title=f"Baux Signés par Département ({annee} vs {annee-1})"
    )
    return fig


# ---------- Tableau : Synthèse par Zone IDF ----------
@app.callback(
    Output("stats_dept_idf_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_dept_idf_tab(annee):
    zones = {"Paris": [75], "Petite Couronne": [92, 93, 94], "Grande Couronne": [77, 78, 91, 95]}

    def count_zone(yr, dpts_list):
        return df[(df["prop_date"].dt.year == yr) & (df["prop_dpt"].isin(dpts_list))]["prop_dpt"].count()

    columns = [
        {'name': ["Zone Géographique"], "id": "cumuls"},
        {'name': [f"Année {annee}"], "id": "nb_annee"},
        {'name': [f"Année {annee-1}"], "id": "nb_annee_1"},
        {'name': [f"Année {annee-2}"], "id": "nb_annee_2"},
    ]

    data = [
        {
            "cumuls": z,
            "nb_annee": count_zone(annee, d_list),
            "nb_annee_1": count_zone(annee - 1, d_list),
            "nb_annee_2": count_zone(annee - 2, d_list),
        } for z, d_list in zones.items()
    ]
    data.append({
        "cumuls": "TOTAL",
        "nb_annee": sum(d["nb_annee"] for d in data),
        "nb_annee_1": sum(d["nb_annee_1"] for d in data),
        "nb_annee_2": sum(d["nb_annee_2"] for d in data),
    })
    return style_datatable(columns, data, merge_duplicate_headers=False)


# ---------- Graphique : Loyer moyen par département ----------
@app.callback(
    Output("stats_dept_loyer_graph", "figure"),
    [Input("annee", "value")]
)
def update_stats_dept_loyer_graph(annee):
    dpts = sorted(df["prop_dpt"].dropna().unique())
    dff = df[df["prop_date"].dt.year == annee]

    labels = [f"Dpt {int(d)}" for d in dpts]
    loyers = []
    for d in dpts:
        sub = dff[dff["prop_dpt"] == d]["prop_loyer cc"]
        loyers.append(round(sub.mean(), 0) if sub.count() > 0 else 0)

    fig = go.Figure(data=[go.Bar(
        x=labels,
        y=loyers,
        marker_color=COLORS["accent"],
        text=[f"{int(l)} €" if l > 0 else "-" for l in loyers],
        textposition="outside"
    )])

    fig.update_layout(
        **PLOT_TEMPLATE["layout"].to_plotly_json(),
        title=f"Loyer Moyen Charges Comprises par Département ({annee})"
    )
    return fig


# ---------- Tableau : BPI par département ----------
@app.callback(
    Output("stats_dept_bpi_tab", "children"),
    [Input("annee", "value")]
)
def update_stats_dept_bpi_tab(annee):
    col_date = "Date d'effet du bail"
    dpts = sorted(df["prop_dpt"].dropna().unique())

    rows = []
    for d in dpts:
        dff = df[(df[col_date].dt.year == annee) & (df["prop_dpt"] == d)]
        total = dff[col_date].count()
        bpi = dff[dff["BPI"] != "Non"]["BPI"].count()
        irf = dff[dff["BPI"] == "Oui(IRF)"]["BPI"].count()
        pers = dff[dff["BPI"] != "Non"]["Nb de personnes relogées"].sum()
        rows.append((d, total, bpi, irf, pers))

    columns = [
        {'name': ["Département", ""], "id": "departements"},
        {'name': [f"Baux {annee}", "Total"], "id": "total"},
        {'name': [f"Baux {annee}", "Dont BPI"], "id": "bpi"},
        {'name': [f"Baux {annee}", "Dont IRF"], "id": "irf"},
        {'name': [f"BPI {annee}", "Pers. relogées"], "id": "pers"},
    ]

    data = [
        {"departements": f"Dpt {int(d)}", "total": t, "bpi": b, "irf": i, "pers": p}
        for d, t, b, i, p in rows
    ]
    data.append({
        "departements": "TOTAUX",
        "total": sum(r[1] for r in rows),
        "bpi": sum(r[2] for r in rows),
        "irf": sum(r[3] for r in rows),
        "pers": sum(r[4] for r in rows),
    })
    return style_datatable(columns, data)


# ---------- Tableau : Suivi mensuel du département sélectionné ----------
@app.callback(
    Output("stats_dept_mensuel_tab", "children"),
    [Input("annee", "value"), Input("dept", "value")]
)
def update_stats_dept_mensuel_tab(annee, dept):
    if not dept:
        return html.Div(
            [html.I(className="bi bi-info-circle me-2"),
             "Sélectionnez un département dans le filtre en haut de page pour voir son suivi mensuel."],
            className="text-muted fst-italic p-3"
        )

    dff = df[df["prop_dpt"] == dept]
    mois = list(range(1, 13))
    col_date = "Date d'effet du bail"

    prop = [dff[(dff["prop_date"].dt.year == annee) & (dff["prop_date"].dt.month == m)]["prop_dpt"].count() for m in mois]
    cal = [dff[(dff["Date CAL"].dt.year == annee) & (dff["Date CAL"].dt.month == m)]["Date CAL"].count() for m in mois]
    baux = [dff[(dff[col_date].dt.year == annee) & (dff[col_date].dt.month == m)][col_date].count() for m in mois]

    columns = [
        {'name': ["Mois"], "id": "mois"},
        {'name': [f"Propositions {annee}"], "id": "prop"},
        {'name': [f"Attributions CAL {annee}"], "id": "cal"},
        {'name': [f"Baux Signés {annee}"], "id": "baux"},
    ]

    data = [{"mois": m, "prop": p, "cal": c, "baux": b} for m, p, c, b in zip(list_mois, prop, cal, baux)]
    data.append({"mois": "TOTAL", "prop": sum(prop), "cal": sum(cal), "baux": sum(baux)})

    return style_datatable(columns, data, merge_duplicate_headers=False)

# ------------------------------------------------------------------------------
# 10. LANCEMENT DU SERVEUR
# ------------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)