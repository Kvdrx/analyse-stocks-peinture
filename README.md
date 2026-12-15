# Analyse de la performance des stocks

Tableau de bord Power BI qui répond à trois questions de gestion des stocks :
**quels produits immobilisent trop de stock, lesquels risquent la rupture, et lesquels faut-il liquider ?**

![Vue d'ensemble](images/vue_ensemble.png)

## Contexte

Pendant trois ans, j'ai été assistant directeur d'une succursale de peinture, où je suivais les stocks au quotidien : écarts d'inventaire, produits discontinués, 5 gallons qui ne bougent plus, bases qui manquent en pleine saison. Ce projet reprend ces questions avec une démarche d'analyse de données complète, des données brutes jusqu'au tableau de bord.

**Données :** données simulées d'un magasin de peinture de détail au Québec, construites à partir des gammes publiques de Dulux (Diamant intérieur et extérieur, Lifemaster, X-pert, Ultra, Ultra Classique 7700, Climat et apprêts), avec leurs vrais codes de produit : 197 produits (gamme, fini, base blanche, moyenne ou foncée, et format), dont l'équipement de pulvérisation Graco (pompes, buses, pistolets), un magasin, 3 fournisseurs (Centre de distribution Dulux, Bennett et Richard), environ 32 000 lignes de ventes et 4 000 lignes d'achats, de janvier 2024 à décembre 2025. Les prix, quantités, ventes et fournisseurs sont fictifs : aucune donnée réelle d'entreprise n'est utilisée. Le script qui génère ces données est dans [`scripts/generer_donnees.py`](scripts/generer_donnees.py). Elles sont disponibles en base SQLite ([`data/donnees_stocks.db`](data/donnees_stocks.db)) et en Excel ([`data/donnees_stocks.xlsx`](data/donnees_stocks.xlsx)).

## Outils

| Étape | Outil |
| --- | --- |
| Exploration et analyse | SQL (SQLite) : CTE, jointures, fonctions de fenêtrage |
| Préparation des données | Power Query |
| Modélisation | Power BI, modèle en étoile |
| Calculs | DAX (mesures et colonnes calculées) |
| Visualisation | Power BI, 3 pages |

## Démarche

1. **SQL** : 7 requêtes d'analyse : valeur du stock par catégorie, produits sous le point de commande, produits sans vente depuis 180 jours, rotation des stocks, classification ABC, saisonnalité et fiabilité des fournisseurs. Voir [`sql/requetes.sql`](sql/requetes.sql) et les résultats dans [`resultats/`](resultats/).

2. **Power Query** : importation des 5 tables, typage des colonnes et ajout d'une colonne de marge.
3. **Modèle en étoile** : tables de faits Stock, Ventes et Achats, reliées aux dimensions Produit, Fournisseur et Date.

   ![Modèle](images/modele.png)

4. **DAX** : rotation des stocks sur 12 mois, jours de couverture, produits sans vente depuis 180 jours, produits sous le point de commande, taux de réception et de rejet des fournisseurs, classification ABC.
5. **Tableau de bord** en 3 pages : vue d'ensemble, rotation lente et liquidation, risque de rupture et fournisseurs.

## Indicateurs clés

| Indicateur | Définition |
| --- | --- |
| Rotation des stocks | Coût des ventes des 12 derniers mois ÷ valeur actuelle du stock |
| Jours de couverture | Quantité en stock ÷ ventes moyennes par jour sur 90 jours |
| Produit à rotation lente | Produit fini en stock, sans vente depuis 180 jours |
| Produit à risque de rupture | Produit actif dont le stock est sous son point de commande |
| Classe ABC | A = 80 % du chiffre d'affaires, B = 15 % suivants, C = 5 % restants |

## Constats

1. **L'argent est concentré dans la peinture intérieure.** Elle représente 71,1 % de la valeur du stock (190 108 &#36; sur 267 439 &#36;). Suivent la peinture extérieure (15,5 %) et l'équipement de pulvérisation Graco (7,6 %).
2. **15,2 % du stock ne bouge plus.** 27 produits n'ont eu aucune vente depuis plus de 180 jours, pour une valeur de 40 555 &#36; . Plus de la moitié (15) sont des produits discontinués. Pour la peinture seule (page 2 du tableau de bord), cela représente 21 produits et 39 489 &#36;, soit 16,8 % du stock de peinture : les formats 5 gallons en font 62 %, et les gammes Dulux Ultra et Dulux Climat plus de la moitié.
3. **Des produits clés risquent la rupture.** 28 produits actifs sont sous leur point de commande, dont 15 en classe A, comme le Dulux Diamant intérieur perle en base blanche, en gallon (7 en stock pour un point de commande de 11). La pompe Graco Ultra 650 XT est en rupture complète.
4. **La demande est très saisonnière.** Mai à août génère 42,6 % des ventes annuelles, et 66,9 % des ventes de peinture extérieure.
5. **Les livraisons sont fiables, mais concentrées.** 98,7 % des quantités commandées sont reçues et les rejets sont presque nuls. Le risque de rupture vient donc surtout du niveau des commandes, pas des fournisseurs. En revanche, 97,6 % des achats passent par le Centre de distribution Dulux : le magasin dépend presque entièrement d'un seul fournisseur.

## Recommandations

- **Liquider ou retourner** les produits à rotation lente, en commençant par les 5 gallons et les produits discontinués, qui immobilisent le plus d'argent.
- **Réapprovisionner en priorité** les 15 produits de classe A sous leur point de commande.
- **Augmenter le stock de peinture extérieure dès avril**, avant la haute saison, puis le réduire en septembre.
- **Prévoir un plan de secours** pour les produits clés en cas de retard du Centre de distribution Dulux, compte tenu de la dépendance à ce fournisseur.
- **Ajuster les points de commande** des produits de classe A pour tenir compte de la haute saison.
- **Suivre chaque mois** la rotation, les jours de couverture et la liste des produits à risque avec ce tableau de bord.

## Aperçu

| Rotation lente et liquidation | Risque de rupture et fournisseurs |
| --- | --- |
| ![Rotation lente](images/rotation_lente.png) | ![Rupture](images/rupture.png) |

## Reproduire le projet

1. Télécharger le dépôt.
2. Pour les requêtes : ouvrir `data/donnees_stocks.db` dans DB Browser for SQLite et exécuter `sql/requetes.sql`.
3. Ouvrir `powerbi/analyse_stocks.pbix` dans Power BI Desktop, ou le reconstruire avec [`powerbi/GUIDE_POWERBI.md`](powerbi/GUIDE_POWERBI.md) et [`powerbi/mesures_dax.md`](powerbi/mesures_dax.md).
4. Si besoin, mettre à jour le chemin du fichier `data/donnees_stocks.xlsx` (Transform data › Data source settings).

---
Abdoul Kader KASSA · Analyste de données · [LinkedIn](https://www.linkedin.com/in/abdoul-kader-kassa/)
