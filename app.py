import os
import base64
from collections import Counter
from itertools import accumulate

import numpy as np
import pandas as pd
import plotly.graph_objs as go

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State

app = dash.Dash(__name__)
server = app.server

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
excel_path = os.path.join(BASE_DIR, "ACTIONLOGEMENTSUIVIV1.xlsx")
df = pd.read_excel(excel_path, engine="openpyxl")


###########################################Préparation des données############################################################### 

df["prop_collecteur"] = df["prop_collecteur"].str.upper()
df["Date d'effet du bail"] = df["Date d'effet du bail"].apply(lambda x: pd.to_datetime(x, errors='coerce'))
df["prop_date"] = df["prop_date"].apply(lambda x: pd.to_datetime(x, errors='coerce'))
df["Date CAL"] = df["Date CAL"].apply(lambda x: pd.to_datetime(x, errors='coerce'))
df["logt_statut"] = df["logt_statut"].str.upper()
df["prop_typo"] = df["prop_typo"].str.upper()

#####colonne département

departements = [{'label':str(int(departement)), 'value':departement} for departement in df["prop_dpt"].dropna().unique()]

departements = sorted(departements, key= lambda i: i['value'])

#####colonne année propositions

annees_prop = [{'label': str(int(annee_prop)), 'value': annee_prop} for annee_prop in df["prop_date"].dropna().dt.year.unique()]

annees_prop = sorted(annees_prop, key= lambda i: i['value'])

#####colonne collecteurs

collecteurs = [{'label':str(collecteur), 'value': collecteur} for collecteur in df["prop_collecteur"].dropna().unique()]

accord_cals = [{'label':str(accord_cal), 'value': accord_cal} for accord_cal in df["logt_statut"].dropna().unique()]

list_mois = ['Janvier','Février', 'Mars', 'Avril','Mai','Juin', 'Juillet', 'Août','Septembre', 'Octobre', 'Novembre', 'Décembre']




BASE_DIR = os.path.dirname(os.path.abspath(__file__))

image_filename = os.path.join(BASE_DIR, "image.png")
if os.path.exists(image_filename):
    with open(image_filename, "rb") as f:
        encoded_image = base64.b64encode(f.read()).decode()
    img_src = f"data:image/png;base64,{encoded_image}"
else:
    img_src = ""

#image_filename = 'logo.png' 
#encoded_image = base64.b64encode(open(image_filename, 'rb').read())

tabs_styles = {
    'height': '44px',
    'font-family': 'Helvetica'
}
tab_style = {
    'font-family': 'Helvetica',
    'borderBottom': '1px solid #d6d6d6',
    'padding': '15px',
    'fontWeight': 'bold',
    'textAlign' : 'center'
    
}

