# -*- coding: utf-8 -*-
"""Genere un reference.tex pre-rempli dans chaque dossier de probleme.
Pre-rempli : titre, ensembles, parametres, quantites de verification, controles,
et les valeurs deja calculees quand elles existent.
A remplir par Thibault : variables, modele, proprietes du recours, remarque.
"""
import os, io

HEAD = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb,booktabs}

\title{@@id@@ --- @@title@@}
\author{}
\date{}

\begin{document}
\maketitle
\vspace{-2.2cm}

\section*{1. Lecture du probleme}

\paragraph{Ligne du temps.} % UNE phrase : ce qui est decide avant, quand l'alea se revele, ce qui est decide apres.
\textbf{A ECRIRE.}

\paragraph{Sens.} Il s'agit d'une \textbf{@@sense@@}. En @@sense@@ :
@@order@@, VSS $= @@vss@@$, EVPI $= @@evpi@@$.

\section*{2. Ensembles et indices}

@@sets@@

\section*{3. Parametres}

\begin{center}
\begin{tabular}{llr}
\toprule
Symbole & Signification & Valeur \\
\midrule
@@params@@
\bottomrule
\end{tabular}
\end{center}

@@paramnote@@

\section*{4. Variables de premier etage}

% Une seule copie, JAMAIS indexee par le scenario.
% Question a te poser : qu'est-ce qui doit etre fixe avant que l'alea se revele ?
\textbf{A ECRIRE.}

\section*{5. Variables de second etage}

% Une copie par scenario, indexee par s.
% Question a te poser, variable par variable : puis-je encore la choisir une fois l'alea connu ?
\textbf{A ECRIRE.}

\section*{6. Modele}

% Squelette a completer, puis retirer la ligne "A ECRIRE" ci-dessous.
% \begin{align}
%   \@@sense_cmd@@_{x \ge 0} \quad & \dots \\
%   \text{s.c.} \quad & \dots && \forall s \in S
% \end{align}

% Justifie en une ligne tout choix non evident : une egalite plutot qu'une inegalite,
% une borne, une variable ajoutee.
\textbf{A ECRIRE.}

\section*{7. Proprietes}

\paragraph{Recours fixe ?} % W depend-il du scenario ?
\textbf{A ECRIRE.}

\paragraph{Recours complet ou relativement complet ?} % Pour tout x admissible et tout scenario, existe-t-il un y ?
\textbf{A ECRIRE.}

\paragraph{Taille.} % nombre de variables et de contraintes en fonction de |S|
\textbf{A ECRIRE.}

\section*{8. Quantites de verification}

\begin{align*}
RP  &= @@sense_op@@_{x}\ \mathbb{E}_s\!\left[\,f(x, \xi_s)\,\right] && \text{le modele de la section 6,}\\
WS  &= \mathbb{E}_s\!\left[\ @@sense_op@@_{x}\ f(x, \xi_s)\ \right] && \text{une optimisation par scenario,}\\
EEV &= \mathbb{E}_s\!\left[\,f(x_{EV}, \xi_s)\,\right],\quad
       x_{EV} = \operatorname*{arg\,@@sense_cmd@@}_{x} f(x, \bar{\xi}).
\end{align*}

@@values@@

\section*{9. Controles}

@@controls@@

\section*{10. Remarque de modelisation}

% Ce que ce probleme apprend, et pourquoi il est dans la banque.
\textbf{A ECRIRE.}

\end{document}
"""

def tbl(rows):
    return " \\\\\n".join("%s & %s & %s" % r for r in rows) + " \\\\"

def ctrl(items):
    return "\n\n".join(r"\paragraph{(%s)} %s" % (chr(97+i), t) for i, t in enumerate(items))

SCEN3 = r"\[ s \in S = \{1,2,3\} \quad\text{: les trois scenarios de l'enonce.} \]"
SCEN4 = r"\[ s \in S = \{1,2,3,4\} \quad\text{: les quatre scenarios de l'enonce.} \]"

P = {}

P["p01_soufflerie"] = dict(id="P01", title="Creneaux de soufflerie", sense="minimisation",
 sets=SCEN4,
 params=[("$c_1,c_2$","cout d'un creneau reserve, subsonique / transonique","1 800 / 2 600 EUR"),
         ("$e_1,e_2$","sous-traitance en urgence, subsonique / transonique","4 200 / 5 600 EUR"),
         ("$a_1,a_2$","remboursement d'un creneau rendu","600 / 900 EUR"),
         ("$d^1_s,d^2_s$","essais demandes dans le scenario $s$","voir data.csv"),
         ("$p_s$","probabilite du scenario $s$","0,30 / 0,20 / 0,20 / 0,30")],
 paramnote=r"Demandes moyennes : 15 essais subsoniques, 8 transoniques.",
 values=r"""\begin{center}\begin{tabular}{lrr}\toprule
