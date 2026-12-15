/* =====================================================================
   Projet : Analyse de la performance des stocks
   Base   : donnees_stocks.db (SQLite)
   Auteur : Abdoul Kader KASSA

   Comment l'utiliser : ouvre donnees_stocks.db dans DB Browser for SQLite,
   va dans l'onglet « Exécuter le SQL », colle UNE requête à la fois,
   puis clique sur ▶ (ou Ctrl+Entrée).

   La « date du jour » de l'analyse est la dernière vente des données
   (fin 2025). Les requêtes la calculent elles-mêmes.
   ===================================================================== */


-- R1. Vue d'ensemble : valeur du stock par catégorie
--     Question : où est immobilisé l'argent ?
SELECT
    p.Categorie,
    SUM(s.Quantite)                                        AS QuantiteEnStock,
    ROUND(SUM(s.ValeurStock), 2)                           AS ValeurStock,
    ROUND(100.0 * SUM(s.ValeurStock)
          / (SELECT SUM(ValeurStock) FROM FaitStock), 1)   AS PartPourcent
FROM FaitStock s
JOIN DimProduit p ON p.ProduitID = s.ProduitID
GROUP BY p.Categorie
ORDER BY ValeurStock DESC;


-- R2. Risque de rupture : produits actifs sous leur point de commande
--     Question : quoi réapprovisionner en priorité ?
WITH StockParProduit AS (
    SELECT ProduitID, SUM(Quantite) AS QuantiteEnStock
    FROM FaitStock
    GROUP BY ProduitID
)
SELECT
    p.Produit,
    p.Categorie,
    p.PointCommande,
    COALESCE(s.QuantiteEnStock, 0)                     AS QuantiteEnStock,
    p.PointCommande - COALESCE(s.QuantiteEnStock, 0)   AS ManqueAvantPointCommande
FROM DimProduit p
LEFT JOIN StockParProduit s ON s.ProduitID = p.ProduitID
WHERE p.Statut = 'Actif'
  AND COALESCE(s.QuantiteEnStock, 0) < p.PointCommande
ORDER BY ManqueAvantPointCommande DESC;


-- R3. Rotation lente : du stock, mais aucune vente depuis 180 jours
--     Question : quoi liquider ou retourner aux fournisseurs ?
WITH DateRef AS (
    SELECT MAX(DateCommande) AS DerniereDate FROM FaitVentes
),
DerniereVente AS (
    SELECT ProduitID, MAX(DateCommande) AS DerniereVente
    FROM FaitVentes
    GROUP BY ProduitID
),
StockParProduit AS (
    SELECT ProduitID, SUM(Quantite) AS QuantiteEnStock, SUM(ValeurStock) AS ValeurStock
    FROM FaitStock
    GROUP BY ProduitID
)
SELECT
    p.Produit,
    p.Categorie,
    p.Statut,
    s.QuantiteEnStock,
    ROUND(s.ValeurStock, 2)                                                    AS ValeurStock,
    dv.DerniereVente,
    CAST(julianday(r.DerniereDate) - julianday(dv.DerniereVente) AS INTEGER)   AS JoursSansVente
FROM StockParProduit s
JOIN DimProduit p ON p.ProduitID = s.ProduitID
CROSS JOIN DateRef r
LEFT JOIN DerniereVente dv ON dv.ProduitID = s.ProduitID
WHERE s.QuantiteEnStock > 0
  AND (dv.DerniereVente IS NULL
       OR julianday(r.DerniereDate) - julianday(dv.DerniereVente) > 180)
ORDER BY s.ValeurStock DESC;


-- R4. Rotation des stocks sur 12 mois, par sous-catégorie
--     Rotation = coût des ventes des 12 derniers mois / valeur du stock
--     Question : quelles familles de produits « dorment » sur les tablettes ?
WITH DateRef AS (
    SELECT MAX(DateCommande) AS DerniereDate FROM FaitVentes
),
Cout12Mois AS (
    SELECT p.SousCategorie, SUM(v.CoutVentes) AS CoutVentes12Mois
    FROM FaitVentes v
    JOIN DimProduit p ON p.ProduitID = v.ProduitID
    CROSS JOIN DateRef r
    WHERE v.DateCommande > date(r.DerniereDate, '-12 months')
    GROUP BY p.SousCategorie
),
Stock AS (
    SELECT p.SousCategorie, SUM(s.ValeurStock) AS ValeurStock
    FROM FaitStock s
    JOIN DimProduit p ON p.ProduitID = s.ProduitID
    GROUP BY p.SousCategorie
)
SELECT
    s.SousCategorie,
    ROUND(s.ValeurStock, 2)                                           AS ValeurStock,
    ROUND(COALESCE(c.CoutVentes12Mois, 0), 2)                         AS CoutVentes12Mois,
    ROUND(COALESCE(c.CoutVentes12Mois, 0) / NULLIF(s.ValeurStock, 0), 1) AS RotationStocks
FROM Stock s
LEFT JOIN Cout12Mois c ON c.SousCategorie = s.SousCategorie
ORDER BY RotationStocks ASC;


-- R5. Classification ABC selon le chiffre d'affaires (fonctions de fenêtrage)
--     A = 80 % des ventes, B = 15 % suivants, C = 5 % restants
--     Question : quels produits ne doivent jamais manquer ?
WITH VentesProduit AS (
    SELECT ProduitID, SUM(Montant) AS Ventes
    FROM FaitVentes
    GROUP BY ProduitID
),
Cumul AS (
    SELECT
        ProduitID,
        Ventes,
        SUM(Ventes) OVER (ORDER BY Ventes DESC ROWS UNBOUNDED PRECEDING)
            / SUM(Ventes) OVER () AS PartCumulee
    FROM VentesProduit
),
Classes AS (
    SELECT
        ProduitID,
        Ventes,
        CASE WHEN PartCumulee <= 0.80 THEN 'A'
             WHEN PartCumulee <= 0.95 THEN 'B'
             ELSE 'C' END AS ClasseABC
    FROM Cumul
)
SELECT
    ClasseABC,
    COUNT(*)                                                         AS NombreProduits,
    ROUND(SUM(Ventes), 2)                                            AS Ventes,
    ROUND(100.0 * SUM(Ventes) / (SELECT SUM(Ventes) FROM Classes), 1) AS PartVentesPourcent
FROM Classes
GROUP BY ClasseABC
ORDER BY ClasseABC;


-- R6. Ventes par mois (saisonnalité)
--     Question : à quel moment de l'année faut-il avoir le plus de stock ?
SELECT
    strftime('%Y-%m', DateCommande)   AS Mois,
    COUNT(*)                          AS LignesVendues,
    SUM(Quantite)                     AS QuantiteVendue,
    ROUND(SUM(Montant), 2)            AS Ventes
FROM FaitVentes
GROUP BY Mois
ORDER BY Mois;


-- R7. Fiabilité des fournisseurs
--     Question : quels fournisseurs livrent incomplet ou avec des rejets ?
SELECT
    f.Fournisseur,
    COUNT(*)                                                                 AS LignesCommandees,
    ROUND(100.0 * SUM(a.QuantiteRecue)   / SUM(a.QuantiteCommandee), 1)      AS TauxReceptionPourcent,
    ROUND(100.0 * SUM(a.QuantiteRejetee) / NULLIF(SUM(a.QuantiteRecue), 0), 1) AS TauxRejetPourcent
FROM FaitAchats a
JOIN DimFournisseur f ON f.FournisseurID = a.FournisseurID
GROUP BY f.Fournisseur
ORDER BY TauxRejetPourcent DESC;