tab_selected_style = {
    'borderTop': '1px solid #d6d6d6',
    'borderBottom': '1px solid #d6d6d6',
    'backgroundColor': '#119DFF',
    'color': 'white',
    'padding': '5px 5px 5px 5px',
    'font-family': 'Helvetica'
}
app.layout = html.Div([

    html.Div([
        html.H2([
            html.H2("Les statistiques ACTION LOGEMENT !")
        ], style={'background': '#20b2aa', 'color': 'white', 'padding': '5px 0px 5px 0px', 'margin': '0px',
                  'textAlign': 'center'}),
    ]),

    html.Img(src='data:image/png;base64,{}'.format(encoded_image.decode()),
                style={ 'width':'100%','verticalAlign': 'top'}, height=150
            ),
    
    #### Liste deroulante pour les departements #####
    html.Div([    
        html.H4('LES DEPARTEMENTS: '), 
            dcc.Dropdown(id='dept', 
                        options= departements, # on met dans l'ordre croissant les departements
                        value = departements[0]['value'],
                        placeholder="Statistques par département"),
            ],style={'align-items': 'stretch','width':'20%','border':'1px solid #eee','padding':'25px 25px 25px 120px','font-family': 'Helvetica',
                    'box-shadow':'0 2px 2px #ccc','display': 'inline-block','verticalAlign':'top'}),
        #### Liste deroulante pour les annees ####
        html.Div([
            html.H4('ANNEES:'), 
            dcc.Dropdown(id='annee',
                        options=annees_prop,
                        value= annees_prop[-1]['value'],
                        ),
            ],style={'align-items': 'stretch','width':'20%','border':'1px solid #eee','padding':'25px 25px 25px 120px','font-family': 'Helvetica',
                    'box-shadow':'0 2px 2px #ccc','display': 'inline-block','verticaAlign':'top'}),
        #### Liste deroulante des collecteurs ####
        html.Div([
            html.H4('COLLECTEURS:'), 
            dcc.Dropdown(id='collecteur',
                        options=collecteurs,
                        value= collecteurs[0]['value'],
                        placeholder="Statistques par département"
                        ),
            ],style={'align-items': 'stretch','width':'20%','border':'1px solid #eee','padding':'25px 25px 25px 120px','font-family': 'Helvetica','box-shadow':'0 2px 2px #ccc','display': 'inline-block','verticaAlign':'top'}),

            #html.Img(src='data:image/png;base64,{}'.format(encoded_image.decode()),style={'align-items': 'stretch','width':'8%','padding':'27px 20px 20px 290px','box-shadow':'0 2px 2px #ccc','float':'right','position':'relative'}),

                     ############################################### LES ONGLETS ###########################################################################
                     #####################################################################################################################################

            html.Div([
            dcc.Tabs(id = 'tabs-styled-with-inline', value = 'tab-1', children= [
                ### ONGLET TRAITEMENT DES PROPOSITIONS
                dcc.Tab(label = 'TRAITEMENT DES PROPOSITIONS',style=tab_style, selected_style=tab_selected_style ,children=[
                    html.Div([
                        # Div Tableau
                        html.Div(
                            id= 'propositions_mensuel_tab',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','font-family': 'Helvetica','display': 'inline','float':'left'}),
                        # Div Graphe
                        html.Div([
                            dcc.Graph(id='propositions_mensuel')
                        ], style = {'width':'40%','padding':'30px 30px 0px 30px','font-family': 'Helvetica','display': 'inline','float':'right'}),

                         # Div Tableau
                        html.Div(id= 'collecteur_tab',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','font-family': 'Helvetica','display': 'inline','float':'left'}),
                        # Div Graphe
                        html.Div([
                            dcc.Graph(id='collecteur_graph')
                        ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                        # Div Tableau STATUT DES PROPOSITIONS 
                        html.Div(id= 'statut_prop_tab',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                        # Div Tableau DES PROPOSITIONS RECUES PAR ANNEE 
                        html.Div(id= 'statut_prop_tab_recu',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                        # Div Tableau DES PROPOSITIONS RECUES PAR MOIS
                        html.Div(id= 'statut_prop_tab_mois',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                         # Div Graphe
                        html.Div([
                            dcc.Graph(id='statut_prop_tab_mois_graph')
                        ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),    
                        # Div Tableau DES PROPOSITIONS restitution
                        html.Div(id= 'statut_prop_tab_restitues',
                            style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                        
                    ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'})
                ]),

                ### ONGLET ATTRIBUTION LOGEMENT
                dcc.Tab(label = 'LES ATTRIBUTIONS', style=tab_style, selected_style=tab_selected_style ,children=[
                        html.Div([
                            # Div Tableau
                            html.Div(
                                id= 'attributions_mensuel_tab',
                                style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='attributions_mensuel_graph')
                            ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                            # Div Tableau
                            html.Div(
                                id= 'attributions_mensuel_tab_bpi',
                                style = {'width':'45%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                            # Div Tableau
                            html.Div(
                                id= 'attributions_mensuel_tab_bpi_dep',
                                style = {'width':'45%', 'padding':'90px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                        
                        ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'})
                ]),

                ### ONGLET LES BAUX SIGNES
                dcc.Tab(label = 'LES BAUX SIGNES', style=tab_style, selected_style=tab_selected_style ,children=[
                        html.Div([
                            # Div Tableau
                            html.Div(
                                id= 'baux_signees_mensuel_tab',
                                style = {'width':'45%%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_signees_mensuel_graph')
                            ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                            # Div Tableau
                            html.Div(
                                id= 'bpi_mensuel_tab',
                                style = {'width':'45%%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                            # Div Tableau
                            html.Div(
                                id= 'bpi_departement_tab',
                                style = {'width':'45%%','padding':'90px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                             # Div Tableau
                            html.Div(
                                id= 'baux_collecteur_tab',
                                style = {'width':'45%%','padding':'90px 30px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                             # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_collecteur_graph')
                            ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right','font-family': 'Helvetica'}),
                             # Div Tableau
                            html.Div(
                                id= 'baux_departement_tab',
                                style = {'width':'45%%','padding':'90px 30px 0px 30px','display': 'inline','float':'left','font-family': 'Helvetica'}),
                                     
                            
                    ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'})
                ]),

                ### ONGLET LES CARACTERISTIQUES DES PROPOSITIONS
                dcc.Tab(label = 'DETAIL DES PROPOSITIONS',style=tab_style, selected_style=tab_selected_style , children=[
                        html.Div([
                            # Div Tableau
                            html.Div(
                                id= 'proposition_dept',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='proposition_dept_graph')
                            ], style = {'width':'40%','padding':'30px 30px 0px 30px','display': 'inline','float':'right'}), 
                           # Div Tableau
                            html.Div(
                                id= 'proposition_dept_idf',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='proposition_dept_idf_graph')
                            ], style = {'width':'35%','padding':'10px 0px 0px 10px','display': 'inline','float':'right'}),    
                            # Div Tableau
                            html.Div(
                                id= 'proposition_dept_cal',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}), 
                            # Div Tableau
                            html.Div(
                                id= 'proposition_dept_taux',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),     
                            # Div Tableau
                            html.Div(
                                id= 'proposition_dept_cal_idf',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}), 
                            # Div Tableau
                            html.Div(
                                id= 'proposition_typo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),
                            # Div Tableau
                            html.Div(
                                id= 'proposition_typo_cal',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),  
                            # Div Tableau
                            html.Div(
                                id= 'proposition_typo_loyer',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}), 
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='proposition_typo_loyer_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'right'}), 
                             # Div Tableau
                            html.Div(
                                id= 'proposition_typo_loyer_moyen',
                                style = {'width':'80%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left'}),              


                        ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'})   
                ]),

                 ### ONGLET DETAIL COLLECTEURS
                dcc.Tab(label = 'DETAIL COLLECTEURS', style=tab_style, selected_style=tab_selected_style ,children=[
                    html.Div([
                           html.H3("EX-ALIANCE", style = {'background':'silver','color':'white','textAlign':'center','padding':'10px 0px 10px 0px'}),
                           # Div Tableau
                           html.Div(
                                id= 'baux_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_alliance_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_alliance_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_alliance',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative','font-family': 'Helvetica'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_alliance',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            
                           ######DIV
                           html.H3("EX-AMALLIA", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_amallia_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_amallia_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_amallia',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_amallia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                           ######DIV
                           html.H3("EX-ASTRIA", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_astria_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_astria_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_astria',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_astria',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                            ######DIV
                           html.H3("EX-CILGERE", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_cilgere_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_cilgere_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_cilgere',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_cilgere',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),  
                            ######DIV
                           html.H3("EX-GIC", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_gic_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_gic_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_gic',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_gic',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            ######DIV
                           html.H3("EX-LOGEO", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_logeo_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_logeo_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_logeo',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_logeo',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),           
                            ######DIV
                           html.H3("EX-PROCILIA", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_procilia_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_procilia_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_procilia',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_procilia',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                              ######DIV
                           html.H3("EX-SOLENDI", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_solendi_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_solendi_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_solendi',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_solendi',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),       

                           ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'}),                                                             
                ]),   
                             
                ### ONGLET DETAIL DEPARTEMENTS
                dcc.Tab(label = 'DETAIL DEPARTEMENTS', style=tab_style, selected_style=tab_selected_style ,children=[
                    html.Div([
                           html.H3("75 - Paris", style = {'background':'silver','color':'white','textAlign':'center','padding':'10px 0px 10px 0px'}),
                           # Div Tableau
                           html.Div(
                                id= 'baux_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_75_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_75_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_75',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_75',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            
                           ######DIV
                           html.H3("77 - Seine-et-Marne", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_77_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_77_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_77',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_77',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                           ######DIV
                           html.H3("78 - Yvelines", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_78_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_78_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_78',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_78',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                            ######DIV
                           html.H3("91 - Essonne", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_91_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_91_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_91',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_91',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),  
                            ######DIV
                           html.H3("92 - Hauts-de-Seine", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_92_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_92_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_92',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_92',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            ######DIV
                           html.H3("93 - Seine-Saint-Denis", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_93_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_93_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_93',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_93',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),           
                            ######DIV
                           html.H3("94 - Val-de-Marne", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),
                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_94_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_94_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_94',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_94',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),

                              ######DIV
                           html.H3("95 - Val-d'Oise", style = {'background':'silver','color':'white','textAlign':'center','width':'100%','padding':'10px 0px 10px 0px','display': 'inline','float':'left'}),                        
                           # Div Tableau
                           html.Div(
                                id= 'baux_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),    
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='baux_95_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),
                            # Div Graphe
                            html.Div([
                                dcc.Graph(id='propo_95_graph')
                            ], style = {'width':'40%','padding':'10px 0px 0px 10px','display': 'inline','float':'left','position':'relative'}),  
                            # Div Tableau
                            html.Div(
                                id= 'cal_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'rest_95',
                                style = {'width':'35%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                            # Div Tableau
                            html.Div(
                                id= 'propo_dept_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}), 
                             # Div Tableau
                            html.Div(
                                id= 'propo_typo_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),            
                            # Div Tableau
                            html.Div(
                                id= 'loyer_m_95',
                                style = {'width':'50%', 'padding':'90px 130px 0px 30px','display': 'inline','float':'left','position':'relative'}),       

                           ], style = {'width': '100%', 'display': 'inline', 'margin':'0 auto','font-family': 'Helvetica'}),                                                             
                ]),  
            
        ]),
        html.Div([
            html.Footer([
                    html.H5("Riadh - NSIRI © 2021")
                    ], style= {'background':'#778899', 'color':'white', 'textAlign':'center','padding':'10px 0px 10px 0px'}),
        ]),
    ])
    
])

############################################################## Page traitement des propositions ########################################################
############################################################TABLEAU N°1 ################################################################################
########################################################################################################################################################

@app.callback(Output("propositions_mensuel_tab",'children'), [Input("annee",'value')])
def propositions_mensuel_tab(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    effectifs_n = [df[(df["prop_date"].dt.year == annee) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois) ]
    effectifs_n = [x if x !=0 else np.nan for x in effectifs_n]

    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    effectifs_n_1 = [df[(df["prop_date"].dt.year == annee-1) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois) ]
    effectifs_n_1 = [x if x !=0 else np.nan for x in effectifs_n_1]

    cumuls_n_1 = list(accumulate(effectifs_n_1))
    moyenne_effectifs_1 = np.nanmean(effectifs_n_1)

    columns = [
        {'name':["Evolution Mensuel"], "id": "mois"},
        {'name':["Année"+" "+str(annee),"Effectifs"], "id": "effectifs_annee"},
        {'name':["Année"+" "+str(annee), "Cumul Annuel"], "id": 'cumul_annee'},
        {'name':["Année"+" "+str(annee-1), "Effectifs"], "id": 'effectifs_annee-1'},
        {'name':["Année"+" "+str(annee-1), "Cumul Annuel"], "id": 'cumul_annee-1'},
        {'name':["Evolution annuel (" + str(annee) + "-" + str(annee -1) + ")",""], 'id': 'evolution'}
    ]
    data = [
            {'mois': lm,
            'effectifs_annee': val_eff,
            'cumul_annee': c,
            'effectifs_annee-1': val_eff_1,
            'cumul_annee-1': c1,
            'evolution': str(round(((c - c1)/c)*100, 2)) + "%"
            } for lm, val_eff, val_eff_1, c, c1 in zip(list_mois, effectifs_n, effectifs_n_1, cumuls_n, cumuls_n_1)
        ]
    data.append(
        {   'Evolution Mensuel': 'TOTAL',
            'effectifs_annee': 'Moy: ' + str(round(moyenne_effectifs)),
            'cumul_annee': 'TOTAL: ' + str(cumuls_n[-1]),
            'effectifs_annee-1': 'Moy: ' + str(round(moyenne_effectifs_1)),
            'cumul_annee-1': 'TOTAL: ' + str(cumuls_n_1[-1])
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)','font-family': 'Helvetica',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectifs_annee','cumul_annee','effectifs_annee-1','cumul_annee-1','evolution']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propositions_mensuel", 'figure'), [Input("annee",'value')])
def propositions_mensuel(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    traces = [
        go.Bar(x= list_mois,
                y = [df[(df["prop_date"].dt.year == annee) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Propositions " + str(annee)
                ),
        go.Bar(x= list_mois,
                y = [df[(df["prop_date"].dt.year == annee-1) & (df["prop_date"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Propositions " + str(annee-1)
                )
    ]
    figure = {'data': traces, 'layout': go.Layout( title= "Les propositions transmises par les collecteurs " + str(annee) + " et " + str(annee - 1))}
    return figure
##############################################################  tableau N°2   ###########################################################################
@app.callback(Output("collecteur_tab", 'children'), [Input("annee","value")])
def collecteur_tab(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    del collecteurs[-1]
    collecteur_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs]
                            
    collecteur_n_1 = [df[(df["prop_date"].dt.year == annee-1) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs] 
                                                   
    
    columns = [
        {'name': ["Répartition par collecteur"], "id" : "collecteur"},
        {'name': ["Année"+" "+str(annee) + " "+ "(en cours)"], "id": 'collecteur_annee'},
        {'name': ["Année"+" "+str(annee-1)], "id": 'collecteu_annee-1'},
        ]
    data = [
                {
                'collecteur': collecteur,
                'collecteur_annee': collecteur_n,
                'collecteu_annee-1': collecteur_n_1,
                } for collecteur, collecteur_n, collecteur_n_1 in zip(collecteurs, collecteur_n, collecteur_n_1)     
    ]
    data.append(
        {
            'collecteur' : 'TOTAUX',
            'collecteur_annee': sum(collecteur_n),
            'collecteu_annee-1': sum(collecteur_n_1) 
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'collecteur'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [                      
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['collecteur_annee', 'collecteu_annee-1']
                    ],
                    style_header = {
                        'backgroundColor': 'rgb(230, 230, 230)',
                        'fontWeight' : 'bold',
                        'textAlign' : 'center',
                        'whiteSpace':'normal',
                    }
                )
@app.callback(Output("collecteur_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def collecteur_graph(dept, annee):
    colonnes = df.prop_collecteur.unique()
    traces = [
        go.Bar(x= colonnes,
                y= [df[(df["prop_date"].dt.year == annee) & (df['prop_collecteur'] == colonne)]['prop_collecteur'].count() for colonne in colonnes],
                name= "Propositions " + str(annee)
                ),
        go.Bar(x= colonnes,
                y= [df[(df["prop_date"].dt.year == annee-1) & (df['prop_collecteur'] == colonne)]['prop_collecteur'].count() for colonne in colonnes],
                name= "Propositions " + str(annee-1)
                )        
                ]
    figure = {'data': traces, 'layout': go.Layout(title= "La répartition des propositions par collecteur " + str(annee) + " et " + str(annee - 1))}
    return figure
#################################################################TABLEAU N°3 #############################################################################

@app.callback(Output("statut_prop_tab",'children'), [Input("annee","value")])
def statut_prop_tab(annee):
   
    liste_statuts = [ "Accords CAL (dont refus ménage post CAL)","Logements restitués","En attente de retour CAL","En cours d'étude" ]

    def get_data(annee, type_cal):
        return df[(df["prop_date"].dt.year == annee) & (df['logt_statut'].str.lower().str.contains(type_cal))]["logt_statut"].count()

    # str.lower() va mettre la colonne en minuscules et str.contains() va verifier la presence de "accord cal"
    data_annee_n = [get_data(annee, mot_cle) for mot_cle in ['accord cal', 'restitue', 'attente', 'etude']]
    data_annee_n_1 = [get_data(annee - 1, mot_cle) for mot_cle in ['accord cal', 'restitue', 'attente', 'etude']]
    data_annee_n_2 = [get_data(annee - 2, mot_cle) for mot_cle in ['accord cal', 'restitue', 'attente', 'etude']]

    pourcentage_annee_n = [round((x / sum(data_annee_n)) * 100, 2)  for x in data_annee_n] 
    pourcentage_annee_n_1 = [round((x / sum(data_annee_n_1)) * 100, 2) for x in data_annee_n_1]
    pourcentage_annee_n_2 = [round((x / sum(data_annee_n_2)) * 100, 2) for x in data_annee_n_2]                                  

    columns = [
                {'name': ["","Status Propositions",], "id" : "statuts"},
                {'name': [str(annee), "Nb"], "id": 'nb_annee'},
                {'name': [str(annee), "%"], "id": 'pourcentage_annee'},
                {'name': [str(annee-1), "Nb"], "id": 'nb_annee-1'},
                {'name': [str(annee-1), "%"], "id": 'pourcentage_annee-1'},
                {'name': [str(annee-2), "Nb"], "id": 'nb_annee-2'},
                {'name': [str(annee-2), "%"], "id": 'pourcentage_annee-2'},
                ]
    data = [
            {'statuts': statut,
            'nb_annee': nb,
            'pourcentage_annee': pa,
            'nb_annee-1': nb_1,
            'pourcentage_annee-1': pa_1,
            'nb_annee-2': nb_2,
            'pourcentage_annee-2': pa_2,
            } for statut, nb, pa, nb_1, pa_1, nb_2, pa_2 in zip(liste_statuts, 
                                                                data_annee_n, pourcentage_annee_n, 
                                                                data_annee_n_1, pourcentage_annee_n_1,
                                                                data_annee_n_2, pourcentage_annee_n_2)
            ]
    
    data.append(
        {
            'statuts' : 'TOTAL',
            'nb_annee': sum(data_annee_n),
            'pourcentage_annee': sum(pourcentage_annee_n),
            'nb_annee-1': sum(data_annee_n_1),
            'pourcentage_annee-1': sum(pourcentage_annee_n_1),
            'nb_annee-2': sum(data_annee_n_2),
            'pourcentage_annee-2': sum(pourcentage_annee_n_2),
        }
    )
    return dash_table.DataTable(
        columns = columns,

        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'statuts'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)'
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['nb_annee', 'pourcentage_annee', 'nb_annee-1', 'pourcentage_annee-1', 'nb_annee-2', 'pourcentage_annee-2']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
             'textAlign':'center'
        }
    )  
################################################################## Tableau N° 4 #####################################################################

@app.callback(Output("statut_prop_tab_mois",'children'), [Input("annee",'value')])
def statut_prop_tab_mois(annee):
    
    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal','font-family': 'Helvetica',
            'textAlign':'center'
        }
    )
@app.callback(Output("statut_prop_tab_mois_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def statut_prop_tab_mois_graph(dept, annee):
    mois = df["prop_date"].dt.month.dropna().unique()
    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])
    
    #fig = go.Figure(data= [
        #go.Bar(name='Accords CAL', x=list_mois, y= effectifs_accord),
        #go.Bar(name='Logements restitués', x=list_mois, y= effectifs_restitue ),
        #go.Bar(name='En cours ou attente CAL', x=list_mois, y= effectifs_encours )
     #])
    #fig.update_layout(barmode='stack')
    #return fig
    traces = [go.Bar(x=list_mois,
                    y=[accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)],
                     name="ACCORD CAL"),

             go.Bar(x=list_mois,
                    y=[restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)], 
                    name="RESTITUE LOGEMENT"),
             go.Bar(x=list_mois,
                    y=[encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)],
                    name="EN COURS ")]      
    return {"data": traces,
            'layout': go.Layout(
                            title='Propositions reçues en ' + str(annee),
                            barmode='stack'
                        )}
   

##############################################################Tableau N° 5 ############################################################################################
@app.callback(Output("statut_prop_tab_restitues",'children'), [Input("annee",'value')])
def statut_prop_tab_restitues(annee):

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )

############################################################## Page baux signés #######################################################################
############################################################ TABLEAU N°1 ################################################################################

@app.callback(Output("baux_signees_mensuel_tab",'children'), [Input("annee",'value')])
def baux_signees_mensuel_tab(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    effectifs_n = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois) ]
    effectifs_n = [x if x !=0 else np.nan for x in effectifs_n]

    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    effectifs_n_1 = [df[(df["Date d'effet du bail"].dt.year == annee-1) & (df["Date d'effet du bail"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois) ]
    effectifs_n_1 = [x if x !=0 else np.nan for x in effectifs_n_1]

    cumuls_n_1 = list(accumulate(effectifs_n_1))
    moyenne_effectifs_1 = np.nanmean(effectifs_n_1)

    columns = [
        {'name':["Evolution Mensuel"], "id": "mois"},
        {'name':["Année"+" "+str(annee),"Effectifs"], "id": "effectifs_annee"},
        {'name':["Année"+" "+str(annee), "Cumul Annuel"], "id": 'cumul_annee'},
        {'name':["Année"+" "+str(annee-1), "Effectifs"], "id": 'effectifs_annee-1'},
        {'name':["Année"+" "+str(annee-1), "Cumul Annuel"], "id": 'cumul_annee-1'},
        {'name':["Evolution annuel (" + str(annee) + "-" + str(annee -1) + ")",""], 'id': 'evolution'}
    ]
    data = [
            {'mois': lm,
            'effectifs_annee': val_eff,
            'cumul_annee': c,
            'effectifs_annee-1': val_eff_1,
            'cumul_annee-1': c1,
            'evolution': str(round(((c - c1)/c)*100, 2)) + "%"
            } for lm, val_eff, val_eff_1, c, c1 in zip(list_mois, effectifs_n, effectifs_n_1, cumuls_n, cumuls_n_1)
        ]
    data.append(
        {   'Evolution Mensuel': 'TOTAL',
            'effectifs_annee': 'Moy: ' + str(round(moyenne_effectifs)),
            'cumul_annee': sum(effectifs_n),
            'effectifs_annee-1': 'Moy: ' + str(round(moyenne_effectifs_1)),
            'cumul_annee-1':  sum(effectifs_n_1)
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectifs_annee','cumul_annee','effectifs_annee-1','cumul_annee-1','evolution']
        ] ,
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_signees_mensuel_graph", 'figure'), [Input("annee",'value')])
def baux_signees_mensuel_graph(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    traces = [
        go.Bar( x= list_mois,
                y = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Baux signées " + str(annee)
                ),
        go.Bar (x= list_mois,
                y = [df[(df["Date d'effet du bail"].dt.year == annee-1) & (df["Date d'effet du bail"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Baux signées " + str(annee-1) 
                )
    ]
    figure = {'data': traces, 'layout': go.Layout( title= "LES BAUX SIGNEES EN" + str(annee) + " et " + str(annee - 1))}
    return figure
###################################################################### TABLEAU N° 2 ##########################################################################
@app.callback(Output("bpi_mensuel_tab",'children'), [Input("annee",'value')])
def bpi_mensuel_tab(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
   
    #df_bpi = df.loc[df.BPI == 'Oui']
    #df_bpi_IRF = df.loc[df.BPI == 'Oui(IRF)']
    
    bpi_m_G = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m ) & (df['BPI'] !='Non')]["BPI"].count() for m in sorted(mois) ]
    bpi_m_G =  [x if x != 0 else np.nan for x in bpi_m_G]
    cumuls_m_G = list(accumulate(bpi_m_G))
    moyenne_effectifs_m_G = np.nanmean(bpi_m_G)

    bpi_p_G = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m) & (df['BPI'] !='Non')]["Nb de personnes relogées"].sum() for m in sorted(mois) ]
    bpi_p_G =  [x if x !=0 else np.nan for x in bpi_p_G]
    cumuls_p_G = list(accumulate(bpi_p_G))
    moyenne_effectifs_p_G = np.nanmean(bpi_p_G)

    bpi_m_IRF = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m) & (df['BPI'] =='Oui(IRF)')]["BPI"].count() for m in sorted(mois) ]
    bpi_m_IRF =  [x if x !=0 else np.nan for x in bpi_m_IRF]
    cumuls_m_IRF = list(accumulate(bpi_m_IRF))
    moyenne_effectifs_m_IRF = np.nanmean(bpi_m_IRF)

    bpi_p_IRF = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["Date d'effet du bail"].dt.month == m) & (df['BPI'] =='Oui(IRF)')]["Nb de personnes relogées"].sum() for m in sorted(mois) ]
    bpi_p_IRF =  [x if x !=0 else np.nan for x in bpi_p_IRF]
    cumuls_p_IRF = list(accumulate(bpi_p_IRF))
    moyenne_effectifs_p_IRF = np.nanmean(bpi_p_IRF)

    columns = [
        {'name':["Evolution Mensuel des baux"], "id": "mois"},
        {'name':["BPI","Global","Nb ménages"], "id": "bpi_m_G"},
        {'name':["BPI","Global","Nb pers"], "id": "bpi_p_G"},
        {'name':["BPI","Dont mission IRF","Nb ménages"], "id": "bpi_m_IRF"},
        {'name':["BPI","Dont mission IRF","Nb pers"], "id":"bpi_p_IRF"},
        {'name':["Cumul annuel BPI","Global","Nb ménages"], "id":"cumuls_m_G"},
        {'name':["Cumul annuel BPI","Global","Nb pers"], "id":"cumuls_p_G"},
        {'name':["Cumul annuel BPI","Dont mission IRF","Nb ménages"], "id":"cumuls_m_IRF"},
        {'name':["Cumul annuel BPI","Dont mission IRF","Nb pers"], "id":"cumuls_p_IRF"}
    ]
    data = [
            {'mois': mois,
            'bpi_m_G': bpi_effectifs_m_G,
            'bpi_p_G': bpi_effectifs_p_G,
            'bpi_m_IRF': IRF_effectifs_m_G,
            'bpi_p_IRF': IRF_effectifs_p_G,
            'cumuls_m_G': bpi_cumuls_m_G,
            'cumuls_p_G': bpi_cumuls_p_G,
            'cumuls_m_IRF': IRF_cumuls_m_G,
            'cumuls_p_IRF': IRF_cumuls_p_G,           
            } for mois, bpi_effectifs_m_G,bpi_effectifs_p_G,IRF_effectifs_m_G,IRF_effectifs_p_G,bpi_cumuls_m_G,bpi_cumuls_p_G,IRF_cumuls_m_G,IRF_cumuls_p_G,  in zip(list_mois, bpi_m_G, bpi_p_G, bpi_m_IRF,bpi_p_IRF, cumuls_m_G, cumuls_p_G, cumuls_m_IRF, cumuls_p_IRF )
        ]
    data.append(
        {   'Evolution Mensuel': 'TOTAL',
            'bpi_m_G': 'Moy: ' + str(round(moyenne_effectifs_m_G)),
            'bpi_p_G': 'Moy: ' + str(round(moyenne_effectifs_p_G)),
            'bpi_m_IRF': 'Moy: ' + str(round(moyenne_effectifs_m_IRF)),
            'bpi_p_IRF': 'Moy: ' + str(round(moyenne_effectifs_p_IRF)),
            'cumuls_m_G': 'TOTAL: ' + str(cumuls_m_G[-1]),
            'cumuls_p_G':  str(cumuls_p_G[-1]),  
            'cumuls_p_IRF':  str(cumuls_p_IRF[-1]), 
            'cumuls_m_IRF':  str(cumuls_m_IRF[-1]),
        }
    )     
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [ {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['bpi_m_G','bpi_p_G','bpi_m_IRF','bpi_p_IRF','cumuls_m_G', 'cumuls_p_G','cumuls_p_IRF','cumuls_m_IRF']
        ] ,
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
###################################################################### TABLEAU N° 3 ##########################################################################
@app.callback(Output("bpi_departement_tab", 'children'), [Input("annee","value")])
def bpi_departement_tab(annee):
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))
    bpi_n = [df[(df["Date d'effet du bail"].dt.year == annee) & (df['prop_dpt'] == departement) & (df['BPI'] !='Non')]['BPI'].count() for departement in departements]
                            
    bpi_irf = [df[(df["Date d'effet du bail"].dt.year == annee) & (df['prop_dpt'] == departement) & (df['BPI'] == 'Oui(IRF)')]['BPI'].count() for departement in departements]  
                                                 
    
    columns = [
        {'name': ["Détail par département"], "id" : "departements"},
        {'name': ["Nb de BPI "+" "+str(annee)], "id": 'bpi_annee'},
        {'name': ["Dont mission IRF "+" "+str(annee)], "id": 'bpi_irf_annee'},
        ]
    data = [
                {
                'departements': departements,
                'bpi_annee': bpi_n,
                'bpi_irf_annee': bpi_irf,
                } for departements, bpi_n, bpi_irf in zip(departements, bpi_n, bpi_irf)     
    ]
    data.append(
        {
            'departements' : 'TOTAUX',
            'bpi_annee': sum(bpi_n),
            'bpi_irf_annee': sum(bpi_irf) 
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'departements'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['bpi_annee','bpi_irf_annee']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
###############################################################Tableau N° 4 ##########################################################################
@app.callback(Output("baux_collecteur_tab", 'children'), [Input("annee","value")])
def baux_collecteur_tab(annee):
    collecteurs = list(df["prop_collecteur"].dropna().unique())
    
    Baux_collecteur_n = [df[(df["Date d'effet du bail"].dt.year == annee) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs]
                            
    Baux_collecteur_n_1 = [df[(df["Date d'effet du bail"].dt.year == annee-1) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs] 
                                                   
    
    columns = [
        {'name': ["Détail par collecteurs"], "id" : "collecteur"},
        {'name': ["Année"+" "+str(annee) + " ", "Rappel de l'objectif"], "id": 'objectif_annee'},
        {'name': ["Année"+" "+str(annee) + " ", "Baux signés"], "id": 'baux_collecteur_annee'},
        {'name': ["Année"+" "+str(annee-1) + " ", "Rappel de l'objectif"], "id": 'objectif_annee_1'},
        {'name': ["Année"+" "+str(annee-1) + " ", "Baux signés"], "id": 'baux_collecteur_annee_1'},
        ]
    data = [
                {
                'collecteur': collecteur,
                'objectif_annee': '-',
                'baux_collecteur_annee': baux_coll_n,
                'objectif_annee_1': '-',
                'baux_collecteur_annee_1': baux_coll_n_1,
                } for collecteur, baux_coll_n, baux_coll_n_1 in zip(collecteurs, Baux_collecteur_n, Baux_collecteur_n_1)     
    ]
    data.append(
        {
            'collecteur' : 'TOTAUX',
            'objectif_annee': '-',
            'baux_collecteur_annee': sum(Baux_collecteur_n),
            'objectif_annee_1': '-',
            'baux_collecteur_annee_1': sum(Baux_collecteur_n_1) 
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'collecteur'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                         {'if': {'column_id': c},
                          'textAlign':'center'
                         } for c in ['objectif_annee','baux_collecteur_annee','objectif_annee_1','baux_collecteur_annee_1']
                    ] ,
                       style_header = {
                         'backgroundColor': 'rgb(230, 230, 230)',
                         'fontWeight' : 'bold',
                         'whiteSpace':'normal',
                         'textAlign':'center'
        }
    )
@app.callback(Output("baux_collecteur_graph", 'figure'), [Input("annee",'value')])
def baux_collecteur_graph(annee):
    collecteurs = list(df["prop_collecteur"].dropna().unique())
    traces = [
        go.Bar(x= collecteurs,
                y= [df[(df["Date d'effet du bail"].dt.year == annee) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs],
                name= "Baux signées " + str(annee)
                ),
        go.Bar(x= collecteurs,
                y= [df[(df["Date d'effet du bail"].dt.year == annee-1) & (df['prop_collecteur'] == collecteur)]['prop_collecteur'].count() for collecteur in collecteurs],
                name= "Baux signées " + str(annee-1)
                )        
    ]
    figure = {'data': traces, 'layout': go.Layout( title= "LES BAUX SIGNEES PAR COLLECTEURS " + str(annee) + " et " + str(annee - 1))}
    return figure

############################################################## TABLEAU N°5 ################################################################################  
@app.callback(Output("baux_departement_tab", 'children'), [Input("annee","value")])
def baux_departement_tab(annee):
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))
    #collecteurs = list(df["prop_collecteur"].str.upper().dropna().unique())
    
    baux_dept_Aliance = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-ALIANCE")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Amallia = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-AMALLIA")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Astria = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-ASTRIA")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Cilgere = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-CILGERE")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_GIC = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-GIC")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Logeo = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-LOGEO")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Procilia = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-PROCILIA")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]
    baux_dept_Solendi = [df[(df["Date d'effet du bail"].dt.year == annee) & (df["prop_dpt"] == departement) & (df["prop_collecteur"].str.upper() == "EX-SOLENDI")]["prop_collecteur"].str.upper().count() for departement, collecteur  in zip(departements, collecteurs)]  
    
    columns = [
        {'name': ["Détail par département"], "id" : "departement"},
        {'name': ["Ex-Aliance"], "id": 'baux_dept_Aliance'},
        {'name': ["Ex-Amallia"], "id": 'baux_dept_Amallia'},
        {'name': ["Ex-Astria"], "id": 'baux_dept_Astria'},
        {'name': ["Ex-Cilgere"], "id": 'baux_dept_Cilgere'},
        {'name': ["Ex-GIC"], "id": 'baux_dept_GIC'},
        {'name': ["Ex-Logeo"], "id": 'baux_dept_Logeo'},
        {'name': ["Ex-Procilia"], "id": 'baux_dept_Procilia'},
        {'name': ["Ex-Solendi"], "id": 'baux_dept_Solendi'},
        ]
    data = [
                {
                'departement': departement,
                'baux_dept_Aliance': baux_DPT_Aliance,
                'baux_dept_Amallia': baux_DPT_Amallia,
                'baux_dept_Astria': baux_DPT_Astria,
                'baux_dept_Cilgere': baux_DPT_Cilgere,
                'baux_dept_GIC': baux_DPT_GIC,
                'baux_dept_Logeo': baux_DPT_Logeo,
                'baux_dept_Procilia': baux_DPT_Procilia,
                'baux_dept_Solendi': baux_DPT_Solendi,

                } for departement,baux_DPT_Aliance,baux_DPT_Amallia,baux_DPT_Astria,baux_DPT_Cilgere,baux_DPT_GIC,baux_DPT_Logeo,baux_DPT_Procilia,baux_DPT_Solendi  in zip(departements,baux_dept_Aliance,baux_dept_Amallia,baux_dept_Astria,baux_dept_Cilgere,baux_dept_GIC,baux_dept_Logeo,baux_dept_Procilia,baux_dept_Solendi)     
    ]
    data.append(
        {
            'departement' :'TOTAUX',
            'baux_dept_Aliance': sum(baux_dept_Aliance),
            'baux_dept_Amallia': sum(baux_dept_Amallia),
            'baux_dept_Astria': sum(baux_dept_Astria),
            'baux_dept_Cilgere': sum(baux_dept_Cilgere),
            'baux_dept_GIC': sum(baux_dept_GIC),
            'baux_dept_Logeo': sum(baux_dept_Logeo),
            'baux_dept_Procilia': sum(baux_dept_Procilia),
            'baux_dept_Solendi': sum(baux_dept_Solendi),
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'departement'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                          'textAlign':'center'
                         } for c in ['baux_dept_Aliance','baux_dept_Amallia','baux_dept_Astria','baux_dept_Cilgere','baux_dept_GIC','baux_dept_Logeo','baux_dept_Procilia','baux_dept_Solendi']
                    ] ,
                       style_header = {
                         'backgroundColor': 'rgb(230, 230, 230)',
                         'fontWeight' : 'bold',
                         'whiteSpace':'normal',
                         'textAlign':'center'
                        }
    )
############################################################# Page ATTRIBUTIONS  #######################################################################
############################################################ TABLEAU N°1 ################################################################################
@app.callback(Output("attributions_mensuel_tab",'children'), [Input("annee",'value')])
def attributions_mensuel_tab(annee):
    mois = df["Date CAL"].dropna().dt.month.unique()
    effectifs_n = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m)]["Date CAL"].count() for m in sorted(mois) ]
    effectifs_n = [x if x !=0 else np.nan for x in effectifs_n]

    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    effectifs_n_1 = [df[(df["Date CAL"].dt.year == annee-1) & (df["Date CAL"].dt.month == m)]["Date CAL"].count() for m in sorted(mois) ]
    effectifs_n_1 = [x if x !=0 else np.nan for x in effectifs_n_1]

    cumuls_n_1 = list(accumulate(effectifs_n_1))
    moyenne_effectifs_1 = np.nanmean(effectifs_n_1)

    columns = [
        {'name':["Evolution Mensuel"], "id": "mois"},
        {'name':["Attribution"+" "+str(annee),"Effectifs"], "id": "effectifs_annee"},
        {'name':["Attribution"+" "+str(annee), "Cumul Annuel"], "id": 'cumul_annee'},
        {'name':["Attribution"+" "+str(annee-1), "Effectifs"], "id": 'effectifs_annee-1'},
        {'name':["Attribution"+" "+str(annee-1), "Cumul Annuel"], "id": 'cumul_annee-1'},
        {'name':["Evolution annuel (" + str(annee) + "-" + str(annee -1) + ")",""], 'id': 'evolution'}
    ]
    data = [
            {'mois': lm,
            'effectifs_annee': val_eff,
            'cumul_annee': c,
            'effectifs_annee-1': val_eff_1,
            'cumul_annee-1': c1,
            'evolution': str(round(((c - c1)/c)*100, 2)) + "%"
            } for lm, val_eff, val_eff_1, c, c1 in zip(list_mois, effectifs_n, effectifs_n_1, cumuls_n, cumuls_n_1)
        ]
    data.append(
        {   'Evolution Mensuel': 'TOTAL',
            'effectifs_annee': 'Moy: ' + str(round(moyenne_effectifs)),
            'cumul_annee': 'TOTAL: ' + str(cumuls_n[-1]),
            'effectifs_annee-1': 'Moy: ' + str(round(moyenne_effectifs_1)),
            'cumul_annee-1': 'TOTAL: ' + str(cumuls_n_1[-1])
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectifs_annee','cumul_annee','effectifs_annee-1','cumul_annee-1','evolution']
        ] ,
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("attributions_mensuel_graph", 'figure'), [Input("annee",'value')])
def attributions_mensuel_graph(annee):
    mois = df["Date CAL"].dropna().dt.month.unique()
    traces = [
        go.Bar( x= list_mois,
                y = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Attributions " + str(annee)
                ),
        go.Bar (x= list_mois,
                y = [df[(df["Date CAL"].dt.year == annee-1) & (df["Date CAL"].dt.month == m)]["prop_collecteur"].count() for m in sorted(mois)],
                name= "Attributions " + str(annee-1) 
                )
    ]
    figure = {'data': traces, 'layout': go.Layout( title= "LES ATTRIBUTIONS EN" + str(annee) + " et " + str(annee - 1))}
    return figure
############################################################Tableau N° 2 ##############################################################################
@app.callback(Output("attributions_mensuel_tab_bpi",'children'), [Input("annee",'value')])
def attributions_mensuel_tab_bpi(annee):
    mois = df["Date CAL"].dropna().dt.month.unique()  
    #df_bpi = df.loc[df.BPI == 'Oui']
    #df_bpi_IRF = df.loc[df.BPI == 'Oui(IRF)']
    
    bpi_m_G = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m ) & (df['BPI'] !='Non')]["BPI"].count() for m in sorted(mois) ]
    bpi_m_G =  [x if x != 0 else np.nan for x in bpi_m_G]
    cumuls_m_G = list(accumulate(bpi_m_G))
    moyenne_effectifs_m_G = np.nanmean(bpi_m_G)

    bpi_p_G = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] !='Non')]["Nb de personnes relogées"].sum() for m in sorted(mois) ]
    bpi_p_G =  [x if x !=0 else np.nan for x in bpi_p_G]
    cumuls_p_G = list(accumulate(bpi_p_G))
    moyenne_effectifs_p_G = np.nanmean(bpi_p_G)

    bpi_m_IRF = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] =='Oui(IRF)')]["BPI"].count() for m in sorted(mois) ]
    bpi_m_IRF =  [x if x !=0 else np.nan for x in bpi_m_IRF]
    cumuls_m_IRF = list(accumulate(bpi_m_IRF))
    moyenne_effectifs_m_IRF = np.nanmean(bpi_m_IRF)

    bpi_p_IRF = [df[(df["Date CAL"].dt.year == annee) & (df["Date CAL"].dt.month == m) & (df['BPI'] =='Oui(IRF)')]["Nb de personnes relogées"].sum() for m in sorted(mois) ]
    bpi_p_IRF =  [x if x !=0 else np.nan for x in bpi_p_IRF]
    cumuls_p_IRF = list(accumulate(bpi_p_IRF))
    moyenne_effectifs_p_IRF = np.nanmean(bpi_p_IRF)

    columns = [
        {'name':["Evolution Mensuel des baux"], "id": "mois"},
        {'name':["BPI","Global","Nb ménages"], "id": "bpi_m_G"},
        {'name':["BPI","Global","Nb pers"], "id": "bpi_p_G"},
        {'name':["BPI","Dont mission IRF","Nb ménages"], "id": "bpi_m_IRF"},
        {'name':["BPI","Dont mission IRF","Nb pers"], "id":"bpi_p_IRF"},
        {'name':["Cumul annuel BPI","Global","Nb ménages"], "id":"cumuls_m_G"},
        {'name':["Cumul annuel BPI","Global","Nb pers"], "id":"cumuls_p_G"},
        {'name':["Cumul annuel BPI","Dont mission IRF","Nb ménages"], "id":"cumuls_m_IRF"},
        {'name':["Cumul annuel BPI","Dont mission IRF","Nb pers"], "id":"cumuls_p_IRF"}
    ]
    data = [
            {'mois': mois,
            'bpi_m_G': bpi_effectifs_m_G,
            'bpi_p_G': bpi_effectifs_p_G,
            'bpi_m_IRF': IRF_effectifs_m_G,
            'bpi_p_IRF': IRF_effectifs_p_G,
            'cumuls_m_G': bpi_cumuls_m_G,
            'cumuls_p_G': bpi_cumuls_p_G,
            'cumuls_m_IRF': IRF_cumuls_m_G,
            'cumuls_p_IRF': IRF_cumuls_p_G,           
            } for mois, bpi_effectifs_m_G,bpi_effectifs_p_G,IRF_effectifs_m_G,IRF_effectifs_p_G,bpi_cumuls_m_G,bpi_cumuls_p_G,IRF_cumuls_m_G,IRF_cumuls_p_G,  in zip(list_mois, bpi_m_G, bpi_p_G, bpi_m_IRF,bpi_p_IRF, cumuls_m_G, cumuls_p_G, cumuls_m_IRF, cumuls_p_IRF )
        ]
    data.append(
        {   'Evolution Mensuel': 'TOTAL',
            'bpi_m_G': 'Moy: ' + str(round(moyenne_effectifs_m_G)),
            'bpi_p_G': 'Moy: ' + str(round(moyenne_effectifs_p_G)),
            'bpi_m_IRF': 'Moy: ' + str(round(moyenne_effectifs_m_IRF)),
            'bpi_p_IRF': 'Moy: ' + str(round(moyenne_effectifs_p_IRF)),
            'cumuls_m_G': 'TOTAL: ' + str(cumuls_m_G[-1]),
            'cumuls_p_G':  str(cumuls_p_G[-1]),  
            'cumuls_p_IRF':  str(cumuls_p_IRF[-1]), 
            'cumuls_m_IRF':  str(cumuls_m_IRF[-1]),
        }
    )     
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [ {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['bpi_m_G','bpi_p_G','bpi_m_IRF','bpi_p_IRF','cumuls_m_G', 'cumuls_p_G','cumuls_p_IRF','cumuls_m_IRF']
        ] ,
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################Tableau N° 3 ##############################################################################
@app.callback(Output("attributions_mensuel_tab_bpi_dep", 'children'), [Input("annee","value")])
def attributions_mensuel_tab_bpi_dep(annee):
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))
    bpi_n = [df[(df["Date CAL"].dt.year == annee) & (df['prop_dpt'] == departement) & (df['BPI'] !='Non')]['BPI'].count() for departement in departements]
                            
    bpi_irf = [df[(df["Date CAL"].dt.year == annee) & (df['prop_dpt'] == departement) & (df['BPI'] == 'Oui(IRF)')]['BPI'].count() for departement in departements]  
                                                 
    
    columns = [
        {'name': ["Détail par département"], "id" : "departements"},
        {'name': ["Nb de BPI "+" "+str(annee)], "id": 'bpi_annee'},
        {'name': ["Dont mission IRF "+" "+str(annee)], "id": 'bpi_irf_annee'},
        ]
    data = [
                {
                'departements': departements,
                'bpi_annee': bpi_n,
                'bpi_irf_annee': bpi_irf,
                } for departements, bpi_n, bpi_irf in zip(departements, bpi_n, bpi_irf)     
    ]
    data.append(
        {
            'departements' : 'TOTAUX',
            'bpi_annee': sum(bpi_n),
            'bpi_irf_annee': sum(bpi_irf) 
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'departements'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['bpi_annee','bpi_irf_annee']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )

############################################################# Détails propostions #######################################################################
############################################################ TABLEAU N°1 #########################################################################################
@app.callback(Output("proposition_dept", 'children'), [Input("annee","value")])
def proposition_dept(annee):
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    effective_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_dpt'] == departement)]['prop_dpt'].count() for departement in departements]                            
    effective_n_1 = [df[(df["prop_date"].dt.year == annee-1) & (df['prop_dpt'] == departement) ]['prop_dpt'].count() for departement in departements]  
    effective_n_2 = [df[(df["prop_date"].dt.year == annee-2) & (df['prop_dpt'] == departement) ]['prop_dpt'].count() for departement in departements] 

    pourcentage_effective_n = [round((x / sum(effective_n)) * 100, 2) for x in effective_n]
    pourcentage_effective_n_1 = [round((x / sum(effective_n_1)) * 100, 2) for x in effective_n_1]
    pourcentage_effective_n_2 = [round((x / sum(effective_n_2)) * 100, 2) for x in effective_n_2]
    columns = [
        {'name': ["Ensemble des propositions"], "id" : "departements"},
        {'name': ["Année "+" "+str(annee)], "id": 'effective_n'},
        {'name': ["Année "+" "+str(annee)], "id": 'pourcentage_effective_n' },
        {'name': ["Année "+" "+str(annee-1)], "id": 'effective_n_1'},
        {'name': ["Année "+" "+str(annee-1)], "id": 'pourcentage_effective_n_1'},
        {'name': ["Année "+" "+str(annee-2)], "id": 'effective_n_2'},
        {'name': ["Année "+" "+str(annee-2)], "id": 'pourcentage_effective_n_2'},  
        ]
    data = [
                {
                'departements': departements,
                'effective_n': nb_n,
                'pourcentage_effective_n': pourcen_n , 
                'effective_n_1': nb_n_1,
                'pourcentage_effective_n_1': pourcen_n_1,
                'effective_n_2': nb_n_2,
                'pourcentage_effective_n_2': pourcen_n_2,
                } for departements, nb_n,pourcen_n,nb_n_1,pourcen_n_1,nb_n_2,pourcen_n_2 in zip(departements, effective_n,pourcentage_effective_n, effective_n_1,pourcentage_effective_n_1, effective_n_2,pourcentage_effective_n_2)     
    ]
    data.append(
        {
            'departements' : 'TOTAUX',
            'effective_n': sum(effective_n) ,
            'pourcentage_effective_n': round(sum(pourcentage_effective_n)),
            'effective_n_1': sum(effective_n_1),
            'pourcentage_effective_n_1': sum(pourcentage_effective_n_1), 
            'effective_n_2': sum(effective_n_2),
            'pourcentage_effective_n_2': sum(pourcentage_effective_n_2),
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'departements'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['effective_n','pourcentage_effective_n','effective_n_1','pourcentage_effective_n_1','effective_n_2','pourcentage_effective_n_2']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################ TABLEAU N°2 #########################################################################################
@app.callback(Output("proposition_dept_idf",'children'), [Input("annee","value")])
def proposition_dept_idf(annee):
    zones = ['Paris', 'Petite Couronne', 'Grande Couronne']
    paris = [75]
    petite_couronne = [92, 93, 94] 
    grande_couronne = [77, 78, 91, 95]

    # On fait toujours appel a notre fonction qui recupere les donnees
    def get_data(annee, list_departements):
        return df[(df["prop_date"].dt.year == annee) & (df['prop_dpt'].isin(list_departements))]["prop_dpt"].count()

    columns = [
                {'name': "Zones", "id" : "cumuls"},
                {'name': str(annee), "id": 'nb_annee'},
                {'name': str(annee-1), "id": 'nb_annee-1'},
                {'name': str(annee-2), "id": 'nb_annee-2'},
                ]

    data = [
        {
            'cumuls': zone,
            'nb_annee': get_data(annee, liste_d),
            'nb_annee-1': get_data(annee - 1, liste_d),
            'nb_annee-2': get_data(annee - 2, liste_d),
        } for zone, liste_d in zip(zones, [paris, petite_couronne, grande_couronne])
    ]
    
    data.append(
        {
            'cumuls' : 'TOTAL',
            'nb_annee': sum([get_data(annee, liste_d) for liste_d in [paris, petite_couronne, grande_couronne]]),
            'nb_annee-1': sum([get_data(annee - 1, liste_d) for liste_d in [paris, petite_couronne, grande_couronne]]),
            'nb_annee-2': sum([get_data(annee - 2, liste_d) for liste_d in [paris, petite_couronne, grande_couronne]])
        }
    )

    return dash_table.DataTable(
        columns = columns,

        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'cumuls'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)'
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['nb_annee', 'nb_annee-1', 'nb_annee-2']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal'
        }
    )
@app.callback(Output("proposition_dept_idf_graph", 'figure'), [Input("annee",'value')])
def proposition_dept_idf_graph(annee):
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))
    liste_dpt = [ "Paris","Petite couronne","Grande couronne" ]

    colonnes = liste_dpt
    labels = colonnes
    values = [df[(df["prop_date"].dt.year == annee) & (df['prop_dpt'] == departement)]['prop_dpt'].count() for departement in departements]
    
    traces = [
        go.Pie(labels= labels, values= values)
    ]
    return {
        'data': traces,
        'layout': go.Layout(
            title= "Repartition par département Année "  + str(annee),
            legend_orientation= 'v'
        )
    }
######################################################################## Tableau N° 3 #################################################################
@app.callback(Output("proposition_dept_cal",'children'), [Input("annee",'value')])
def proposition_dept_cal(annee):
    
    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
######################################################################## Tableau N° 4 #################################################################
@app.callback(Output("proposition_dept_taux",'children'), [Input("annee",'value')])
def proposition_dept_taux(annee):

    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    effectifs_accord_n = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue_n = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    N=[effectifs_accord_n[i]+effectifs_restitue_n[i] for i in range(len(effectifs_accord_n))]
    taux_transf_n = [((x / N) * 100) for x in effectifs_accord_n]
    with np.errstate(divide='ignore', invalid='ignore'):
        taux_transf_n = [((x / N) * 100) for x in effectifs_accord_n]
        taux_transf_n = np.true_divide(effectifs_accord_n,effectifs_restitue_n)
        taux_transf_n[taux_transf_n == np.inf] = 0 
        taux_transf_n = np.nan_to_num(taux_transf_n)

    effectifs_accord_n_1 = [accord_t[(accord_t["prop_date"].dt.year == annee-1) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue_n_1 = [restitue_t[(restitue_t["prop_date"].dt.year == annee-1) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    N_1=[effectifs_accord_n_1[i]+effectifs_restitue_n_1[i] for i in range(len(effectifs_accord_n_1))]
    taux_transf_n_1 = [((x / N_1) * 100) for x in effectifs_accord_n_1]
    with np.errstate(divide='ignore', invalid='ignore'):
        taux_transf_n_1 = [((x / N_1) * 100) for x in effectifs_accord_n_1]
        taux_transf_n_1 = np.true_divide(effectifs_accord_n_1,effectifs_restitue_n_1)
        taux_transf_n_1[taux_transf_n_1 == np.inf] = 0 
        taux_transf_n_1 = np.nan_to_num(taux_transf_n_1)
  

    effectifs_accord_n_2 = [accord_t[(accord_t["prop_date"].dt.year == annee-2) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue_n_2 = [restitue_t[(restitue_t["prop_date"].dt.year == annee-2) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    N_2=[effectifs_accord_n_2[i]+effectifs_restitue_n_2[i] for i in range(len(effectifs_accord_n_2))]
    taux_transf_n_2 = [((x / N_2) * 100) for x in effectifs_accord_n_2]
    with np.errstate(divide='ignore', invalid='ignore'):
        taux_transf_n_2 = [((x / N_2) * 100) for x in effectifs_accord_n_2]
        taux_transf_n_2 = np.true_divide(effectifs_accord_n_2,effectifs_restitue_n_2)
        taux_transf_n_2[taux_transf_n_2 == np.inf] = 0 
        taux_transf_n_2 = np.nan_to_num(taux_transf_n_2)
  
     
    columns = [
        {'name':["Taux de transformation "], "id": "dpt"}, 
        {'name': ["Année" + " " + str(annee) ], "id": 'taux_annee'},
        {'name': ["Année" + " " + str(annee-1) ], "id": 'taux_annee_1'},
        {'name': ["Année" + " " + str(annee-2) ], "id": 'taux_annee_2'},
    ]
    data = [
            {'dpt': dpt,
            'taux_annee': tx_transf_n,   
            'taux_annee_1': tx_transf_n_1,  
            'taux_annee_2': tx_transf_n_2,       
            } for dpt, tx_transf_n, tx_transf_n_1, tx_transf_n_2 in zip(departements,taux_transf_n, taux_transf_n_1, taux_transf_n_2 )
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'taux_annee': sum(taux_transf_n),
            'taux_annee_1': sum(taux_transf_n_1),  
            'taux_annee_2': sum(taux_transf_n_2),       
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['tx_transf_n','tx_transf_n_1','tx_transf_n_2']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )

######################################################################## Tableau N° 5 #################################################################
@app.callback(Output("proposition_dept_cal_idf",'children'), [Input("annee",'value')])
def proposition_dept_cal_idf(annee):
    liste_dpt = [ "Paris","Petite couronne","Grande couronne" ]
    #paris = [75]
    #petite_couronne = [92, 93, 94] 
    #grande_couronne = [77, 78, 91, 95]

    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(liste_dpt,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
######################################################################## Tableau N° 6 #################################################################
@app.callback(Output("proposition_typo", 'children'), [Input("annee","value")])
def proposition_typo(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    effective_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typologie)]['prop_dpt'].count() for typologie in typologies]                            
    effective_n_1 = [df[(df["prop_date"].dt.year == annee-1) & (df['prop_typo'] == typologie) ]['prop_dpt'].count() for typologie in typologies]  
    effective_n_2 = [df[(df["prop_date"].dt.year == annee-2) & (df['prop_typo'] == typologie) ]['prop_dpt'].count() for typologie in typologies] 

    pourcentage_effective_n = [round((x / sum(effective_n)) * 100, 2) for x in effective_n]
    pourcentage_effective_n_1 = [round((x / sum(effective_n_1)) * 100, 2) for x in effective_n_1]
    pourcentage_effective_n_2 = [round((x / sum(effective_n_2)) * 100, 2) for x in effective_n_2]
    columns = [
        {'name': ["Ensemble des propositions"], "id" : "typologies"},
        {'name': ["Année "+" "+str(annee)], "id": 'effective_n'},
        {'name': ["Année "+" "+str(annee)], "id": 'pourcentage_effective_n' },
        {'name': ["Année "+" "+str(annee-1)], "id": 'effective_n_1'},
        {'name': ["Année "+" "+str(annee-1)], "id": 'pourcentage_effective_n_1'},
        {'name': ["Année "+" "+str(annee-2)], "id": 'effective_n_2'},
        {'name': ["Année "+" "+str(annee-2)], "id": 'pourcentage_effective_n_2'},  
        ]
    data = [
                {
                'typologies': typologies,
                'effective_n': nb_n,
                'pourcentage_effective_n': pourcen_n , 
                'effective_n_1': nb_n_1,
                'pourcentage_effective_n_1': pourcen_n_1,
                'effective_n_2': nb_n_2,
                'pourcentage_effective_n_2': pourcen_n_2,
                } for typologies, nb_n,pourcen_n,nb_n_1,pourcen_n_1,nb_n_2,pourcen_n_2 in zip(typologies, effective_n,pourcentage_effective_n, effective_n_1,pourcentage_effective_n_1, effective_n_2,pourcentage_effective_n_2)     
    ]
    data.append(
        {
            'typologies' : 'TOTAUX',
            'effective_n': sum(effective_n) ,
            'pourcentage_effective_n': round(sum(pourcentage_effective_n)),
            'effective_n_1': sum(effective_n_1),
            'pourcentage_effective_n_1': sum(pourcentage_effective_n_1), 
            'effective_n_2': sum(effective_n_2),
            'pourcentage_effective_n_2': sum(pourcentage_effective_n_2),
        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['effective_n','pourcentage_effective_n','effective_n_1','pourcentage_effective_n_1','effective_n_2','pourcentage_effective_n_2']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
######################################################################## Tableau N° 7 ###################################################################
@app.callback(Output("proposition_typo_cal",'children'), [Input("annee",'value')])
def proposition_typo_cal(annee):
    
    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
######################################################################## Tableau N° 8 ###################################################################
@app.callback(Output("proposition_typo_loyer", 'children'), [Input("annee","value")])
def proposition_typo_loyer(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())

    effectifs_n = [df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typologie)]['prop_typo'].count() for typologie in typologies]                            
    effectifs_n_1 = [df[(df["prop_date"].dt.year == annee-1) & (df['prop_typo'] == typologie) ]['prop_typo'].count() for typologie in typologies]  
    effectifs_n_2 = [df[(df["prop_date"].dt.year == annee-2) & (df['prop_typo'] == typologie) ]['prop_typo'].count() for typologie in typologies] 

    loyermoyen_n =  [df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typo)]['prop_loyer cc'].sum()/df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_n = [x if x !=0 else np.nan for x in loyermoyen_n] 
    loyermoyen_n = [round(num,0)  for num in loyermoyen_n] 
    moyenne_loyermoyen_n = np.nanmean(loyermoyen_n)

    loyermoyen_n_1 =  [df[(df["prop_date"].dt.year == annee-1) & (df['prop_typo'] == typo)]['prop_loyer cc'].sum()/df[(df["prop_date"].dt.year == annee-1) & (df['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_n_1 = [x if x !=0 else np.nan for x in loyermoyen_n_1] 
    loyermoyen_n_1 = [round(num,0)   for num in loyermoyen_n_1] 
    moyenne_loyermoyen_n_1 = np.nanmean(loyermoyen_n_1)

    loyermoyen_n_2 =  [df[(df["prop_date"].dt.year == annee-2) & (df['prop_typo'] == typo)]['prop_loyer cc'].sum()/df[(df["prop_date"].dt.year == annee-2) & (df['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_n_2 = [x if x !=0 else np.nan for x in loyermoyen_n_2] 
    loyermoyen_n_2 = [round(num,0)  for num in loyermoyen_n_2]  
    moyenne_loyermoyen_n_2 = np.nanmean(loyermoyen_n_2)


    columns = [
        {'name': ["Ensemble des propositions"], "id" : "typologies"},
        {'name': ["Année "+" "+str(annee)], "id": 'eff_n'},
        {'name': ["Année "+" "+str(annee)], "id": 'loyermoyen_n' },
        {'name': ["Année "+" "+str(annee-1)], "id": 'eff_n_1'},
        {'name': ["Année "+" "+str(annee-1)], "id": 'loyermoyen_n_1' },
        {'name': ["Année "+" "+str(annee-2)], "id": 'eff_n_2'},
        {'name': ["Année "+" "+str(annee-2)], "id": 'loyermoyen_n_2' },

        ]
    data = [
          {   'typologies': typologies,
              'eff_n': nb_n ,
              'loyermoyen_n': lm_n , 
              'eff_n_1': nb_n_1,
              'loyermoyen_n_1': lm_n_1,
              'eff_n_2': nb_n_2,
              'loyermoyen_n_2': lm_n_2,

            } for typologies, nb_n,lm_n,nb_n_1,lm_n_1,nb_n_2,lm_n_2 in zip(typologies, effectifs_n,loyermoyen_n,effectifs_n_1,loyermoyen_n_1,effectifs_n_2,loyermoyen_n_2)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'eff_n': sum(effectifs_n) ,
            'loyermoyen_n': moyenne_loyermoyen_n,
            'eff_n_1': sum(effectifs_n_1) ,
            'loyermoyen_n_1': moyenne_loyermoyen_n_1,
            'eff_n_2': sum(effectifs_n_2) ,
            'loyermoyen_n_2': moyenne_loyermoyen_n_2

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['eff_n','loyermoyen_n','eff_n_1','loyermoyen_n_1','eff_n_2','loyermoyen_n_2']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
@app.callback(Output("proposition_typo_loyer_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def proposition_typo_loyer_graph(dept, annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    loyermoyen_n =  [df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typo)]['prop_loyer cc'].sum()/df[(df["prop_date"].dt.year == annee) & (df['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_n = [x if x !=0 else np.nan for x in loyermoyen_n] 
    loyermoyen_n = [round(num,0) for num in loyermoyen_n]
    traces = [
        go.Bar(x= typologies,
                y= loyermoyen_n,
                name= "Loyer moyen " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Loyer moyen TCC" +" "+ str(annee) )}
    return figure
######################################################################## Tableau N° 9 ###################################################################
@app.callback(Output("proposition_typo_loyer_moyen", 'children'), [Input("annee","value")])
def proposition_typo_loyer_moyen(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())

    accord_a = df.loc[df.logt_statut == 'ACCORD CAL']
    accord_r = df.loc[df.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df.loc[df.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df.loc[df.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df.loc[df.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df.loc[df.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df.loc[df.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df.loc[df.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_cal_1 =  [accord_t[(accord_t["prop_date"].dt.year == annee-1) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee-1) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal_1 = [x if x !=0 else np.nan for x in loyermoyen_cal_1] 
    loyermoyen_cal_1 = [round(num,0)  for num in loyermoyen_cal_1] 
    moyenne_loyermoyen_cal_1 = np.nanmean(loyermoyen_cal_1)

    loyermoyen_cal_2 =  [accord_t[(accord_t["prop_date"].dt.year == annee-2) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee-2) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal_2 = [x if x !=0 else np.nan for x in loyermoyen_cal_2] 
    loyermoyen_cal_2 = [round(num,0)  for num in loyermoyen_cal_2] 
    moyenne_loyermoyen_cal_2 = np.nanmean(loyermoyen_cal_2)


    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_rest_1 =  [restitue_t[(restitue_t["prop_date"].dt.year == annee-1) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee-1) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest_1 = [x if x !=0 else np.nan for x in loyermoyen_rest_1] 
    loyermoyen_rest_1 = [round(num,0)   for num in loyermoyen_rest_1] 
    moyenne_loyermoyen_rest_1 = np.nanmean(loyermoyen_rest_1)

    loyermoyen_rest_2 =  [restitue_t[(restitue_t["prop_date"].dt.year == annee-2) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee-2) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest_2 = [x if x !=0 else np.nan for x in loyermoyen_rest_2] 
    loyermoyen_rest_2 = [round(num,0)   for num in loyermoyen_rest_2] 
    moyenne_loyermoyen_rest_2 = np.nanmean(loyermoyen_rest_2)


    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    loyermoyen_encou_1 =  [encours_t[(encours_t["prop_date"].dt.year == annee-1) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee-1) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou_1 = [x if x !=0 else np.nan for x in loyermoyen_encou_1] 
    loyermoyen_encou_1 = [round(num,0)  for num in loyermoyen_encou_1]  
    moyenne_loyermoyen_encou_1 = np.nanmean(loyermoyen_encou_1)

    loyermoyen_encou_2 =  [encours_t[(encours_t["prop_date"].dt.year == annee-2) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee-2) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou_2 = [x if x !=0 else np.nan for x in loyermoyen_encou_2] 
    loyermoyen_encou_2 = [round(num,0)  for num in loyermoyen_encou_2]  
    moyenne_loyermoyen_encou_2 = np.nanmean(loyermoyen_encou_2)



    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': ["Année "+" "+str(annee), "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Année "+" "+str(annee),"Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Année "+" "+str(annee),"Propositions en cours"], "id": 'loyer_m_encou' },
        {'name': ["Année "+" "+str(annee-1), "Accords CAL"], "id": 'loyer_m_cal_1'},
        {'name': ["Année "+" "+str(annee-1),"Logements repris"], "id": 'loyer_m_rest_1' },
        {'name': ["Année "+" "+str(annee-1),"Propositions en cours"], "id": 'loyer_m_encou_1' },
        {'name': ["Année "+" "+str(annee-2), "Accords CAL"], "id": 'loyer_m_cal_2'},
        {'name': ["Année "+" "+str(annee-2),"Logements repris"], "id": 'loyer_m_rest_2' },
        {'name': ["Année "+" "+str(annee-2),"Propositions en cours"], "id": 'loyer_m_encou_2' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
              'loyer_m_cal_1': lm_cal_1 ,
              'loyer_m_rest_1': lm_rest_1 , 
              'loyer_m_encou_1': lm_encou_1,
              'loyer_m_cal_2': lm_cal_2 ,
              'loyer_m_rest_2': lm_rest_2 , 
              'loyer_m_encou_2': lm_encou_2,


            } for typologies,lm_cal ,lm_rest,lm_encou,lm_cal_1,lm_rest_1,lm_encou_1,lm_cal_2,lm_rest_2,lm_encou_2  in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou,loyermoyen_cal_1, loyermoyen_rest_1,loyermoyen_encou_1,loyermoyen_cal_2, loyermoyen_rest_2,loyermoyen_encou_2)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,
            'loyer_m_cal_1': moyenne_loyermoyen_cal_1,
            'loyer_m_rest_1': moyenne_loyermoyen_rest_1,
            'loyer_m_encou_1': moyenne_loyermoyen_encou_1,
            'loyer_m_cal_2': moyenne_loyermoyen_cal_2,
            'loyer_m_rest_2': moyenne_loyermoyen_rest_2,
            'loyer_m_encou_2': moyenne_loyermoyen_encou_2,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou','loyer_m_cal_1','loyer_m_rest_1','loyer_m_encou_1','loyer_m_cal_2','loyer_m_rest_2','loyer_m_encou_2']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################## Page détail collecteurs #################################################################
########################################################### EX-ALIANCE ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_alliance",'children'), [Input("annee",'value')])
def baux_alliance(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    effectifs_n = [df_alliance[(df_alliance["Date d'effet du bail"].dt.year == annee) & (df_alliance["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_alliance_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_alliance_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    traces = [
        go.Bar(x= list_mois,
                y= [df_alliance[(df_alliance["Date d'effet du bail"].dt.year == annee) & (df_alliance["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_alliance",'children'), [Input("annee",'value')])
def propo_alliance(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    effectifs_n = [df_alliance[(df_alliance["prop_date"].dt.year == annee) & (df_alliance["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_alliance_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_alliance_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    traces = [
        go.Bar(x= list_mois,
                y= [df_alliance[(df_alliance["prop_date"].dt.year == annee) & (df_alliance["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_alliance",'children'), [Input("annee",'value')])
def cal_alliance(annee):
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    accord_a = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL']
    accord_r = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_alliance.loc[df_alliance.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_alliance.loc[df_alliance.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_alliance",'children'), [Input("annee",'value')])
def rest_alliance(annee):
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    restitue_1 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_alliance",'children'), [Input("annee",'value')])
def propo_dept_alliance(annee):
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    accord_a = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL']
    accord_r = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_alliance.loc[df_alliance.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_alliance.loc[df_alliance.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_alliance",'children'), [Input("annee",'value')])
def propo_typo_alliance(annee):
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    accord_a = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL']
    accord_r = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_alliance.loc[df_alliance.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_alliance.loc[df_alliance.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_alliance", 'children'), [Input("annee","value")])
def loyer_m_alliance(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_alliance = df.loc[df.prop_collecteur == 'EX-ALIANCE']
    accord_a = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL']
    accord_r = df_alliance.loc[df_alliance.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_alliance.loc[df_alliance.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_alliance.loc[df_alliance.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_alliance.loc[df_alliance.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################## Page détail collecteurs #################################################################
########################################################### EX-AMALLIA ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_amallia",'children'), [Input("annee",'value')])
def baux_amallia(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    effectifs_n = [df_amallia[(df_amallia["Date d'effet du bail"].dt.year == annee) & (df_amallia["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_amallia_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_amallia_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_amallia[(df_amallia["Date d'effet du bail"].dt.year == annee) & (df_amallia["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_amallia",'children'), [Input("annee",'value')])
def propo_amallia(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    effectifs_n = [df_amallia[(df_amallia["prop_date"].dt.year == annee) & (df_amallia["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_amallia_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_amallia_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_amallia[(df_amallia["prop_date"].dt.year == annee) & (df_amallia["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_amallia",'children'), [Input("annee",'value')])
def cal_amallia(annee):
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    accord_a = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL']
    accord_r = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_amallia.loc[df_amallia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_amallia.loc[df_amallia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_amallia",'children'), [Input("annee",'value')])
def rest_amallia(annee):
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    restitue_1 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_amallia",'children'), [Input("annee",'value')])
def propo_dept_amallia(annee):
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    accord_a = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL']
    accord_r = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_amallia.loc[df_amallia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_amallia.loc[df_amallia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_amallia",'children'), [Input("annee",'value')])
def propo_typo_amallia(annee):
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    accord_a = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL']
    accord_r = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_amallia.loc[df_amallia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_amallia.loc[df_amallia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_amallia", 'children'), [Input("annee","value")])
def loyer_m_amallia(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_amallia = df.loc[df.prop_collecteur == 'EX-AMALLIA']
    accord_a = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL']
    accord_r = df_amallia.loc[df_amallia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_amallia.loc[df_amallia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_amallia.loc[df_amallia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_amallia.loc[df_amallia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################## Page détail collecteurs #################################################################
########################################################### EX-ASTRIA ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_astria",'children'), [Input("annee",'value')])
def baux_astria(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    effectifs_n = [df_astria[(df_astria["Date d'effet du bail"].dt.year == annee) & (df_astria["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_astria_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_astria_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_astria[(df_astria["Date d'effet du bail"].dt.year == annee) & (df_astria["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_astria",'children'), [Input("annee",'value')])
def propo_astria(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    effectifs_n = [df_astria[(df_astria["prop_date"].dt.year == annee) & (df_astria["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_astria_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_astria_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_astria[(df_astria["prop_date"].dt.year == annee) & (df_astria["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_astria",'children'), [Input("annee",'value')])
def cal_astria(annee):
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    accord_a = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL']
    accord_r = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_astria.loc[df_astria.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_astria.loc[df_astria.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_astria",'children'), [Input("annee",'value')])
def rest_astria(annee):
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    restitue_1 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_astria",'children'), [Input("annee",'value')])
def propo_dept_astria(annee):
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    accord_a = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL']
    accord_r = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_astria.loc[df_astria.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_astria.loc[df_astria.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_astria",'children'), [Input("annee",'value')])
def propo_typo_astria(annee):
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    accord_a = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL']
    accord_r = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_astria.loc[df_astria.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_astria.loc[df_astria.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_astria", 'children'), [Input("annee","value")])
def loyer_m_astria(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_astria = df.loc[df.prop_collecteur == 'EX-ASTRIA']
    accord_a = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL']
    accord_r = df_astria.loc[df_astria.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_astria.loc[df_astria.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_astria.loc[df_astria.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_astria.loc[df_astria.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################## Page détail collecteurs #################################################################
########################################################### EX-CILGERE ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_cilgere",'children'), [Input("annee",'value')])
def baux_cilgere(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_cilgere= df.loc[df.prop_collecteur == 'EX-CILGERE']
    effectifs_n = [df_cilgere[(df_cilgere["Date d'effet du bail"].dt.year == annee) & (df_cilgere["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_cilgere_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_cilgere_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    traces = [
        go.Bar(x= list_mois,
                y= [df_cilgere[(df_cilgere["Date d'effet du bail"].dt.year == annee) & (df_cilgere["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_cilgere",'children'), [Input("annee",'value')])
def propo_cilgere(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    effectifs_n = [df_cilgere[(df_cilgere["prop_date"].dt.year == annee) & (df_cilgere["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_cilgere_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_cilgere_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    traces = [
        go.Bar(x= list_mois,
                y= [df_cilgere[(df_cilgere["prop_date"].dt.year == annee) & (df_cilgere["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_cilgere",'children'), [Input("annee",'value')])
def cal_cilgere(annee):
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    accord_a = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL']
    accord_r = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_cilgere.loc[df_cilgere.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_cilgere.loc[df_cilgere.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_cilgere",'children'), [Input("annee",'value')])
def rest_cilgere(annee):
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    restitue_1 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_cilgere",'children'), [Input("annee",'value')])
def propo_dept_cilgere(annee):
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    accord_a = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL']
    accord_r = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_cilgere.loc[df_cilgere.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_cilgere.loc[df_cilgere.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_cilgere",'children'), [Input("annee",'value')])
def propo_typo_cilgere(annee):
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    accord_a = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL']
    accord_r = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_cilgere.loc[df_cilgere.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_cilgere.loc[df_cilgere.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_cilgere", 'children'), [Input("annee","value")])
def loyer_m_cilgere(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_cilgere = df.loc[df.prop_collecteur == 'EX-CILGERE']
    accord_a = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL']
    accord_r = df_cilgere.loc[df_cilgere.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_cilgere.loc[df_cilgere.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_cilgere.loc[df_cilgere.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_cilgere.loc[df_cilgere.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )
############################################################## Page détail collecteurs #################################################################
########################################################### EX-LOGEO ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_logeo",'children'), [Input("annee",'value')])
def baux_logeo(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_logeo= df.loc[df.prop_collecteur == 'EX-LOGEO']
    effectifs_n = [df_logeo[(df_logeo["Date d'effet du bail"].dt.year == annee) & (df_logeo["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_logeo_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_logeo_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    traces = [
        go.Bar(x= list_mois,
                y= [df_logeo[(df_logeo["Date d'effet du bail"].dt.year == annee) & (df_logeo["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_logeo",'children'), [Input("annee",'value')])
def propo_logeo(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    effectifs_n = [df_logeo[(df_logeo["prop_date"].dt.year == annee) & (df_logeo["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_logeo_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_logeo_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    traces = [
        go.Bar(x= list_mois,
                y= [df_logeo[(df_logeo["prop_date"].dt.year == annee) & (df_logeo["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_logeo",'children'), [Input("annee",'value')])
def cal_logeo(annee):
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    accord_a = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL']
    accord_r = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_logeo.loc[df_logeo.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_logeo.loc[df_logeo.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_logeo",'children'), [Input("annee",'value')])
def rest_logeo(annee):
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    restitue_1 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_logeo",'children'), [Input("annee",'value')])
def propo_dept_logeo(annee):
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    accord_a = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL']
    accord_r = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_logeo.loc[df_logeo.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_logeo.loc[df_logeo.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_logeo",'children'), [Input("annee",'value')])
def propo_typo_logeo(annee):
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    accord_a = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL']
    accord_r = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_logeo.loc[df_logeo.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_logeo.loc[df_logeo.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_logeo", 'children'), [Input("annee","value")])
def loyer_m_logeo(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_logeo = df.loc[df.prop_collecteur == 'EX-LOGEO']
    accord_a = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL']
    accord_r = df_logeo.loc[df_logeo.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_logeo.loc[df_logeo.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_logeo.loc[df_logeo.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_logeo.loc[df_logeo.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    ) 
############################################################## Page détail collecteurs #################################################################
########################################################### EX-GIC ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_gic",'children'), [Input("annee",'value')])
def baux_gic(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_gic= df.loc[df.prop_collecteur == 'EX-GIC']
    effectifs_n = [df_gic[(df_gic["Date d'effet du bail"].dt.year == annee) & (df_gic["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_gic_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_gic_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    traces = [
        go.Bar(x= list_mois,
                y= [df_gic[(df_gic["Date d'effet du bail"].dt.year == annee) & (df_gic["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_gic",'children'), [Input("annee",'value')])
def propo_gic(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    effectifs_n = [df_gic[(df_gic["prop_date"].dt.year == annee) & (df_gic["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_gic_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_gic_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    traces = [
        go.Bar(x= list_mois,
                y= [df_gic[(df_gic["prop_date"].dt.year == annee) & (df_gic["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_gic",'children'), [Input("annee",'value')])
def cal_gic(annee):
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    accord_a = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL']
    accord_r = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_gic.loc[df_gic.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_gic.loc[df_gic.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_gic",'children'), [Input("annee",'value')])
def rest_gic(annee):
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    restitue_1 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_gic",'children'), [Input("annee",'value')])
def propo_dept_gic(annee):
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    accord_a = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL']
    accord_r = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_gic.loc[df_gic.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_gic.loc[df_gic.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_gic",'children'), [Input("annee",'value')])
def propo_typo_gic(annee):
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    accord_a = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL']
    accord_r = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_gic.loc[df_gic.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_gic.loc[df_gic.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_gic", 'children'), [Input("annee","value")])
def loyer_m_gic(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_gic = df.loc[df.prop_collecteur == 'EX-GIC']
    accord_a = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL']
    accord_r = df_gic.loc[df_gic.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_gic.loc[df_gic.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_gic.loc[df_gic.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_gic.loc[df_gic.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )   
############################################################## Page détail collecteurs #################################################################
########################################################### EX-PROCILIA################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_procilia",'children'), [Input("annee",'value')])
def baux_procilia(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_procilia= df.loc[df.prop_collecteur == 'EX-PROCILIA']
    effectifs_n = [df_procilia[(df_procilia["Date d'effet du bail"].dt.year == annee) & (df_procilia["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_procilia_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_procilia_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_procilia[(df_procilia["Date d'effet du bail"].dt.year == annee) & (df_procilia["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_procilia",'children'), [Input("annee",'value')])
def propo_procilia(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    effectifs_n = [df_procilia[(df_procilia["prop_date"].dt.year == annee) & (df_procilia["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_procilia_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_procilia_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    traces = [
        go.Bar(x= list_mois,
                y= [df_procilia[(df_procilia["prop_date"].dt.year == annee) & (df_procilia["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_procilia",'children'), [Input("annee",'value')])
def cal_procilia(annee):
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    accord_a = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL']
    accord_r = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_procilia.loc[df_procilia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_procilia.loc[df_procilia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_procilia",'children'), [Input("annee",'value')])
def rest_procilia(annee):
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    restitue_1 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_procilia",'children'), [Input("annee",'value')])
def propo_dept_procilia(annee):
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    accord_a = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL']
    accord_r = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_procilia.loc[df_procilia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_procilia.loc[df_procilia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_procilia",'children'), [Input("annee",'value')])
def propo_typo_procilia(annee):
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    accord_a = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL']
    accord_r = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_procilia.loc[df_procilia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_procilia.loc[df_procilia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_procilia", 'children'), [Input("annee","value")])
def loyer_m_procilia(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_procilia = df.loc[df.prop_collecteur == 'EX-PROCILIA']
    accord_a = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL']
    accord_r = df_procilia.loc[df_procilia.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_procilia.loc[df_procilia.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_procilia.loc[df_procilia.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_procilia.loc[df_procilia.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )   
############################################################## Page détail collecteurs #################################################################
########################################################### EX-SOLENDI ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_solendi",'children'), [Input("annee",'value')])
def baux_solendi(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_solendi= df.loc[df.prop_collecteur == 'EX-SOLENDI']
    effectifs_n = [df_solendi[(df_solendi["Date d'effet du bail"].dt.year == annee) & (df_solendi["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_solendi_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_solendi_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    traces = [
        go.Bar(x= list_mois,
                y= [df_solendi[(df_solendi["Date d'effet du bail"].dt.year == annee) & (df_solendi["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_solendi",'children'), [Input("annee",'value')])
def propo_solendi(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    effectifs_n = [df_solendi[(df_solendi["prop_date"].dt.year == annee) & (df_solendi["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_solendi_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_solendi_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    traces = [
        go.Bar(x= list_mois,
                y= [df_solendi[(df_solendi["prop_date"].dt.year == annee) & (df_solendi["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_solendi",'children'), [Input("annee",'value')])
def cal_solendi(annee):
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    accord_a = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL']
    accord_r = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_solendi.loc[df_solendi.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_solendi.loc[df_solendi.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_solendi",'children'), [Input("annee",'value')])
def rest_solendi(annee):
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    restitue_1 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_solendi",'children'), [Input("annee",'value')])
def propo_dept_solendi(annee):
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    accord_a = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL']
    accord_r = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    departements  = list(sorted(df["prop_dpt"].dropna().unique()))

    restitue_1 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_solendi.loc[df_solendi.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_solendi.loc[df_solendi.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_dpt"] == departement)]["prop_dpt"].count()  for departement in departements]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_dpt"] == departement)]["prop_dpt"].count()   for departement in departements]

    columns = [
        {'name':["Propositions reçues en "], "id": "dpt"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'dpt': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(departements,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'dpt': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'dpt'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_solendi",'children'), [Input("annee",'value')])
def propo_typo_solendi(annee):
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    accord_a = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL']
    accord_r = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_solendi.loc[df_solendi.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_solendi.loc[df_solendi.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_solendi", 'children'), [Input("annee","value")])
def loyer_m_solendi(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_solendi = df.loc[df.prop_collecteur == 'EX-SOLENDI']
    accord_a = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL']
    accord_r = df_solendi.loc[df_solendi.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_solendi.loc[df_solendi.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_solendi.loc[df_solendi.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_solendi.loc[df_solendi.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    ) 
############################################################## Page détail départements #################################################################
################################################################ 75  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_75",'children'), [Input("annee",'value')])
def baux_75(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_75= df.loc[df.prop_dpt == 75 ]
    effectifs_n = [df_75[(df_75["Date d'effet du bail"].dt.year == annee) & (df_75["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_75_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_75_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_75 = df.loc[df.prop_dpt == 75 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_75[(df_75["Date d'effet du bail"].dt.year == annee) & (df_75["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_75",'children'), [Input("annee",'value')])
def propo_75(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_75 = df.loc[df.prop_dpt == 75 ]
    effectifs_n = [df_75[(df_75["prop_date"].dt.year == annee) & (df_75["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_75_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_75_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_75 = df.loc[df.prop_dpt == 75 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_75[(df_75["prop_date"].dt.year == annee) & (df_75["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_75",'children'), [Input("annee",'value')])
def cal_75(annee):
    df_75 = df.loc[df.prop_dpt == 75 ]
    accord_a = df_75.loc[df_75.logt_statut == 'ACCORD CAL']
    accord_r = df_75.loc[df_75.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_75.loc[df_75.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_75.loc[df_75.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_75.loc[df_75.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_75.loc[df_75.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_75",'children'), [Input("annee",'value')])
def rest_75(annee):
    df_75 = df.loc[df.prop_dpt == 75 ]
    restitue_1 =  df_75.loc[df_75.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_75.loc[df_75.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_75",'children'), [Input("annee",'value')])
def propo_dept_75(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_75 = df.loc[df.prop_dpt == 75 ]
    accord_a = df_75.loc[df_75.logt_statut == 'ACCORD CAL']
    accord_r = df_75.loc[df_75.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_75.loc[df_75.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_75.loc[df_75.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_75.loc[df_75.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_75.loc[df_75.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_75",'children'), [Input("annee",'value')])
def propo_typo_75(annee):
    df_75 = df.loc[df.prop_dpt == 75 ]
    accord_a = df_75.loc[df_75.logt_statut == 'ACCORD CAL']
    accord_r = df_75.loc[df_75.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_75.loc[df_75.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_75.loc[df_75.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_75.loc[df_75.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_75.loc[df_75.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_75", 'children'), [Input("annee","value")])
def loyer_m_75(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_75 = df.loc[df.prop_dpt == 75 ]
    accord_a = df_75.loc[df_75.logt_statut == 'ACCORD CAL']
    accord_r = df_75.loc[df_75.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_75.loc[df_75.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_75.loc[df_75.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_75.loc[df_75.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_75.loc[df_75.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_75.loc[df_75.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    ) 
############################################################## Page détail départements #################################################################
################################################################ 77  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_77",'children'), [Input("annee",'value')])
def baux_77(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_77= df.loc[df.prop_dpt == 77 ]
    effectifs_n = [df_77[(df_77["Date d'effet du bail"].dt.year == annee) & (df_77["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_77_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_77_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_77 = df.loc[df.prop_dpt == 77 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_77[(df_77["Date d'effet du bail"].dt.year == annee) & (df_77["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_77",'children'), [Input("annee",'value')])
def propo_77(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_77 = df.loc[df.prop_dpt == 77 ]
    effectifs_n = [df_77[(df_77["prop_date"].dt.year == annee) & (df_77["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_77_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_77_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_77 = df.loc[df.prop_dpt == 77 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_77[(df_77["prop_date"].dt.year == annee) & (df_77["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_77",'children'), [Input("annee",'value')])
def cal_77(annee):
    df_77 = df.loc[df.prop_dpt == 77 ]
    accord_a = df_77.loc[df_77.logt_statut == 'ACCORD CAL']
    accord_r = df_77.loc[df_77.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_77.loc[df_77.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_77.loc[df_77.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_77.loc[df_77.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_77.loc[df_77.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_77",'children'), [Input("annee",'value')])
def rest_77(annee):
    df_77 = df.loc[df.prop_dpt == 77 ]
    restitue_1 =  df_77.loc[df_77.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_77.loc[df_77.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_77",'children'), [Input("annee",'value')])
def propo_dept_77(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_77 = df.loc[df.prop_dpt == 77 ]
    accord_a = df_77.loc[df_77.logt_statut == 'ACCORD CAL']
    accord_r = df_77.loc[df_77.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_77.loc[df_77.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_77.loc[df_77.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_77.loc[df_77.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_77.loc[df_77.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_77",'children'), [Input("annee",'value')])
def propo_typo_77(annee):
    df_77 = df.loc[df.prop_dpt == 77 ]
    accord_a = df_77.loc[df_77.logt_statut == 'ACCORD CAL']
    accord_r = df_77.loc[df_77.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_77.loc[df_77.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_77.loc[df_77.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_77.loc[df_77.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_77.loc[df_77.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_77", 'children'), [Input("annee","value")])
def loyer_m_77(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_77 = df.loc[df.prop_dpt == 77]
    accord_a = df_77.loc[df_77.logt_statut == 'ACCORD CAL']
    accord_r = df_77.loc[df_77.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_77.loc[df_77.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_77.loc[df_77.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_77.loc[df_77.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_77.loc[df_77.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_77.loc[df_77.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    ) 
############################################################## Page détail départements #################################################################
################################################################ 78  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_78",'children'), [Input("annee",'value')])
def baux_78(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_78= df.loc[df.prop_dpt == 78 ]
    effectifs_n = [df_78[(df_78["Date d'effet du bail"].dt.year == annee) & (df_78["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_78_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_78_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_78 = df.loc[df.prop_dpt == 78 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_78[(df_78["Date d'effet du bail"].dt.year == annee) & (df_78["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_78",'children'), [Input("annee",'value')])
def propo_78(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_78 = df.loc[df.prop_dpt == 78 ]
    effectifs_n = [df_78[(df_78["prop_date"].dt.year == annee) & (df_78["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_78_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_78_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_78 = df.loc[df.prop_dpt == 78 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_78[(df_78["prop_date"].dt.year == annee) & (df_78["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_78",'children'), [Input("annee",'value')])
def cal_78(annee):
    df_78 = df.loc[df.prop_dpt == 78 ]
    accord_a = df_78.loc[df_78.logt_statut == 'ACCORD CAL']
    accord_r = df_78.loc[df_78.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_78.loc[df_78.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_78.loc[df_78.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_78.loc[df_78.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_78.loc[df_78.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_78",'children'), [Input("annee",'value')])
def rest_78(annee):
    df_78 = df.loc[df.prop_dpt == 78 ]
    restitue_1 =  df_78.loc[df_78.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_78.loc[df_78.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_78",'children'), [Input("annee",'value')])
def propo_dept_78(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_78 = df.loc[df.prop_dpt == 78 ]
    accord_a = df_78.loc[df_78.logt_statut == 'ACCORD CAL']
    accord_r = df_78.loc[df_78.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_78.loc[df_78.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_78.loc[df_78.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_78.loc[df_78.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_78.loc[df_78.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_78",'children'), [Input("annee",'value')])
def propo_typo_78(annee):
    df_78 = df.loc[df.prop_dpt == 78 ]
    accord_a = df_78.loc[df_78.logt_statut == 'ACCORD CAL']
    accord_r = df_78.loc[df_78.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_78.loc[df_78.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_78.loc[df_78.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_78.loc[df_78.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_78.loc[df_78.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_78", 'children'), [Input("annee","value")])
def loyer_m_78(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_78 = df.loc[df.prop_dpt == 78]
    accord_a = df_78.loc[df_78.logt_statut == 'ACCORD CAL']
    accord_r = df_78.loc[df_78.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_78.loc[df_78.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_78.loc[df_78.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_78.loc[df_78.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_78.loc[df_78.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_78.loc[df_78.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                          
############################################################## Page détail départements #################################################################
################################################################ 91  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_91",'children'), [Input("annee",'value')])
def baux_91(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_91= df.loc[df.prop_dpt == 91 ]
    effectifs_n = [df_91[(df_91["Date d'effet du bail"].dt.year == annee) & (df_91["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_91_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_91_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_91 = df.loc[df.prop_dpt == 91 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_91[(df_91["Date d'effet du bail"].dt.year == annee) & (df_91["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_91",'children'), [Input("annee",'value')])
def propo_91(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_91 = df.loc[df.prop_dpt == 91 ]
    effectifs_n = [df_91[(df_91["prop_date"].dt.year == annee) & (df_91["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_91_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_91_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_91 = df.loc[df.prop_dpt == 91 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_91[(df_91["prop_date"].dt.year == annee) & (df_91["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_91",'children'), [Input("annee",'value')])
def cal_91(annee):
    df_91 = df.loc[df.prop_dpt == 91 ]
    accord_a = df_91.loc[df_91.logt_statut == 'ACCORD CAL']
    accord_r = df_91.loc[df_91.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_91.loc[df_91.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_91.loc[df_91.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_91.loc[df_91.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_91.loc[df_91.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_91",'children'), [Input("annee",'value')])
def rest_91(annee):
    df_91 = df.loc[df.prop_dpt == 91 ]
    restitue_1 =  df_91.loc[df_91.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_91.loc[df_91.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_91",'children'), [Input("annee",'value')])
def propo_dept_91(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_91 = df.loc[df.prop_dpt == 91 ]
    accord_a = df_91.loc[df_91.logt_statut == 'ACCORD CAL']
    accord_r = df_91.loc[df_91.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_91.loc[df_91.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_91.loc[df_91.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_91.loc[df_91.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_91.loc[df_91.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_91",'children'), [Input("annee",'value')])
def propo_typo_91(annee):
    df_91 = df.loc[df.prop_dpt == 91 ]
    accord_a = df_91.loc[df_91.logt_statut == 'ACCORD CAL']
    accord_r = df_91.loc[df_91.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_91.loc[df_91.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_91.loc[df_91.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_91.loc[df_91.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_91.loc[df_91.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_91", 'children'), [Input("annee","value")])
def loyer_m_91(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_91 = df.loc[df.prop_dpt == 91]
    accord_a = df_91.loc[df_91.logt_statut == 'ACCORD CAL']
    accord_r = df_91.loc[df_91.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_91.loc[df_91.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_91.loc[df_91.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_91.loc[df_91.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_91.loc[df_91.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_91.loc[df_91.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                            
############################################################## Page détail départements #################################################################
################################################################ 92  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_92",'children'), [Input("annee",'value')])
def baux_92(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_92= df.loc[df.prop_dpt == 92 ]
    effectifs_n = [df_92[(df_92["Date d'effet du bail"].dt.year == annee) & (df_92["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_92_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_92_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_92 = df.loc[df.prop_dpt == 92 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_92[(df_92["Date d'effet du bail"].dt.year == annee) & (df_92["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_92",'children'), [Input("annee",'value')])
def propo_92(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_92 = df.loc[df.prop_dpt == 92 ]
    effectifs_n = [df_92[(df_92["prop_date"].dt.year == annee) & (df_92["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_92_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_92_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_92 = df.loc[df.prop_dpt == 92 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_92[(df_92["prop_date"].dt.year == annee) & (df_92["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_92",'children'), [Input("annee",'value')])
def cal_92(annee):
    df_92 = df.loc[df.prop_dpt == 92 ]
    accord_a = df_92.loc[df_92.logt_statut == 'ACCORD CAL']
    accord_r = df_92.loc[df_92.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_92.loc[df_92.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_92.loc[df_92.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_92.loc[df_92.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_92.loc[df_92.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_92",'children'), [Input("annee",'value')])
def rest_92(annee):
    df_92 = df.loc[df.prop_dpt == 92 ]
    restitue_1 =  df_92.loc[df_92.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_92.loc[df_92.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_92",'children'), [Input("annee",'value')])
def propo_dept_92(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_92 = df.loc[df.prop_dpt == 92 ]
    accord_a = df_92.loc[df_92.logt_statut == 'ACCORD CAL']
    accord_r = df_92.loc[df_92.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_92.loc[df_92.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_92.loc[df_92.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_92.loc[df_92.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_92.loc[df_92.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_92",'children'), [Input("annee",'value')])
def propo_typo_92(annee):
    df_92 = df.loc[df.prop_dpt == 92 ]
    accord_a = df_92.loc[df_92.logt_statut == 'ACCORD CAL']
    accord_r = df_92.loc[df_92.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_92.loc[df_92.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_92.loc[df_92.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_92.loc[df_92.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_92.loc[df_92.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_92", 'children'), [Input("annee","value")])
def loyer_m_92(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_92 = df.loc[df.prop_dpt == 92]
    accord_a = df_92.loc[df_92.logt_statut == 'ACCORD CAL']
    accord_r = df_92.loc[df_92.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_92.loc[df_92.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_92.loc[df_92.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_92.loc[df_92.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_92.loc[df_92.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_92.loc[df_92.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                           
############################################################## Page détail départements #################################################################
################################################################ 93  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_93",'children'), [Input("annee",'value')])
def baux_93(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_93= df.loc[df.prop_dpt == 93 ]
    effectifs_n = [df_93[(df_93["Date d'effet du bail"].dt.year == annee) & (df_93["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_93_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_93_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_93 = df.loc[df.prop_dpt == 93 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_93[(df_93["Date d'effet du bail"].dt.year == annee) & (df_93["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_93",'children'), [Input("annee",'value')])
def propo_93(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_93 = df.loc[df.prop_dpt == 93 ]
    effectifs_n = [df_93[(df_93["prop_date"].dt.year == annee) & (df_93["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_93_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_93_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_93 = df.loc[df.prop_dpt == 93 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_93[(df_93["prop_date"].dt.year == annee) & (df_93["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_93",'children'), [Input("annee",'value')])
def cal_93(annee):
    df_93 = df.loc[df.prop_dpt == 93 ]
    accord_a = df_93.loc[df_93.logt_statut == 'ACCORD CAL']
    accord_r = df_93.loc[df_93.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_93.loc[df_93.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_93.loc[df_93.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_93.loc[df_93.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_93.loc[df_93.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_93",'children'), [Input("annee",'value')])
def rest_93(annee):
    df_93 = df.loc[df.prop_dpt == 93 ]
    restitue_1 =  df_93.loc[df_93.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_93.loc[df_93.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_93",'children'), [Input("annee",'value')])
def propo_dept_93(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_93 = df.loc[df.prop_dpt == 93 ]
    accord_a = df_93.loc[df_93.logt_statut == 'ACCORD CAL']
    accord_r = df_93.loc[df_93.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_93.loc[df_93.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_93.loc[df_93.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_93.loc[df_93.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_93.loc[df_93.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_93",'children'), [Input("annee",'value')])
def propo_typo_93(annee):
    df_93 = df.loc[df.prop_dpt == 93 ]
    accord_a = df_93.loc[df_93.logt_statut == 'ACCORD CAL']
    accord_r = df_93.loc[df_93.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_93.loc[df_93.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_93.loc[df_93.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_93.loc[df_93.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_93.loc[df_93.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_93", 'children'), [Input("annee","value")])
def loyer_m_93(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_93 = df.loc[df.prop_dpt == 93]
    accord_a = df_93.loc[df_93.logt_statut == 'ACCORD CAL']
    accord_r = df_93.loc[df_93.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_93.loc[df_93.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_93.loc[df_93.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_93.loc[df_93.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_93.loc[df_93.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_93.loc[df_93.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                           
############################################################## Page détail départements #################################################################
################################################################ 94  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_94",'children'), [Input("annee",'value')])
def baux_94(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_94= df.loc[df.prop_dpt == 94 ]
    effectifs_n = [df_94[(df_94["Date d'effet du bail"].dt.year == annee) & (df_94["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_94_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_94_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_94 = df.loc[df.prop_dpt == 94 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_94[(df_94["Date d'effet du bail"].dt.year == annee) & (df_94["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_94",'children'), [Input("annee",'value')])
def propo_94(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_94 = df.loc[df.prop_dpt == 94 ]
    effectifs_n = [df_94[(df_94["prop_date"].dt.year == annee) & (df_94["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_94_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_94_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_94 = df.loc[df.prop_dpt == 94 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_94[(df_94["prop_date"].dt.year == annee) & (df_94["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_94",'children'), [Input("annee",'value')])
def cal_94(annee):
    df_94 = df.loc[df.prop_dpt == 94 ]
    accord_a = df_94.loc[df_94.logt_statut == 'ACCORD CAL']
    accord_r = df_94.loc[df_94.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_94.loc[df_94.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_94.loc[df_94.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_94.loc[df_94.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_94.loc[df_94.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_94",'children'), [Input("annee",'value')])
def rest_94(annee):
    df_94 = df.loc[df.prop_dpt == 94 ]
    restitue_1 =  df_94.loc[df_94.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_94.loc[df_94.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_94",'children'), [Input("annee",'value')])
def propo_dept_94(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_94 = df.loc[df.prop_dpt == 94 ]
    accord_a = df_94.loc[df_94.logt_statut == 'ACCORD CAL']
    accord_r = df_94.loc[df_94.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_94.loc[df_94.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_94.loc[df_94.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_94.loc[df_94.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_94.loc[df_94.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_94",'children'), [Input("annee",'value')])
def propo_typo_94(annee):
    df_94 = df.loc[df.prop_dpt == 93 ]
    accord_a = df_94.loc[df_94.logt_statut == 'ACCORD CAL']
    accord_r = df_94.loc[df_94.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_94.loc[df_94.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_94.loc[df_94.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_94.loc[df_94.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_94.loc[df_94.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_94", 'children'), [Input("annee","value")])
def loyer_m_94(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_94 = df.loc[df.prop_dpt == 94]
    accord_a = df_94.loc[df_94.logt_statut == 'ACCORD CAL']
    accord_r = df_94.loc[df_94.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_94.loc[df_94.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_94.loc[df_94.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_94.loc[df_94.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_94.loc[df_94.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_94.loc[df_94.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                                
############################################################## Page détail départements #################################################################
################################################################ 95  ################################################################################
############################################################TABLEAU N°1 ################################################################################
@app.callback(Output("baux_95",'children'), [Input("annee",'value')])
def baux_95(annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_95= df.loc[df.prop_dpt == 95 ]
    effectifs_n = [df_95[(df_95["Date d'effet du bail"].dt.year == annee) & (df_95["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois)]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des baux signés"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("baux_95_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def baux_95_graph(dept, annee):
    mois = df["Date d'effet du bail"].dropna().dt.month.unique()
    df_95 = df.loc[df.prop_dpt == 95 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_95[(df_95["Date d'effet du bail"].dt.year == annee) & (df_95["Date d'effet du bail"].dt.month == m) ]["Date d'effet du bail"].count() for m in sorted(mois) ],
                name= "BAUX SIGNES " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "BAUX SIGNES" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°2 ################################################################################
@app.callback(Output("propo_95",'children'), [Input("annee",'value')])
def propo_95(annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    
    df_95 = df.loc[df.prop_dpt == 95 ]
    effectifs_n = [df_95[(df_95["prop_date"].dt.year == annee) & (df_95["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ]
    cumuls_n = list(accumulate(effectifs_n))
    moyenne_effectifs = np.nanmean(effectifs_n)

    columns = [
        {'name':["Evolution mensuelle des propositions"], "id": "mois"},
        {'name':["par mois"], "id": "eff_n"},
        {'name':["Cumul annuel"], "id": "eff_cumul"},
    ]
    data = [
            {'mois': mois,
            'eff_n': val_eff,
            'eff_cumul': c,
            } for mois, val_eff, c in zip(list_mois, effectifs_n, cumuls_n)
        ]
    data.append(
        {   "mois": 'TOTAL',
            'eff_n': str(round(moyenne_effectifs)),
            'eff_cumul':  str(cumuls_n[-1]),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
                {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_n','eff_cumul']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("propo_95_graph", 'figure'), [Input('dept','value'), Input('annee', 'value')])
def propo_95_graph(dept, annee):
    mois = df["prop_date"].dropna().dt.month.unique()
    df_95 = df.loc[df.prop_dpt == 95 ]
    traces = [
        go.Bar(x= list_mois,
                y= [df_95[(df_95["prop_date"].dt.year == annee) & (df_95["prop_date"].dt.month == m) ]["prop_date"].count() for m in sorted(mois) ],
                name= "Propositions " + str(annee)
                ),
            ]
    figure = {'data': traces, 'layout': go.Layout(title= "Propositions" +" "+ str(annee) )}
    return figure   
############################################################TABLEAU N°3 et 4################################################################################
@app.callback(Output("cal_95",'children'), [Input("annee",'value')])
def cal_95(annee):
    df_95 = df.loc[df.prop_dpt == 95 ]
    accord_a = df_95.loc[df_95.logt_statut == 'ACCORD CAL']
    accord_r = df_95.loc[df_95.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    mois = df["prop_date"].dt.month.dropna().unique()

    restitue_1 =  df_95.loc[df_95.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_95.loc[df_95.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_95.loc[df_95.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_95.loc[df_95.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_date"].dt.month == m)]["logt_statut"].count()  for m in sorted(mois)]

    columns = [
        {'name':["Propositions reçues en "], "id": "mois"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'mois': m,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for m, eff_acc,eff_rest,eff_cou in zip(list_mois,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'mois': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'mois'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
@app.callback(Output("rest_95",'children'), [Input("annee",'value')])
def rest_95(annee):
    df_95 = df.loc[df.prop_dpt == 95 ]
    restitue_1 =  df_95.loc[df_95.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_95.loc[df_95.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    restitues = list(restitue_t["logt_statut"].unique())

    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['logt_statut'] == rest)]['logt_statut'].count() for rest in restitues]
    pourcentage_restitue = [round((x / sum(effectifs_restitue)) * 100, 2) for x in effectifs_restitue]
    columns = [
              {'name':["DETAIL DES RESTITUTIONS DE LOGEMENT "], "id": "restitues"},
              {'name':["Nb "], "id": "effectif_restitue"},
              {'name':["% "], "id": "pourcentage_restitue"},
    ]
    data = [
            {'restitues': r,
            'effectif_restitue': eff_r,    
            'pourcentage_restitue': pourcent_r,      

            } for r, eff_r, pourcent_r in zip(restitues,effectifs_restitue, pourcentage_restitue)
        ]
    data.append( 
        {   'restitues': 'TOTAL',
            'effectif_restitue': sum(effectifs_restitue),
            'pourcentage_restitue': sum(pourcentage_restitue),
        }
    ) 
    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'restitues'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
              {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['effectif_restitue','pourcentage_restitue']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
############################################################TABLEAU N°5 ################################################################################
@app.callback(Output("propo_dept_95",'children'), [Input("annee",'value')])
def propo_dept_95(annee):
    collecteurs = list(df["prop_collecteur"].unique())
    df_95 = df.loc[df.prop_dpt == 95 ]
    accord_a = df_95.loc[df_95.logt_statut == 'ACCORD CAL']
    accord_r = df_95.loc[df_95.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])

    restitue_1 =  df_95.loc[df_95.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_95.loc[df_95.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_95.loc[df_95.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_95.loc[df_95.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()  for collecteur in collecteurs]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_collecteur"] == collecteur)]["prop_collecteur"].count()   for collecteur in collecteurs]

    columns = [
        {'name':["Propositions reçues en "], "id": "collecteurs"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'collecteurs': d,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for d, eff_acc,eff_rest,eff_cou in zip(collecteurs,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'collecteurs': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'collecteurs'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°6 ################################################################################
@app.callback(Output("propo_typo_95",'children'), [Input("annee",'value')])
def propo_typo_95(annee):
    df_95 = df.loc[df.prop_dpt == 95 ]
    accord_a = df_95.loc[df_95.logt_statut == 'ACCORD CAL']
    accord_r = df_95.loc[df_95.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_95.loc[df_95.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_95.loc[df_95.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_95.loc[df_95.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_95.loc[df_95.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])

    effectifs_accord = [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t["prop_typo"] == typologie)]["prop_typo"].count()  for typologie in typologies]
    effectifs_restitue = [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]
    effectifs_encours = [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t["prop_typo"] == typologie)]["prop_typo"].count()   for typologie in typologies]

    columns = [
        {'name':["Propositions reçues en "], "id": "typ"}, 
        {'name':["Accord CAL"], "id": "eff_accord"},
        {'name':["Logements restitués"], "id": "eff_restitue"},
        {'name':["En cours ou attente CAL"], "id": "eff_cour"},
    ]
    data = [
            {'typ': typo,
            'eff_accord': eff_acc,
            'eff_restitue': eff_rest,
            'eff_cour': eff_cou,            

            } for typo, eff_acc,eff_rest,eff_cou in zip(typologies,effectifs_accord, effectifs_restitue, effectifs_encours)
        ]
    data.append(
        {   'typ': 'TOTAL',
            'eff_accord': sum(effectifs_accord),
            'eff_restitue': sum(effectifs_restitue),
            'eff_cour': sum(effectifs_encours),
        }
    ) 

    return dash_table.DataTable(
        columns = columns,
        data = data,
        merge_duplicate_headers=True,
        style_cell = {'font-family': 'Helvetica'},
        style_data_conditional = [
            {
                'if' : {'column_id' : 'typ'},
                'textAlign' : 'left',
                'fontWeight': 'bold'
            }] + [
            {
                'if': {'row_index' : 'odd'},
                'backgroundColor' : 'rgb(248, 248, 248)',
                
            }
        ] + [
               {'if': {'column_id': c},
                'textAlign':'center'
                } for c in ['eff_accord','eff_restitue','eff_cour']
        ],
        style_header = {
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight' : 'bold',
            'whiteSpace':'normal',
            'textAlign':'center'
        }
    )
    ############################################################TABLEAU N°7 ################################################################################
@app.callback(Output("loyer_m_95", 'children'), [Input("annee","value")])
def loyer_m_95(annee):
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))
    loyers  = list(df["prop_loyer cc"].dropna().unique())
    df_95 = df.loc[df.prop_dpt == 95 ]
    accord_a = df_95.loc[df_95.logt_statut == 'ACCORD CAL']
    accord_r = df_95.loc[df_95.logt_statut == 'ACCORD CAL PUIS REFUS MENAGE POST CAL']
    accord_t = pd.concat([accord_a,accord_r])
    typologies  = list(sorted(df["prop_typo"].str.upper().dropna().unique()))

    restitue_1 =  df_95.loc[df_95.logt_statut == 'RESTITUE - PAS DE CANDIDATS']
    restitue_2 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REFUS CAL']
    restitue_3 =  df_95.loc[df_95.logt_statut == 'RESTITUE - REPRIS PAR LE COLLECTEUR']
    restitue_4 =  df_95.loc[df_95.logt_statut == 'RESTITUE 48H']
    restitue_t = pd.concat([restitue_1,restitue_2,restitue_3,restitue_4])

    encours1 = df_95.loc[df_95.logt_statut == 'EN COURS D''ETUDE']
    encours2 = df_95.loc[df_95.logt_statut == 'EN ATTENTE DE RETOUR CAL']
    encours_t = pd.concat([encours1,encours2])


    loyermoyen_cal =  [accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/accord_t[(accord_t["prop_date"].dt.year == annee) & (accord_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_cal = [x if x !=0 else np.nan for x in loyermoyen_cal] 
    loyermoyen_cal = [round(num,0)  for num in loyermoyen_cal] 
    moyenne_loyermoyen_cal = np.nanmean(loyermoyen_cal)

    loyermoyen_rest =  [restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/restitue_t[(restitue_t["prop_date"].dt.year == annee) & (restitue_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_rest = [x if x !=0 else np.nan for x in loyermoyen_rest] 
    loyermoyen_rest = [round(num,0)   for num in loyermoyen_rest] 
    moyenne_loyermoyen_rest = np.nanmean(loyermoyen_rest)

    loyermoyen_encou =  [encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].sum()/encours_t[(encours_t["prop_date"].dt.year == annee) & (encours_t['prop_typo'] == typo)]['prop_loyer cc'].count() for loyer, typo in zip(loyers,typologies)]  
    loyermoyen_encou = [x if x !=0 else np.nan for x in loyermoyen_encou] 
    loyermoyen_encou = [round(num,0)  for num in loyermoyen_encou]  
    moyenne_loyermoyen_encou = np.nanmean(loyermoyen_encou)

    columns = [
        {'name': ["Loyer moyen TCC"], "id" : "typologies"},
        {'name': [ "Accords CAL"], "id": 'loyer_m_cal'},
        {'name': ["Logements repris"], "id": 'loyer_m_rest' },
        {'name': ["Propositions en cours"], "id": 'loyer_m_encou' },
        ]
    data = [
          {   'typologies': typologies,
              'loyer_m_cal': lm_cal ,
              'loyer_m_rest': lm_rest , 
              'loyer_m_encou': lm_encou,
            } for typologies,lm_cal ,lm_rest,lm_encou in zip(typologies,loyermoyen_cal, loyermoyen_rest,loyermoyen_encou)     
        ]
    data.append(
        {   'typologies' : 'TOTAUX',
            'loyer_m_cal': moyenne_loyermoyen_cal,
            'loyer_m_rest': moyenne_loyermoyen_rest,
            'loyer_m_encou': moyenne_loyermoyen_encou,

        }
    )
    return dash_table.DataTable(
                    columns = columns,
                    data = data,
                    merge_duplicate_headers=True,
                    style_cell = {'font-family': 'Helvetica'},
                    style_data_conditional = [
                        {
                            'if' : {'column_id' : 'typologies'},
                            'textAlign' : 'left',
                            'fontWeight': 'bold'
                        }] + [
                        {
                            'if': {'row_index' : 'odd'},
                            'backgroundColor' : 'rgb(248, 248, 248)',
                        }
                    ]+ [
                       {'if': {'column_id': c},
                        'textAlign':'center'
                       } for c in ['loyer_m_cal','loyer_m_rest','loyer_m_encou']
                  ] ,
                       style_header = {
                       'backgroundColor': 'rgb(230, 230, 230)',
                       'fontWeight' : 'bold',
                       'whiteSpace':'normal',
                       'textAlign':'center'
        }
    )                                                                                                

if __name__ == "__main__":
    app.run_server(debug=True) 