Grandeur & Decision & Valeur \\ \midrule
$RP$ & $(14, 10)$ & 54 560 EUR \\
$EEV$ & $(15, 8)$ & 56 580 EUR \\
$WS$ & par scenario & 47 800 EUR \\ \midrule
VSS & & 2 020 EUR \\ EVPI & & 6 760 EUR \\ \bottomrule
\end{tabular}\end{center}

Valeurs calculees et verifiees : ton modele doit les retrouver.""",
 controls=["Ordre $WS \\le RP \\le EEV$.",
           "Recalcul a la main du scenario $(18,10)$ a la decision $(14,10)$.",
           "Cas limite : sous-traitance tres chere, la decision doit tendre vers la couverture du pire scenario.",
           "Verifier que la substitution ne joue QUE du transonique vers le subsonique."])

P["p02_benevoles"] = dict(id="P02", title="Equipes de benevoles d'un festival", sense="minimisation",
 sets=SCEN4,
 params=[("$k$","cout d'une equipe engagee","140 EUR"),
         ("$g$","donation a une equipe inutile","90 EUR"),
         ("$a$","personnel d'agence, par heure et par personne","38 EUR"),
         ("$h$","minimum facture","6 heures"),
         ("$\\kappa$","visiteurs couverts","600"),
         ("$v_s$","frequentation du scenario $s$","24 / 30 / 36 / 42 milliers")],
 paramnote=r"\textbf{A trancher avant d'ecrire le modele} : 600 visiteurs par equipe ou par personne ? L'enonce est ambigu, rends-le coherent avec ton choix.",
 values=r"A calculer. Verifie que l'optimum entier differe de l'arrondi de la relaxation continue, sinon ajuste la donation et recalcule.",
 controls=["Ordre $WS \\le RP \\le EEV$.",
           "Optimum entier contre arrondi de la relaxation : donner les deux valeurs et l'ecart de cout.",
           "Cas limite : agence gratuite, la solution doit engager zero equipe.",
           "Coherence des unites : verifier le facteur huit entre equipe et personne."])

P["p03_drones"] = dict(id="P03", title="Bras de rotor de rechange", sense="minimisation",
 sets=SCEN3,
 params=[("$c$","achat d'un bras avant saison","95 EUR"),
         ("$u$","commande en express pendant la saison","310 EUR"),
         ("$r$","reprise par le fabricant en fin de saison","20 EUR"),
         ("$d_s$","bras casses dans le scenario $s$","2 / 4 / 6"),
         ("$p_s$","probabilite du scenario $s$","0,25 / 0,50 / 0,25")],
 paramnote=r"Esperance du nombre de casses : 4.",
 values=r"""\begin{center}\begin{tabular}{lrr}\toprule
Grandeur & Decision & Valeur \\ \midrule
$RP$ & $x^\star = 4$ & 525 EUR \\
$EEV$ & $x_{EV} = 4$ & 525 EUR \\
$WS$ & $2/4/6$ & 380 EUR \\ \midrule
VSS & & 0 EUR \\ EVPI & & 145 EUR \\ \bottomrule
\end{tabular}\end{center}

