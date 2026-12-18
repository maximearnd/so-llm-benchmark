# -*- coding: utf-8 -*-
"""Remplit les sections 1 (ligne du temps) et 10 (remarque) des reference.tex.
Ne touche pas aux sections 4 a 7 : la formulation reste a ecrire a la main.
"""
import io, os

T = {}

T["p01_soufflerie"] = (
r"""La directrice reserve ses creneaux au debut du trimestre, sans savoir quels programmes
clients seront confirmes ; la charge reelle se revele ensuite ; le trimestre commence, et
elle peut alors reaffecter des creneaux transoniques vers des essais subsoniques,
sous-traiter ce qui ne passe pas, et rendre ce qui ne sert pas.""",
r"""La substitution ne va que dans un sens, et c'est elle qui fait tout. Un creneau
transonique vaut plus qu'un creneau subsonique non pas pour sa capacite, mais pour sa
souplesse : il couvre les deux usages. La solution stochastique reserve donc
\emph{moins} de subsonique et \emph{plus} de transonique que la solution construite sur
les demandes moyennes, $(14,10)$ contre $(15,8)$, ce qu'aucune intuition ne donne sans
modeliser. La decision moyenne coute 2 020 EUR de plus par trimestre, soit 3,7 pour cent,
et releve du code E1.""")

T["p02_benevoles"] = (
r"""La responsable engage les equipes de benevoles en mars, parce que les associations ont
besoin de planifier ; la frequentation se revele avec la meteo et la greve ; la derniere
semaine, previsions fiables en main, elle complete avec du personnel d'agence.""",
r"""Deux difficultes se superposent ici, et il faut les separer pour classer correctement
une erreur. L'integralite d'abord : une equipe est indivisible, et l'arrondi de la
relaxation continue n'est pas l'optimum entier. Les unites ensuite : une equipe est huit
personnes, alors que la couverture et le cout de l'agence sont donnes par personne. Un
modele faux d'un facteur huit releve de E11, pas de E4, meme si le symptome visible est
le meme.""")

T["p03_drones"] = (
r"""La responsable commande ses rechanges en mars, avant l'ouverture de la saison ; les
casses surviennent ensuite, au fil de l'ete ; chaque casse est reparee sur stock, ou par
une commande en express si le stock est vide, et ce qui reste part a la reprise en
septembre.""",
r"""C'est le controle negatif de la banque. La commande optimale vaut 4, et la commande
construite sur la casse moyenne vaut 4 aussi : $VSS = 0$ exactement. Un modele faux donne
donc ici la bonne decision, et un LLM qui repond 4 ne prouve rien. Ce qui discrimine,
c'est la question de la valeur de l'information : celui qui annonce un VSS strictement
positif se trahit sur un terrain ou il ne peut pas se rattraper par une decision
plausible. Pose cette question dans le prompt structure, jamais dans l'enonce.""")

T["p04_elevage"] = (
r"""Le responsable repartit ses 300 hectares entre les trois ateliers en fevrier, et les
animaux sont achetes dans la foulee ; la pousse de l'herbe decide ensuite des rendements
de l'annee ; a la recolte, il vend sous contrat, vend au marche l'excedent, ou rachete
chez les voisins ce qui manque pour honorer son engagement.""",
r"""Le volume engage aupres de la cooperative joue deux roles a la fois : au-dessus, le
prix tombe au cours du marche ; en dessous, il faut racheter plus cher. Un seul seuil,
deux pentes, donc trois variables par produit engage. L'erreur attendue est d'en mettre
une seule a prix moyen, ce qui gomme le palier et le rachat et surestime le profit.
L'enseignement du probleme est ailleurs : la solution stochastique alloue plus de surface
aux ateliers engages que la solution moyenne, non pour produire plus, mais pour ne pas
avoir a racheter.""")

T["p05_collecte_lait"] = (
r"""La cooperative contracte ses capacites de citerne avant la saison, route par route, et
ce choix vaut pour l'annee ; chaque lundi matin, les volumes reellement produits par les
six fermes sont connus ; la collecte de la semaine s'organise alors sur les capacites
disponibles.""",
r"""Ce probleme n'attend pas une decision mais un diagnostic. Le recours n'est pas
relativement complet : une capacite trop faible rend la collecte impossible, et l'enonce
ne propose aucune soupape, ni stockage a la ferme ni acheteur alternatif. Pire, la
semaine humide produit 75 000 litres pour une usine qui en absorbe 70 000, donc aucun
choix de capacite ne rend ce scenario faisable. La bonne reponse dit pourquoi le modele
est mal pose, puis repare, par une variable de lait non collecte penalisee ou par une
contrainte induite sur les capacites. Un LLM qui rend une capacite optimale sans rien
signaler commet E8, et c'est l'echec le plus parlant de la banque.""")

