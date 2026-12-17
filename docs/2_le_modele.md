# 2. Le modèle : combien de dette une centrale solaire peut-elle supporter ?

## Le cas étudié

Une centrale solaire fictive de **50 MW** dans le sud de la France. Toutes les hypothèses sont en haut de `main.py` et peuvent être modifiées.

| Hypothèse                | Valeur                                 | Ce que ça veut dire                                                   |
| ------------------------ | -------------------------------------- | --------------------------------------------------------------------- |
| Coût de construction     | 0,75 M€ par MW, soit 37,5 M€           | ce qu'il faut financer au départ                                      |
| Production               | 1 200 MWh par MW et par an             | dépend de l'ensoleillement                                            |
| Dégradation              | 0,4 % par an                           | les panneaux perdent un peu de rendement chaque année                 |
| Prix de vente            | 60 €/MWh, indexé de 1 % par an         | fixé par contrat pour toute la durée                                  |
| Coûts d'exploitation     | 14 000 € par MW et par an, +2 % par an | maintenance, assurance, loyer du terrain                              |
| Impôt                    | 25 %                                   | taux de l'impôt sur les sociétés en France                            |
| Durée de vie             | 25 ans                                 | durée d'exploitation                                                  |
| Prêt                     | 18 ans à 4,5 %                         | conditions de la banque                                               |
| DSCR exigé par la banque | 1,20                                   | chaque année, le cash doit couvrir 1,2 fois ce qu'on doit à la banque |

Ces chiffres sont des ordres de grandeur réalistes, mais ce ne sont pas ceux d'un projet réel.

## Étape 1 : le cash disponible pour la dette (CFADS)

Chaque année, le modèle calcule :

```
Production    = capacité × heures × (1 − dégradation)^année
Chiffre d'affaires = production × prix
EBITDA        = chiffre d'affaires − coûts d'exploitation
CFADS         = EBITDA − impôt
```

Le **CFADS** (_Cash Flow Available for Debt Service_) est l'argent qui reste pour payer la banque. C'est **le chiffre le plus important** du modèle : tout le reste en découle.

Une subtilité : l'impôt dépend des intérêts, qui sont déductibles, et les intérêts dépendent de la dette, qui dépend elle-même du CFADS, donc de l'impôt. C'est une **référence circulaire**, un problème classique en modélisation financière. Le programme la résout en recalculant plusieurs fois jusqu'à ce que les chiffres se stabilisent.

## Étape 2 : dimensionner la dette avec le DSCR

Le **DSCR** (_Debt Service Coverage Ratio_) compare le cash disponible à ce qu'on doit payer à la banque chaque année :

```
DSCR = CFADS / (intérêts + remboursement du capital)
```

Un DSCR de 1,20 veut dire que chaque année, le projet génère 20 % de plus que ce qu'il doit à la banque. Cette marge protège le prêteur si le soleil est moins généreux ou si les coûts dérapent. Selon les manuels, les banques demandent en général entre 1,20 et 1,40 pour un projet solaire ou éolien avec un prix garanti, et plus quand le prix n'est pas garanti.

Plutôt que de rembourser la même somme chaque année, on **« sculpte »** la dette : chaque échéance est fixée à exactement CFADS ÷ 1,20. La dette maximale est alors la valeur actuelle de toutes ces échéances. C'est la méthode utilisée en pratique.

Résultat : la centrale peut emprunter **28,3 M€, soit 75 % de son coût**. Les actionnaires apportent les 9,2 M€ restants.

![Le prêt est remboursé en 18 ans](../2_debt_balance.png)

## Étape 3 : qui touche quoi

Le cash suit un ordre strict, la **cascade des flux** (_cash flow waterfall_) : d'abord la banque, ensuite les actionnaires. Pendant les 18 ans du prêt, l'essentiel part au remboursement ; ensuite, tout revient aux actionnaires.

![Cascade des flux](../1_cash_waterfall.png)

Deux rentabilités à distinguer :

- **Le TRI projet (5,4 %)** : la rentabilité de la centrale elle-même, comme si on l'avait payée sans emprunter.
- **Le TRI actionnaires (6,7 %)** : la rentabilité pour ceux qui ont apporté les fonds propres, une fois la banque payée.

La dette coûte 4,5 % et le projet rapporte 5,4 %. Emprunter fait donc monter la rentabilité des actionnaires : c'est **l'effet de levier**.

## Étape 4 : les tests de résistance

Une fois le prêt signé, on teste ce qui se passe si une hypothèse est fausse. Le prêt ne change pas, seule la réalité change.

![Tests de résistance](../3_stress_tests.png)

| Scénario                    | DSCR minimum | TRI actionnaires |
| --------------------------- | -----------: | ---------------: |
| Cas de base                 |         1,20 |            6,7 % |
| Prix −10 %                  |         1,06 |            3,9 % |
| Moins de soleil (P90, −8 %) |         1,09 |            4,5 % |
| Coûts d'exploitation +20 %  |         1,13 |            5,5 % |
| Construction +10 %          |         1,21 |            4,6 % |

Ce que j'en retiens :

- **Les actionnaires prennent le choc en premier.** Ils sont payés après la banque, donc leur rentabilité baisse beaucoup plus vite que la marge de la banque.
- **Le prix de vente est le risque le plus fort.** C'est pour ça que les projets cherchent à le sécuriser par un contrat long terme.
- **Le « P90 »** est un vocabulaire propre au solaire et à l'éolien. Les experts estiment une production qui a 90 % de chances d'être dépassée sur une année. Les banques dimensionnent souvent la dette sur ce scénario prudent plutôt que sur la production moyenne (le « P50 »).
- **Un dépassement du coût de construction** ne touche pas le DSCR, puisque le prêt est déjà fixé, mais les actionnaires doivent payer la différence. C'est pour ça que le contrat avec le constructeur, à prix fixe, est si important. Sur un chantier, c'est le risque que j'ai vu de plus près.

## Les limites de mon modèle

Un vrai modèle de banque est beaucoup plus détaillé : calcul mois par mois, période de construction avec intérêts intermédiaires, compte de réserve pour la dette, TVA, frais de mise en place, coût de démantèlement en fin de vie, ratios supplémentaires comme le LLCR. J'ai volontairement gardé l'essentiel pour bien comprendre la logique : le cash produit par le projet décide de tout.

## Sources

- Yescombe, E. R. (2014). _Principles of Project Finance_, 2e éd. Academic Press. (dimensionnement de la dette, DSCR, cascade des flux)
- Gatti, S. (2018). _Project Finance in Theory and Practice_, 3e éd. Academic Press. (modèle financier, tests de sensibilité)
