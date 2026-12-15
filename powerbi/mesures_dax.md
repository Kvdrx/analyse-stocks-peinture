# Mesures et colonnes DAX

Toutes les formules du tableau de bord. Pour créer une **mesure** : sélectionne la table indiquée dans le volet Données, puis **Accueil › Nouvelle mesure**. Pour une **colonne calculée** : **Outils de table › Nouvelle colonne**.

Conseil : crée une table vide nommée `_Mesures` (**Accueil › Entrer des données**, puis **Charger**) et range-y toutes les mesures. Le modèle reste plus propre.

---

## 1. Table Calendrier

**Modélisation › Nouvelle table** :

```DAX
Calendrier =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Année", YEAR ( [Date] ),
    "NoMois", MONTH ( [Date] ),
    "MoisTri", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
    "Mois", FORMAT ( [Date], "mmm yyyy" ),
    "Saison", IF ( MONTH ( [Date] ) IN { 5, 6, 7, 8 }, "Haute saison (mai à août)", "Basse saison" )
)
```

Ensuite : clic droit sur la table › **Marquer comme table de dates** › colonne `Date`. Pour que les mois s'affichent dans l'ordre : sélectionne la colonne `Mois` › **Trier par colonne** › `MoisTri`.

---

## 2. Colonnes calculées dans DimProduit

**Date de la dernière vente**

```DAX
DerniereVente = CALCULATE ( MAX ( FaitVentes[DateCommande] ) )
```

**Jours sans vente** (la date de référence est la dernière vente de toute la base, le 31 décembre 2025)

```DAX
JoursSansVente =
VAR DateRef = MAX ( FaitVentes[DateCommande] )
RETURN
    IF ( ISBLANK ( DimProduit[DerniereVente] ), BLANK (), INT ( DateRef - DimProduit[DerniereVente] ) )
```

**Ventes totales du produit**

```DAX
VentesProduit = CALCULATE ( SUM ( FaitVentes[Montant] ) )
```

**Classe ABC** (A = 80 % des ventes, B = 15 % suivants, C = 5 % restants)

```DAX
ClasseABC =
VAR VentesDuProduit = DimProduit[VentesProduit]
VAR VentesCumulees =
    SUMX (
        FILTER ( DimProduit, DimProduit[VentesProduit] >= VentesDuProduit ),
        DimProduit[VentesProduit]
    )
VAR VentesTotales = SUM ( DimProduit[VentesProduit] )
VAR Part = DIVIDE ( VentesCumulees, VentesTotales )
RETURN
    SWITCH ( TRUE (), Part <= 0.80, "A", Part <= 0.95, "B", "C" )
```

---

## 3. Mesures de base

```DAX
Valeur du stock = SUM ( FaitStock[ValeurStock] )
```

```DAX
Quantité en stock = SUM ( FaitStock[Quantite] )
```

```DAX
Ventes = SUM ( FaitVentes[Montant] )
```

```DAX
Coût des ventes = SUM ( FaitVentes[CoutVentes] )
```

```DAX
Marge brute % = DIVIDE ( [Ventes] - [Coût des ventes], [Ventes] )
```

```DAX
Date de référence = CALCULATE ( MAX ( FaitVentes[DateCommande] ), ALL ( FaitVentes ) )
```

---

## 4. Rotation et couverture

**Coût des ventes des 12 derniers mois**

```DAX
Coût des ventes 12 mois =
VAR DateRef = [Date de référence]
RETURN
    CALCULATE (
        [Coût des ventes],
        FILTER (
            ALL ( Calendrier[Date] ),
            Calendrier[Date] > EDATE ( DateRef, -12 ) && Calendrier[Date] <= DateRef
        )
    )
```

**Rotation des stocks** (combien de fois le stock « tourne » en un an)

```DAX
Rotation des stocks = DIVIDE ( [Coût des ventes 12 mois], [Valeur du stock] )
```

**Ventes moyennes par jour sur 90 jours**

```DAX
Ventes par jour (90 j) =
VAR DateRef = [Date de référence]
RETURN
    DIVIDE (
        CALCULATE (
            SUM ( FaitVentes[Quantite] ),
            FILTER ( ALL ( Calendrier[Date] ), Calendrier[Date] > DateRef - 90 && Calendrier[Date] <= DateRef )
        ),
        90
    )
```

**Jours de couverture** (combien de jours le stock actuel peut durer)

```DAX
Jours de couverture = DIVIDE ( [Quantité en stock], [Ventes par jour (90 j)] )
```

---

## 5. Rupture et rotation lente

**Nombre de produits sous leur point de commande**

```DAX
Produits sous le point de commande =
COUNTROWS (
    FILTER (
        DimProduit,
        DimProduit[Statut] = "Actif"
            && CALCULATE ( SUM ( FaitStock[Quantite] ) ) + 0 < DimProduit[PointCommande]
    )
)
```

**Nombre de produits à rotation lente** (du stock, mais aucune vente depuis 180 jours)

```DAX
Produits à rotation lente =
COUNTROWS (
    FILTER (
        DimProduit,
        DimProduit[JoursSansVente] > 180 && CALCULATE ( SUM ( FaitStock[Quantite] ) ) > 0
    )
)
```

**Valeur du stock à rotation lente**

```DAX
Valeur à rotation lente =
SUMX (
    FILTER ( DimProduit, DimProduit[JoursSansVente] > 180 ),
    CALCULATE ( [Valeur du stock] )
)
```

```DAX
Part du stock à rotation lente = DIVIDE ( [Valeur à rotation lente], [Valeur du stock] )
```

---

## 6. Fournisseurs

```DAX
Taux de réception = DIVIDE ( SUM ( FaitAchats[QuantiteRecue] ), SUM ( FaitAchats[QuantiteCommandee] ) )
```

```DAX
Taux de rejet = DIVIDE ( SUM ( FaitAchats[QuantiteRejetee] ), SUM ( FaitAchats[QuantiteRecue] ) )
```

---

## Formats à appliquer

| Mesure | Format |
| --- | --- |
| Valeur du stock, Ventes, Coût des ventes, Valeur à rotation lente | Devise, 0 décimale |
| Marge brute %, Part du stock à rotation lente, Taux de réception, Taux de rejet | Pourcentage, 1 décimale |
| Rotation des stocks | Nombre décimal, 1 décimale |
| Jours de couverture | Nombre entier |


---

## 6. Mesures ajoutées pour la page 3

**Stock affiché à 0 au lieu de vide** (produits sans ligne de stock)
```DAX
Stock actuel = COALESCE ( SUM ( FaitStock[Quantite] ), 0 )
```

**Jours de couverture à 0 pour les produits en rupture**
```DAX
Couverture (jours) = IF ( [Stock actuel] = 0, 0, [Jours de couverture] )
```

**Montant des achats**
```DAX
Achats = SUM ( FaitAchats[Montant] )
```