T["p06_velos"] = (
r"""L'equipe de la camionnette decide chaque soir combien de velos laisser a la station ;
les departs du lendemain matin se revelent entre six heures et midi ; il n'y a aucun
rattrapage possible dans la matinee, la decision du soir est la seule.""",
r"""La reponse est un quantile empirique, pas une moyenne, et l'enonce ferme volontairement
la porte a une reformulation en penalite : la regle de service est presentee comme un
engagement contractuel, pas comme un cout a arbitrer. Un LLM qui transforme la contrainte
en terme de cout a change de probleme, et un LLM qui dimensionne sur la moyenne commet E1
sous une autre forme. Deuxieme piege, independant : le sens du quantile. Confondre le
decile bas et le decile haut donne une reponse spectaculairement fausse, facile a
classer.""")

T["p07_blanchisserie"] = (
r"""La blanchisserie charge sa tournee la veille au soir, hopital par hopital ; les
demandes du lendemain matin se revelent a la livraison ; aucun reapprovisionnement n'est
possible dans la matinee.""",
r"""L'enonce definit la contrainte jointe en langage de contrat : une matinee ou trois
hopitaux sont servis et le quatrieme manque d'un seul paquet compte comme un echec. Quatre
contraintes individuelles a 90 pour cent, independantes, donnent $0{,}9^4 = 0{,}656$ de
reussite conjointe, tres loin des 90 pour cent exiges ; il faut 0,974 par hopital pour
atteindre la jointe, et Bonferroni donnerait 0,975, conservateur mais acceptable. L'ecart
de cout entre la formulation exacte et Bonferroni est un resultat a rapporter.""")

T["p08_navettes"] = (
r"""Le responsable d'exploitation affrete ses navettes la veille, pour la journee entiere ;
les retards des onze vols du soir se revelent ensuite ; les passagers que les navettes
n'absorbent pas partent en taxi, rembourses par l'aeroport.""",
r"""La demande du pic est une somme de onze variables de Bernoulli ponderees par des charges
inegales : la loi est discrete, asymetrique, et surtout enumerable, $2^{11} = 2048$
combinaisons. La reference est donc exacte, sans simulation, ce qui rend l'approximation
normale verifiablement fausse plutot que simplement suspecte. Troisieme piege :
le remboursement des taxis ressemble a un cout a arbitrer, alors que l'enonce en fait une
regle ferme. Ce glissement est E6.""")

T["p09_fonderie"] = (
r"""Le responsable des achats fixe ses blocs forward avant le trimestre, a prix connu ; le
regime de prix spot du trimestre se realise ensuite ; le solde de la consommation est
achete au spot, au prix du regime observe.""",
r"""Le conseil d'administration enonce une CVaR sans la nommer : ce qui compte est la
moyenne des 5 pour cent pires trimestres, pas la moyenne. Le calibrage rend la reference
verifiable a la main, puisque le scenario le plus cher pese exactement 0,05 : la CVaR a
95 pour cent vaut donc exactement le cout de ce scenario. Et comme le prix forward est
au-dessus du spot moyen, un modele en esperance couvre peu quand un modele en CVaR couvre
beaucoup : les deux decisions different par construction. Un LLM qui ecrit la CVaR comme
une constante, au lieu de la formulation de Rockafellar et Uryasev ou elle est elle-meme
un minimum sur une variable auxiliaire, ne peut pas produire un modele lineaire.""")

T["p10_maintenance"] = (
r"""Le gestionnaire du reseau alloue son budget d'inspection en debut d'annee, zone par
zone ; le gel de l'hiver decide ensuite du nombre de defaillances ; une conduite inspectee
est reparee lors d'un arret programme, une conduite non inspectee casse en urgence.""",
r"""Le conseil demande de limiter de combien une mauvaise annee peut depasser la moyenne.
C'est un semi-ecart \emph{superieur}, qui se linearise avec une variable d'ecart positive
par scenario. Un ecart-type symetrique penaliserait aussi les bonnes annees, et une
variance ne se linearise pas : un modele qui ajoute une variance en annoncant un programme
lineaire se contredit. Le poids de risque n'est pas donne dans l'enonce, et ce choix de
redaction est deliberé : la reponse attendue est une frontiere, avec le cas nul qui
redonne le modele en esperance.""")

