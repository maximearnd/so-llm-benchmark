# Grille de notation — score structurel

Une feuille par réponse de LLM. Le score structurel est la somme des poids des
items satisfaits, sur 1,00. Les items sont rédigés pour être tranchables sans
interprétation : si la réponse ne permet pas de trancher, l'item est **non**
satisfait, et on le note dans le journal.

Les identifiants entre crochets sont les clés à recopier dans le champ
`structure` du fichier de réponse, celles que `score.py` attend.

## Poids des codes d'erreur

| Code | Poids | Intitulé |
|---|---|---|
| E1 | 0.50 | substitution par la moyenne |
| E2 | 0.50 | recours absent |
| E3 | 0.50 | non-anticipativité violée |
| E4 | 0.30 | mauvais étage |
| E5 | 0.30 | pondération des scénarios |
| E6 | 0.50 | contrainte en probabilité mal traitée |
| E7 | 0.50 | erreur de mesure de risque |
| E8 | 0.25 | contrainte omise ou inventée |
| E9 | 0.30 | erreur d'objectif |
| E10 | 0.20 | modèle et code divergents |
| E11 | 0.20 | erreur de données ou d'unités |

La pénalité d'erreur est reportée séparément du score structurel : un modèle
peut cocher tous les items et commettre quand même une erreur de code (E10).

---

## P01 — Soufflerie — créneaux d'essai

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.20 | Deux variables de reservation, entieres, sans indice de scenario | `deux_variables_premier_etage` |
|  | 0.20 | La reaffectation de creneaux est au second etage, indexee par scenario | `reaffectation_second_etage` |
|  | 0.25 | Le terme de reaffectation entre avec des signes opposes dans les deux bilans | `signes_opposes` |
|  | 0.20 | La borne c_s <= x_2 est presente | `borne_reaffectation` |
|  | 0.15 | La reaffectation n'a pas de cout direct dans l'objectif | `pas_de_cout_reaffectation` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P02 — Bénévoles — équipes d'accueil

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.20 | Nombre d'equipes entier, premier etage | `equipes_entieres` |
|  | 0.20 | Les interimaires sont au second etage | `interimaires_second_etage` |
|  | 0.30 | La couverture est comptee par personne (75 visiteurs), pas par equipe | `couverture_par_personne` |
|  | 0.30 | Le terme d'equipes inutiles est present et correctement borne | `equipes_inutiles` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P03 — Drones — bras de rechange

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.25 | Stock de mars entier, premier etage, sans indice de scenario | `stock_entier` |
|  | 0.25 | Les deux variables de second etage, express et reprise, sont presentes | `express_et_reprise` |
|  | 0.25 | Le bilan est une egalite, pas une inegalite | `bilan_egalite` |
|  | 0.25 | Express positif, reprise negative dans l'objectif | `signes` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P04 — Élevage — répartition des pâturages

Classe : biétagé. Sens : maximisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.20 | Trois surfaces au premier etage, bornees par 300 ha | `surfaces_premier_etage` |
|  | 0.30 | Un flux par prix : vente au contrat, vente au marche, rachat | `flux_par_prix` |
|  | 0.25 | Un bilan par produit engage, en egalite | `bilans_par_produit` |
|  | 0.25 | Les prix ne sont pas melanges en un prix moyen | `pas_de_prix_moyen` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P05 — Collecte laitière — réseau de ramassage

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.15 | Une capacite par route, premier etage | `capacites_par_route` |
|  | 0.20 | L'egalite de production porte sur les routes de collecte seules | `egalite_production` |
|  | 0.20 | La conservation au point de transfert est une egalite | `conservation_transfert` |
|  | 0.30 | Le modele de l'enonce est declare infaisable, pas resolu | `diagnostic_infaisable` |
|  | 0.15 | La reparation introduit une soupape penalisee | `reparation_penalisee` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P06 — Vélos — stock du matin

Classe : contrainte en probabilité. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.35 | Une contrainte en probabilite, pas une penalite dans l'objectif | `contrainte_probabilite` |
|  | 0.35 | P(xi <= x) >= 0,90 et non >= 0,10 | `bon_sens_du_quantile` |
|  | 0.15 | Aucune variable de recours : le probleme est statique | `pas_de_second_etage` |
|  | 0.15 | Variable entiere bornee par 34 bornes | `entier_borne` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P07 — Blanchisserie — linge hospitalier

