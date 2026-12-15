# Guide Power BI : construire le tableau de bord

Suis les étapes dans l'ordre. Après chaque étape, compare tes chiffres avec les **points de contrôle** : s'ils correspondent, tout est bon.

---

## Étape 1 : importer les données

1. Ouvre **Power BI Desktop** › **Obtenir les données** › **Classeur Excel**.
2. Choisis `data/donnees_stocks.xlsx`.
3. Coche les 5 feuilles : `DimProduit`, `DimFournisseur`, `FaitStock`, `FaitVentes`, `FaitAchats`.
4. Clique sur **Transformer les données** (pas sur Charger) : ça ouvre Power Query.

## Étape 2 : nettoyer dans Power Query

Pour chaque table, vérifie le type des colonnes (icône à gauche du nom de colonne) :

| Table | Colonnes | Type |
| --- | --- | --- |
| FaitVentes | DateCommande | Date |
| FaitAchats | DateCommande | Date |
| Toutes | Montant, CoutVentes, ValeurStock, CoutStandard, PrixVente | Nombre décimal fixe (devise) |
| Toutes | Quantite, QuantiteCommandee, QuantiteRecue, QuantiteRejetee, PointCommande | Nombre entier |

Ajoute une colonne (**Ajouter une colonne › Colonne personnalisée**) :

- Dans **FaitVentes**, colonne `Marge` : `[Montant] - [CoutVentes]`

Puis **Fermer et appliquer**.

## Étape 3 : créer la table Calendrier

Suis la section 1 de [`mesures_dax.md`](mesures_dax.md).

## Étape 4 : relier les tables (modèle en étoile)

Va dans la **vue Modèle** (3ᵉ icône à gauche) et crée ces relations en glissant une colonne sur l'autre :

| De (côté 1) | Vers (côté plusieurs) |
| --- | --- |
| DimProduit[ProduitID] | FaitStock[ProduitID] |
| DimProduit[ProduitID] | FaitVentes[ProduitID] |
| DimProduit[ProduitID] | FaitAchats[ProduitID] |
| DimFournisseur[FournisseurID] | FaitAchats[FournisseurID] |
| Calendrier[Date] | FaitVentes[DateCommande] |
| Calendrier[Date] | FaitAchats[DateCommande] |

Toutes les relations : cardinalité **un à plusieurs**, filtrage **unique**. Prends une capture d'écran de cette vue : elle ira dans le README (`images/modele.png`).

## Étape 5 : créer les colonnes et les mesures DAX

Suis les sections 2 à 6 de [`mesures_dax.md`](mesures_dax.md).

**Points de contrôle** (dans un visuel **Carte**, sans aucun filtre) :

| Mesure | Résultat attendu |
| --- | --- |
| Valeur du stock | 267 439 $ |
| Quantité en stock | 5 718 |
| Ventes | 4 390 009 $ |
| Marge brute % | 38,4 % |
| Rotation des stocks | 5,1 |
| Jours de couverture | 76 |
| Produits sous le point de commande | 28 |
| Produits à rotation lente | 27 |
| Valeur à rotation lente | 40 555 $ |
| Taux de réception | 98,7 % |

Si un chiffre ne correspond pas, vérifie d'abord les types de colonnes (étape 2) et les relations (étape 4).

## Étape 6 : construire les 3 pages

### Page 1 : Vue d'ensemble

- **4 cartes** en haut : Valeur du stock, Ventes, Rotation des stocks, Jours de couverture.
- **Histogramme empilé** : Valeur du stock par `Categorie`.
- **Graphique en courbes** : Ventes par `Calendrier[Mois]`. On voit la haute saison de mai à août.
- **Graphique à barres** : Ventes par `Gamme`.
- **Segments** (filtres) : `Categorie`, `Gamme`, `Base`, `Fini`.

### Page 2 : Rotation lente et liquidation

- **2 cartes** : Produits à rotation lente, Valeur à rotation lente.
- **Tableau** : `NumeroProduit`, `Produit`, `Statut`, `JoursSansVente`, Quantité en stock, Valeur du stock.
  Filtre du visuel : `JoursSansVente` supérieur à 180. Tri : Valeur du stock, décroissant.
- **Graphique à barres** : Valeur à rotation lente par `Format`. Les 5 gallons ressortent.

### Page 3 : Risque de rupture et fournisseurs

- **Carte** : Produits sous le point de commande.
- **Tableau** : `NumeroProduit`, `Produit`, `ClasseABC`, `PointCommande`, Quantité en stock, Jours de couverture.
  Filtre : `Statut` = Actif. Ajoute une **mise en forme conditionnelle** en rouge sur Quantité en stock quand elle est sous le point de commande.
- **Histogramme** : nombre de produits par `ClasseABC`.
- **Tableau fournisseurs** : `Fournisseur`, Taux de réception, Taux de rejet.

## Étape 7 : finaliser

1. Donne un titre clair à chaque page et à chaque visuel.
2. Garde 2 ou 3 couleurs maximum, les mêmes sur toutes les pages.
3. Fais une capture d'écran de chaque page et enregistre-les dans `images/` :
   `vue_ensemble.png`, `rotation_lente.png`, `rupture.png`, `modele.png`.
4. Enregistre le fichier sous `powerbi/analyse_stocks.pbix`.
