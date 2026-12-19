"""Modèle de référence — P<NN>.

Outil imposé : Python + RSOME (slide 18 du brief). Solveur libre suffisant.
Ce script lit data.csv, résout, calcule les contrôles, et écrit results.json.
"""

# --- 1. Données -------------------------------------------------------------
# Lire data.csv : scénarios, probabilités, paramètres.


# --- 2. Modèle --------------------------------------------------------------
# Variables de premier étage, puis de second étage indexées par scénario.
# Objectif = coût déterministe + somme pondérée des coûts de recours.


# --- 3. Résolution ----------------------------------------------------------
# Résoudre, récupérer la décision de premier étage et la valeur optimale (RP).


# --- 4. Quantités de vérification ------------------------------------------
# WS  : espérance des optima scénario par scénario (information parfaite)
# RP  : valeur du programme stochastique
# EEV : valeur de la décision du modèle moyen, évaluée sous l'aléa réel
# EVPI = RP - WS        (minimisation ; signes inversés en maximisation)
# VSS  = EEV - RP
# Ordre attendu en minimisation : WS <= RP <= EEV


# --- 5. Contrôles -----------------------------------------------------------
# Au moins deux contrôles indépendants, par exemple :
#   - recalcul à la main d'un scénario
#   - ordre WS / RP / EEV respecté
#   - cas limite : pénalité nulle, pénalité infinie, poids de risque nul


# --- 6. Écriture de results.json -------------------------------------------