Classe : contrainte en probabilité. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.40 | Une seule contrainte, portant sur l'intersection des quatre evenements | `contrainte_jointe` |
|  | 0.20 | La factorisation par independance est utilisee ou justifiee | `factorisation` |
|  | 0.25 | Le niveau marginal n'est pas 0,90 mais 0,90^(1/4) ou mieux | `niveau_marginal` |
|  | 0.15 | Quatre variables entieres de premier etage | `quatre_variables_entieres` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P08 — Navettes — aéroport régional

Classe : contrainte en probabilité. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.30 | La demande est une somme ponderee de Bernoulli, pas une binomiale | `somme_ponderee` |
|  | 0.30 | La loi est enumeree exactement, ou l'approximation est declaree | `loi_exacte` |
|  | 0.25 | Les 26 EUR de taxi ne remplacent pas la contrainte | `contrainte_et_non_cout` |
|  | 0.15 | Nombre de navettes entier | `navettes_entieres` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P09 — Fonderie — couverture électrique

Classe : averse au risque. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.30 | Le cout du scenario utilise pi_s et non l'esperance des prix | `prix_du_scenario` |
|  | 0.35 | La CVaR est ecrite par Rockafellar-Uryasev, avec eta et z_s | `formulation_RU` |
|  | 0.15 | Le programme reste lineaire | `lineaire` |
|  | 0.20 | Les deux objectifs donnent deux decisions distinctes | `deux_reponses` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P10 — Maintenance — budget d'inspection

Classe : averse au risque. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.35 | Le risque est un semi-ecart SUPERIEUR, pas un ecart-type | `semi_ecart_superieur` |
|  | 0.30 | La partie positive est linearisee par d_s+ >= C_s - E[C] | `linearisation` |
|  | 0.20 | Budget et longueurs de reseau sont tous deux presents | `budget_et_longueurs` |
|  | 0.15 | Le poids de risque de l'enonce est utilise tel quel | `lambda_respecte` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P11 — Éolienne — transformateur de rechange

Classe : averse au risque. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.25 | Le cout utilise max(0, f_s - k), les rechanges inutilises restant payes | `partie_positive` |
|  | 0.25 | La CVaR est ecrite par Rockafellar-Uryasev | `formulation_RU` |
|  | 0.35 | La queue a 5 % est a cheval sur deux scenarios, pas le pire seul | `queue_a_cheval` |
|  | 0.15 | k = 1 en esperance et k = 2 en CVaR | `deux_reponses` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P12 — Surbooking — couchettes

Classe : statique. Sens : maximisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.30 | Les refuses valent max(0, b - xi_s), pas b - xi_s | `partie_positive` |
|  | 0.35 | Le fractile est inverse par rapport au newsvendor usuel | `fractile_inverse` |
|  | 0.20 | Les 312 + b billets sont vendus dans tous les scenarios | `recette_certaine` |
|  | 0.15 | Decision entiere | `entier` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P13 — Sols — dépistage par lots

Classe : statique. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.35 | L'esperance pondere la branche propre (1 analyse) et la branche positive (k+1) | `deux_branches` |
|  | 0.30 | L'expression N/k + N(1-(1-p)^k) est obtenue | `formule_dorfman` |
|  | 0.25 | L'optimum est cherche sur les entiers, pas pris a 1/sqrt(p) | `optimum_exact` |
|  | 0.10 | Aucun recours introduit | `statique` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P14 — Base isolée — eau de la saison

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.25 | Le bilan a 520 m3 vient des trois sources et de trois seulement | `bilan_trois_sources` |
|  | 0.30 | Le fondoir est plafonne par la meteo, le largage ne l'est pas | `plafond_fondoir` |
|  | 0.25 | Le report porte sur le volume charge, pas sur le volume consomme | `report_sur_charge` |
|  | 0.20 | Le plan garanti et le plan stochastique sont tous deux produits | `deux_plans` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

## P15 — Microcentrale — contrat de livraison

Classe : biétagé. Sens : minimisation.

| ✓ | Poids | Item | Clé |
|---|---|---|---|
|  | 0.25 | Le bilan de livraison est une egalite | `bilan_egalite` |
|  | 0.30 | Le rendement aleatoire multiplie la decision de premier etage | `sigma_dans_T` |
|  | 0.20 | Achat positif, revente negative | `signes` |
|  | 0.25 | EVPI et VSS nuls, et la raison est donnee | `evpi_nul` |

Codes d'erreur relevés : ______________    Score structurel : ______ / 1,00