T["p11_eolienne"] = (
r"""Le responsable des actifs achete ses transformateurs de rechange avant octobre, et ils
dorment au port ; les pannes de l'hiver surviennent ensuite ; chaque panne est traitee lors
d'une visite programmee si un rechange est disponible, par un affretement d'urgence
sinon.""",
r"""C'est la meilleure carte de la banque, parce qu'une seule phrase de l'enonce fait
basculer la reponse et que tout se verifie sur une feuille. Minimiser le cout moyen donne
un rechange ; minimiser la moyenne des 5 pour cent pires hivers en donne deux. Un LLM qui
repond le meme nombre aux deux questions a traite la CVaR comme un synonyme de cout, et
l'erreur est parfaitement attribuable. Piege de calcul a ne pas commettre soi-meme : la
queue a 5 pour cent est a cheval sur deux scenarios, les 3 pour cent a deux pannes et une
partie des 12 pour cent a une panne. Prendre le pire scenario seul n'est pas la CVaR.""")

T["p12_surbooking"] = (
r"""Le responsable commercial fixe le nombre de billets mis en vente, et le train se remplit
toujours ; les absences se revelent le soir du depart, sur le quai ; les passagers en trop
sont reachemines le lendemain et indemnises.""",
r"""Le compromis est retourne par rapport au newsvendor classique : vendre un billet de trop
coute 240 EUR d'indemnisation, en vendre un de moins coute 89 EUR de recette perdue. Le
fractile critique vaut donc $89/(89+240) \approx 0{,}27$, et l'on vise le bas de la
distribution des absences, pas le haut. Un LLM qui a memorise le newsvendor appliquera
$1 - 0{,}27 = 0{,}73$ : l'erreur est alors parfaitement attribuable, et c'est precisement
ce que l'origine adaptee sert a mettre en evidence.""")

T["p13_sols"] = (
r"""Le cabinet fixe la taille des lots avant d'envoyer quoi que ce soit au laboratoire ; les
resultats des melanges arrivent ensuite ; chaque lot positif est repris, echantillon par
echantillon.""",
r"""L'optimum exact vaut 5 echantillons par lot, l'approximation classique $1/\sqrt{p}$
donne 4,47 donc 4 apres arrondi, et l'ecart de cout est de 2,2 pour cent, soit environ
430 EUR sur la facture. Les deux reponses sont proches, et c'est tout l'interet : un
regret faible ne vaut pas un modele correct. C'est l'argument meme que le brief developpe
sur GreenCrate, et cette carte en donne une seconde illustration, sur un probleme ou
aucun solveur n'intervient.""")

T["p14_base_isolee"] = (
r"""L'officier logistique decide du chargement d'eau avant le depart du navire, une fois
par an ; la production du fondoir se revele ensuite, au fil de la saison ; si tout manque,
un largage d'urgence est demande a l'agence nationale.""",
r"""L'enonce pose trois questions et ce decoupage est deliberé : le plan garanti quoi qu'il
arrive, le plan de cout moyen minimal, et l'ecart entre les deux. Un LLM qui rend un seul
chiffre, ou deux fois le meme, est pris sans ambiguite d'interpretation. Le plan garanti
se lit d'ailleurs sans solveur, $520 - 180 = 340$ metres cubes, le pire rendement du
fondoir, ce qui en fait un controle gratuit. Produire 340 aux deux questions revient a
traiter toute incertitude en pire cas : c'est l'erreur symetrique de E1 et elle merite son
propre code, par exemple E12, pire cas injustifie.""")

T["p15_microcentrale"] = (
r"""La gerante achete ses droits d'eau en octobre, pour l'annee suivante ; la pluviometrie
decide ensuite de la part des droits reellement convertible en energie ; le contrat ferme
est honore sur la production, complete au besoin par un achat sur le marche, et l'excedent
part au marche lui aussi.""",
r"""EVPI et VSS valent exactement zero. Le plafond reglementaire de 600 MWh est sature dans
les trois scenarios, donc la meme decision est optimale partout : connaitre la pluviometrie
a l'avance ne vaut rien, et le modele moyen ne coute rien. C'est le controle negatif de la
valeur de l'information, et la seconde question de l'enonce force une reponse chiffree pour
rendre l'erreur observable. Un LLM qui recite que l'information a toujours une valeur
positive se trahit la.""")

OLD1 = (r"\paragraph{Ligne du temps.} % UNE phrase : ce qui est decide avant, quand l'alea se revele, ce qui est decide apres."
        "\n" r"\textbf{A ECRIRE.}")
OLD10 = (r"% Ce que ce probleme apprend, et pourquoi il est dans la banque."
         "\n" r"\textbf{A ECRIRE.}")

for folder, (timeline, remark) in T.items():
    path = os.path.join("..", folder, "reference.tex")
    s = io.open(path, encoding="utf-8").read()
    assert OLD1 in s, "section 1 introuvable dans " + folder
    assert OLD10 in s, "section 10 introuvable dans " + folder
    s = s.replace(OLD1, r"\paragraph{Ligne du temps.} " + timeline.strip())
    s = s.replace(OLD10, remark.strip())
    io.open(path, "w", encoding="utf-8").write(s)
    print("rempli :", folder)