Valeurs calculees et verifiees. Le VSS nul est le point du probleme : dis-le en section 10.""",
 controls=["$VSS = 0$ exactement, pas approximativement.",
           "Recalcul a la main des trois scenarios en $x = 4$.",
           "Cas limite : reprise portee de 20 a 95 EUR, la commande doit augmenter.",
           "Ordre $WS \\le RP \\le EEV$, ici avec egalite a droite."])

P["p04_elevage"] = dict(id="P04", title="Assolement d'une ferme d'elevage", sense="maximisation",
 sets=SCEN3,
 params=[("$L$","surface totale","300 ha"),
         ("$y_{\\text{lait}}$","rendement laitier, annee ordinaire","9,5 t/ha"),
         ("$y_{\\text{boeuf}}$","rendement boeuf","0,55 t/ha"),
         ("$y_{\\text{agneau}}$","rendement agneau","0,38 t/ha"),
         ("$c$","couts par hectare","3 100 / 1 450 / 1 150 EUR"),
         ("$V$","volumes engages, lait et agneau","1 500 t / 32 t"),
         ("$\\pi^{c}$","prix contrat","480 / 7 400 EUR/t"),
         ("$\\pi^{m}$","prix marche au-dela","290 / 5 900 EUR/t"),
         ("$\\pi^{a}$","prix de rachat en dessous","620 / 9 100 EUR/t"),
         ("$\\pi^{b}$","prix du boeuf, sans palier","4 900 EUR/t"),
         ("$\\sigma_s$","multiplicateur de rendement","1,15 / 1,00 / 0,80")],
 paramnote=r"Trois variables par produit engage : vente sous contrat, vente au marche, rachat.",
 values=r"A calculer. Verifie les quatre points du plan.md : aucun atelier a zero, engagement depasse en bonne annee seulement, rachat en mauvaise annee seulement, et plus de surface engagee en stochastique qu'en moyen.",
 controls=["Ordre $EEV \\le RP \\le WS$ (maximisation).",
           "Recalcul a la main du scenario ordinaire.",
           "Cas limite : rendements deterministes, EVPI et VSS tombent a zero.",
           "Cas limite : prix de rachat ramene au prix contrat, la couverture disparait."])

P["p05_collecte_lait"] = dict(id="P05", title="Reseau de collecte laitiere", sense="minimisation",
 sets=SCEN3,
 params=[("$E$","routes du reseau","4, a definir"),
         ("$c_e$","capacite contractee, par millier de litres","180 a 340 EUR"),
         ("$q_e$","transport, par millier de litres","12 a 28 EUR"),
         ("$U$","capacite de l'usine","70 000 L/semaine"),
         ("$\\xi_s$","production totale des fermes","48 / 62 / 75 milliers de L"),
         ("$p_s$","probabilite du scenario $s$","0,25 / 0,50 / 0,25")],
 paramnote=r"\textbf{A construire avant le modele} : la topologie. Six fermes, quatre routes, un point de transfert, et la repartition de la production entre fermes. Remplis data.csv d'abord.",
 values=r"Deux modeles a ecrire : la version de l'enonce, dont le recours est infaisable, et la version reparee par une variable de lait non collecte penalisee. C'est la comparaison qui est le resultat.",
 controls=["Exhiber une capacite admissible dont le recours est infaisable.",
           "Montrer que le scenario humide est infaisable pour toute capacite, usine saturee.",
           "Verifier que la version penalisee est faisable pour toute capacite positive.",
           "Donner le cout de la version reparee, seule valeur comparable."])

P["p06_velos"] = dict(id="P06", title="Stock du matin a une station de velos", sense="minimisation",
 sets=r"\[ j \in J = \{1,\dots,30\} \quad\text{: les trente jours observes.} \]",
 params=[("$c$","cout journalier d'un velo en station","0,90 EUR"),
         ("$K$","nombre de bornettes","34"),
         ("$\\alpha$","niveau de service exige","0,90"),
         ("$\\xi_j$","departs observes le jour $j$","voir data.csv")],
 paramnote=r"Moyenne empirique proche de 23. La reponse est un quantile, pas une moyenne.",
 values=r"A calculer : le quantile empirique a 90 pour cent, la moyenne, et l'ecart de cout entre les deux decisions.",
 controls=["Compter les jours ou la demande depasse le stock retenu : au plus trois sur trente.",
           "Verifier que le stock immediatement inferieur viole la regle.",
           "Cas limite : niveau de service a 50 pour cent, on retombe sur la mediane.",
           "Ecrire aussi la version scenarios avec binaires et big-M, et verifier qu'elle donne le meme resultat."])

P["p07_blanchisserie"] = dict(id="P07", title="Stock de linge d'une blanchisserie", sense="minimisation",
 sets=r"\[ i \in I = \{A,B,C,D\} \quad\text{: les quatre hopitaux.} \]",
 params=[("$c$","preparation et livraison d'un paquet","4,10 EUR"),
         ("$\\alpha$","niveau de service JOINT exige","0,90"),
         ("$[\\underline{d_i},\\overline{d_i}]$","support de la demande","voir data.csv")],
 paramnote=r"Demandes uniformes discretes et independantes. Contrainte JOINTE : une matinee ou un seul hopital manque d'un paquet est un echec.",
 values=r"A calculer, pour les trois formulations : exacte par independance, Bonferroni, et scenarios avec binaires. L'ecart entre exacte et Bonferroni est un resultat a rapporter.",
 controls=["Simulation hors echantillon : taux de reussite conjoint au moins 0,90.",
           "Bonferroni au moins aussi cher que l'exacte.",
           "Cas limite : un seul hopital, jointe et individuelle coincident.",
           "Verifier que quatre individuelles a 0,90 donnent bien 0,656 de reussite conjointe."])

P["p08_navettes"] = dict(id="P08", title="Navettes d'un aeroport regional", sense="minimisation",
 sets=r"\[ f \in F = \{1,\dots,11\} \quad\text{: les onze vols du soir.} \]",
 params=[("$c$","affretement d'une navette","540 EUR"),
         ("$\\kappa$","passagers par navette sur le pic","88"),
         ("$\\alpha$","niveau de service exige","0,95"),
         ("$n_f$","passagers du vol $f$","voir data.csv"),
         ("$\\rho$","probabilite qu'un vol soit dans le pic","0,70")],
 paramnote=r"La demande est une somme de onze Bernoulli ponderees : loi exacte enumerable sur $2^{11} = 2048$ combinaisons.",
 values=r"A calculer : le nombre de navettes par la loi exacte, celui donne par une approximation normale de memes moments, et le taux de service reel de cette seconde decision.",
 controls=["La somme des probabilites enumerees vaut 1.",
           "Le taux de service de la decision retenue depasse 0,95, celui du cran inferieur non.",
           "Cas limite : toutes les probabilites a 1, la demande devient deterministe.",
           "Si loi exacte et approximation normale donnent la meme decision, deplacer une charge de vol."])

P["p09_fonderie"] = dict(id="P09", title="Couverture electrique d'une fonderie", sense="minimisation",
 sets=r"\[ s \in S = \{1,\dots,5\} \quad\text{: les cinq regimes de prix.} \]",
 params=[("$D$","consommation du trimestre","18 000 MWh"),
         ("$f$","prix forward","94 EUR/MWh"),
         ("$B$","taille d'un bloc","1 000 MWh"),
         ("$\\pi_s$","prix spot du scenario $s$","71 / 88 / 112 / 185 / 340 EUR/MWh"),
         ("$p_s$","probabilite du scenario $s$","0,40 / 0,25 / 0,20 / 0,10 / 0,05"),
         ("$\\alpha$","niveau de la CVaR","0,95")],
 paramnote=r"Le scenario le plus cher pese exactement 0,05 : la CVaR a 95 pour cent vaut donc exactement le cout de ce scenario, ce qui rend la reference verifiable a la main.",
 values=r"A calculer : decision en esperance, decision en CVaR, cout moyen de chacune. Verifier que poids de risque nul redonne la solution en esperance.",
 controls=["Poids de risque nul : on retrouve la solution en esperance.",
           "CVaR a 95 pour cent egale le cout du scenario a 340 EUR, pour chaque $x$ teste.",
           "La decision CVaR couvre strictement plus que la decision en esperance.",
           "Formulation de Rockafellar et Uryasev explicitement ecrite, avec $\\eta$ identifiee comme la VaR."])

P["p10_maintenance"] = dict(id="P10", title="Budget d'inspection d'un reseau d'eau", sense="minimisation",
 sets=SCEN4,
 params=[("$Z$","zones","centre, industriel, peripherie"),
         ("$c_z$","inspection, par km","3 100 / 1 900 / 1 400 EUR"),
         ("$B$","budget annuel","420 000 EUR"),
         ("$g$","reparation programmee","11 000 EUR"),
         ("$u_z$","defaillance non inspectee","64 000 / 38 000 / 21 000 EUR"),
         ("$\\lambda$","poids de risque","A FIXER"),
         ("$p_s$","probabilite du scenario $s$","0,45 / 0,30 / 0,20 / 0,05")],
 paramnote=r"\textbf{Deux decisions a prendre avant le modele} : la longueur de reseau par zone, que l'enonce ne donne pas (total 240 km), et le poids de risque, fixe ou laisse en frontiere.",
 values=r"A calculer. Si tu choisis la frontiere, donner la decision pour trois ou quatre valeurs du poids, avec le cout moyen et le semi-ecart de chacune.",
 controls=["$\\lambda = 0$ redonne exactement la solution en esperance.",
           "Le cout moyen croit avec $\\lambda$, le semi-ecart decroit : frontiere monotone.",
           "Recalcul a la main du scenario severe pour une allocation donnee.",
           "Verifier que le semi-ecart SUPERIEUR est bien linearise, et non un ecart-type symetrique."])

P["p11_eolienne"] = dict(id="P11", title="Transformateur de rechange, parc eolien en mer", sense="minimisation",
 sets=SCEN3,
 params=[("$c$","achat et stockage d'un rechange","18 000 EUR"),
         ("$u$","panne non couverte","450 000 EUR"),
         ("$d_s$","pannes dans le scenario $s$","0 / 1 / 2"),
         ("$p_s$","probabilite du scenario $s$","0,85 / 0,12 / 0,03"),
         ("$\\alpha$","niveau de la CVaR","0,95")],
 paramnote=r"Deux questions dans l'enonce, donc deux modeles : esperance, puis CVaR a 95 pour cent.",
 values=r"""\begin{center}\begin{tabular}{lrr}\toprule
$k$ & $\mathbb{E}[\text{cout}]$ & CVaR 95\% \\ \midrule
0 & 81 000 & 720 000 \\
1 & 31 500 & 288 000 \\
2 & 36 000 & 36 000 \\ \bottomrule
\end{tabular}\end{center}

Optimum en esperance : $k = 1$. Optimum en CVaR : $k = 2$. Valeurs calculees et verifiees.
Attention : la queue a 5 pour cent est a cheval sur deux scenarios, fais la moyenne ponderee.""",
 controls=["Les trois lignes du tableau, recalculees a la main.",
           "Poids de risque nul : on retrouve $k = 1$.",
           "Cas limite : niveau a 97 pour cent, la queue ne contient plus que le scenario a deux pannes, verifier que la reponse reste $k = 2$.",
           "Verifier que la CVaR n'est pas confondue avec le pire cas."])

P["p12_surbooking"] = dict(id="P12", title="Surbooking d'un train de nuit", sense="maximisation",
 sets=r"\[ s \in S = \{1,\dots,7\} \quad\text{: les sept niveaux de no-show.} \]",
 params=[("$K$","places","312"),
         ("$r$","prix d'un billet","89 EUR"),
         ("$g$","indemnisation d'un refuse","240 EUR"),
         ("$\\xi_s$","no-shows du scenario $s$","8 / 14 / 19 / 23 / 28 / 33 / 41"),
         ("$p_s$","probabilite du scenario $s$","0,10 / 0,15 / 0,20 / 0,20 / 0,15 / 0,12 / 0,08")],
 paramnote=r"Fractile critique attendu : $r/(r+g) = 89/329 \approx 0{,}27$. On vise le BAS de la distribution des no-shows.",
 values=r"A calculer : le surbooking optimal, le profit correspondant, et le profit sans surbooking. L'ecart est l'argument commercial.",
 controls=["Condition marginale verifiee des deux cotes de l'optimum.",
           "Cas limite : indemnisation a 10 000 EUR, le surbooking tombe a zero.",
           "Cas limite : indemnisation nulle, le surbooking va au maximum des no-shows.",
           "Verifier le SENS du fractile : 0,27 et non 0,73."])

P["p13_sols"] = dict(id="P13", title="Analyse groupee d'echantillons de sol", sense="minimisation",
 sets=r"% Pas de scenarios : une esperance a minimiser sur un entier.",
 params=[("$N$","parcelles","1 000"),
         ("$p$","probabilite de contamination","0,05"),
         ("$c$","prix d'une analyse","46 EUR"),
         ("$k$","taille d'un lot","la decision")],
 paramnote=r"Pas de solveur ici. Derive l'esperance toi-meme plutot que de la recopier.",
 values=r"""$\mathbb{E}[M(k)] = N/k + N\left(1 - (1-p)^k\right)$, valant 435,5 en $k=4$ et 426,2 en $k=5$.

Optimum exact : $k = 5$. Approximation $1/\sqrt{p} = 4{,}47$, donc $k = 4$ apres arrondi.
Ecart 2,2 pour cent. Les deux chiffres dans results.json : c'est la comparaison qui est le resultat.""",
 controls=["Balayage de $k$ de 2 a 30 : courbe en U, minimum unique.",
           "Cas limite : $p = 0{,}5$, le groupage ne rapporte plus rien.",
           "Verifier que $\\mathbb{E}[M(1)] = N$ exactement.",
           "Donner le cout en euros de l'ecart entre $k=4$ et $k=5$."])

P["p14_base_isolee"] = dict(id="P14", title="Approvisionnement en eau d'une base isolee", sense="minimisation",
 sets=SCEN4,
 params=[("$c$","eau embouteillee livree par le navire","310 EUR/m3"),
         ("$m$","eau fondue, cout en carburant","95 EUR/m3"),
         ("$u$","largage d'urgence","2 400 EUR/m3"),
         ("$v$","valeur du report en fin de saison","120 EUR/m3"),
         ("$D$","consommation de la saison","520 m3"),
         ("$\\xi_s$","production du fondoir","180 / 240 / 300 / 340 m3"),
         ("$p_s$","probabilite du scenario $s$","0,15 / 0,30 / 0,35 / 0,20")],
 paramnote=r"Trois questions dans l'enonce, donc trois modeles : garanti, stochastique, et la comparaison.",
 values=r"Plan garanti : $520 - 180 = 340$ m3, lisible sans solveur, il sert de controle. Plan stochastique a calculer, strictement inferieur a 340. Prix de la garantie = difference des couts moyens.",
 controls=["Le plan garanti couvre les quatre scenarios sans largage.",
           "Le plan stochastique utilise le largage dans un scenario au moins, et pas dans tous.",
           "Cas limite : largage a 310 EUR, le chargement optimal tombe nettement.",
           "Si le plan stochastique vaut aussi 340, le largage est trop cher : baisser et tout recalculer."])

P["p15_microcentrale"] = dict(id="P15", title="Droits d'eau d'une microcentrale", sense="minimisation",
 sets=SCEN3,
 params=[("$c$","achat d'un droit","14 EUR/MWh"),
         ("$X$","plafond reglementaire","600 MWh"),
         ("$F$","contrat ferme","600 MWh"),
         ("$u$","achat sur le marche pour combler","95 EUR/MWh"),
         ("$r$","vente du surplus","9 EUR/MWh"),
         ("$\\sigma_s$","taux de conversion","0,70 / 0,90 / 1,00"),
         ("$p_s$","probabilite du scenario $s$","1/3 chacun")],
 paramnote=r"La production vaut le minimum entre les droits convertis et ce que la machine peut produire. Pose-le explicitement : c'est ce minimum qui sature.",
 values=r"""\begin{center}\begin{tabular}{lr}\toprule
Grandeur & Valeur \\ \midrule
Decision optimale & 600 MWh \\
Optimum par scenario & 600 dans les trois \\
$RP = EEV = WS$ & 16 000 EUR \\ \midrule
EVPI & 0 \\ VSS & 0 \\ \bottomrule
\end{tabular}\end{center}

Valeurs calculees et verifiees. EVPI et VSS nuls sont le point du probleme : dis-le en section 10.""",
 controls=["Resoudre scenario par scenario : la decision doit etre 600 dans les trois.",
           "EVPI et VSS exactement nuls, pas approximativement.",
           "Cas limite : plafond porte a 900, EVPI doit redevenir strictement positif.",
           "Si ce dernier controle echoue, le calibrage est a revoir."])

for folder, d in P.items():
    mx = d["sense"] == "maximisation"
    subs = dict(
        id=d["id"], title=d["title"], sense=d["sense"],
        order=r"$EEV \le RP \le WS$" if mx else r"$WS \le RP \le EEV$",
        vss="RP - EEV" if mx else "EEV - RP",
        evpi="WS - RP" if mx else "RP - WS",
        sense_cmd="max" if mx else "min",
        sense_op="\\max" if mx else "\\min",
        sets=d["sets"], params=tbl(d["params"]), paramnote=d["paramnote"],
        values=d["values"], controls=ctrl(d["controls"]))
    out = HEAD
    for k, v in subs.items():
        out = out.replace("@@%s@@" % k, v)
    path = os.path.join("..", folder, "reference.tex")
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print("ecrit :", folder)
