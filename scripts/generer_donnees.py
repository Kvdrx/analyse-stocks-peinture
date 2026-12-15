import numpy as np, pandas as pd, sqlite3, os
rng = np.random.default_rng(7)

PINTE, GAL, SEAU = "Pinte 946 mL", "Gallon 3,78 L", "5 gallons 18,9 L"
TAILLE = {"04": PINTE, "01": GAL, "05": SEAU}
facteur_format = {PINTE: 0.38, GAL: 1.0, SEAU: 4.3}
pop_format = {PINTE: 0.55, GAL: 1.0, SEAU: 0.3}
pop_base = {"Base blanche": 1.0, "Base moyenne": 0.45, "Base foncée": 0.35}
W, M, D = "Base blanche", "Base moyenne", "Base foncée"
# Codes réels (UGS) tirés des fiches techniques publiques de dulux.ca
# (gamme, categorie, sous-categorie, prix gallon, popularite, saisonnier, [(fini, base, code, tailles)])
gammes = [
 ("Dulux Diamant intérieur", "Peinture intérieure", "Haut de gamme", 92.99, 3.0, False, [
   ("Mat", W, "121100", "04 01 05"), ("Mat", M, "121180", "04 01"), ("Mat", D, "121160", "04 01"),
   ("Coquille d'œuf", W, "151100", "04 01 05"), ("Coquille d'œuf", M, "151180", "04 01"), ("Coquille d'œuf", D, "151160", "04 01"),
   ("Perle", W, "141100", "04 01 05"), ("Perle", M, "141180", "01"), ("Perle", D, "141160", "01"),
   ("Semi-lustré", W, "131100", "04 01 05"), ("Semi-lustré", M, "131180", "01"), ("Semi-lustré", D, "131160", "01")]),
 ("Dulux Lifemaster", "Peinture intérieure", "Haut de gamme", 82.99, 2.4, False, [
   ("Mat", W, "59111", "04 01 05"), ("Mat", M, "59188", "04 01 05"), ("Mat", D, "59186", "04 01 05"),
   ("Coquille d'œuf", W, "59311A", "04 01 05"), ("Coquille d'œuf", M, "59388", "04 01 05"), ("Coquille d'œuf", D, "59386", "04 01 05"),
   ("Perle", W, "59425", "01 05"), ("Perle", D, "59486", "01"),
   ("Semi-lustré", W, "59211", "04 01 05"), ("Semi-lustré", M, "59288", "04 01 05"), ("Semi-lustré", D, "59286", "04 01 05")]),
 ("Dulux X-pert", "Peinture intérieure", "Milieu de gamme", 62.99, 2.0, False, [
   ("Mat", W, "12010", "04 01 05"), ("Mat", M, "12018A", "01"), ("Mat", D, "R12016", "04 01"),
   ("Coquille d'œuf", W, "14010A", "04 01 05"), ("Coquille d'œuf", M, "14018", "04 01 05"), ("Coquille d'œuf", D, "R14016", "04 01"),
   ("Perle", W, "17010", "01 05"), ("Perle", M, "17018", "01"), ("Perle", D, "17016", "01"),
   ("Semi-lustré", W, "13010", "04 01 05"), ("Semi-lustré", M, "13018", "04 01"), ("Semi-lustré", D, "13016", "04 01")]),
 ("Dulux Ultra", "Peinture intérieure", "Milieu de gamme", 59.99, 1.8, False, [
   ("Mat", W, "945000", "01 05"), ("Mat", M, "945080", "01 05"), ("Mat", D, "945060", "01 05"),
   ("Coquille d'œuf", W, "949000", "01 05"), ("Coquille d'œuf", M, "949080", "01 05"), ("Coquille d'œuf", D, "949060", "01 05"),
   ("Perle", W, "949100", "01 05"), ("Perle", M, "949180", "01"), ("Perle", D, "949160", "01"),
   ("Semi-lustré", W, "948000", "01 05"), ("Semi-lustré", M, "948080", "01"), ("Semi-lustré", D, "948060", "01")]),
 ("Dulux Ultra Classique 7700", "Peinture intérieure", "Entrepreneur", 44.99, 1.6, False, [
   ("Mat", W, "7700", "01 05")]),
 ("Dulux Diamant extérieur", "Peinture extérieure", "Haut de gamme", 94.99, 2.4, True, [
   ("Mat", W, "16330", "04 01 05"), ("Mat", M, "16338", "04 01 05"), ("Mat", D, "16336", "04 01 05"),
   ("Satiné", W, "16440", "04 01 05"), ("Satiné", M, "16448", "04 01 05"), ("Satiné", D, "16446", "04 01 05"),
   ("Semi-lustré", W, "16520", "04 01 05"), ("Semi-lustré", M, "16528", "04 01"), ("Semi-lustré", D, "16526", "04 01 05")]),
 ("Dulux Climat", "Peinture extérieure", "Milieu de gamme", 79.99, 2.0, True, [
   ("Mat", W, "1530", "04 01 05"), ("Mat", M, "1538", "04 01 05"), ("Mat", D, "1536", "04 01 05"),
   ("Satiné", W, "1540", "04 01 05"), ("Satiné", M, "1548", "04 01 05"), ("Satiné", D, "1546", "04 01 05"),
   ("Semi-lustré", W, "1550", "04 01 05"), ("Semi-lustré", D, "1556", "04 01 05")]),
 ("Apprêt Dulux Ultra", "Apprêts", "Intérieur", 54.99, 1.4, False, [("—", W, "976000", "01 05")]),
 ("Apprêt Dulux Ultra Classique pour cloisons sèches", "Apprêts", "Intérieur", 39.99, 1.2, False, [("—", W, "36600", "01 05")]),
]
fini_pop = {"Mat": 1.0, "Coquille d'œuf": 1.0, "Perle": 0.6, "Semi-lustré": 0.55, "Satiné": 1.0, "—": 1.0}
rows = []
for gamme, cat, sc, prix_gal, pop, saison, items in gammes:
    for fini, base, code, tailles in items:
        for t in tailles.split():
            fmt = TAILLE[t]
            prix = round(np.floor(prix_gal * facteur_format[fmt] - (2 if base == D else 0)) + 0.99, 2)
            cout = round(prix * float(rng.uniform(0.52, 0.62)), 2)
            p = pop * pop_format[fmt] * pop_base[base] * fini_pop[fini]
            nom = f"{gamme} – {fmt}" if cat == "Apprêts" else f"{gamme} – {fini} – {base} – {fmt}"
            rows.append(dict(NumeroProduit=f"{code}/{t}", Produit=nom, Marque="Dulux", Gamme=gamme, Fini=fini,
                             Base=(base if cat != "Apprêts" else "—"), Format=fmt, Categorie=cat, SousCategorie=sc,
                             CoutStandard=cout, PrixVente=prix, PointCommande=int(max(3, round(p * rng.uniform(5, 10)))),
                             Pop=p, Saison=saison, FournisseurID=1))
accessoires = [
 ("Outils de peinture", "Rouleaux", ["Rouleau microfibre 9,5 po – 10 mm", "Rouleau microfibre 9,5 po – 15 mm", "Rouleau mousse 4 po", "Mini-rouleau microfibre 4 po", "Cadre de rouleau 9,5 po"], (7, 22), 2),
 ("Outils de peinture", "Bacs et manches", ["Bac à peinture 9,5 po", "Doublure de bac (paquet de 3)", "Grille pour seau", "Manche télescopique 4-8 pi"], (3, 35), 2),
 ("Outils de peinture", "Pinceaux", ["Pinceau angulaire 1,5 po", "Pinceau angulaire 2,5 po", "Pinceau plat 3 po", "Pinceau à boiseries 2 po"], (9, 28), 3),
 ("Préparation des surfaces", "Outils de préparation", ["Papier abrasif grain 120", "Papier abrasif grain 220", "Bloc à poncer", "Couteau à mastic 3 po"], (4, 25), 3),
 ("Préparation des surfaces", "Rubans et bâches", ["Ruban à masquer 24 mm", "Ruban à masquer 36 mm", "Ruban à masquer 48 mm", "Bâche plastique 9 x 12 pi", "Toile de protection en tissu"], (6, 30), 1),
 ("Préparation des surfaces", "Réparation et scellants", ["Composé à joints prémélangé", "Mastic de remplissage", "Calfeutrant acrylique blanc", "Calfeutrant silicone transparent", "Pistolet à calfeutrer"], (5, 25), 1),
]

for cat, sc, noms, (lo, hi), f in accessoires:
    for n in noms:
        prix = round(np.floor(rng.uniform(lo, hi)) + 0.99, 2)
        cout = round(prix * float(rng.uniform(0.45, 0.6)), 2)
        p = float(rng.uniform(0.6, 2.2))
        rows.append(dict(NumeroProduit=f"ACC-{len(rows)+1:04d}", Produit=n, Base="—", Marque={1: "Divers", 2: "Bennett", 3: "Richard"}[f], Gamme="Accessoires", Fini="—", Format="Unité", Categorie=cat, SousCategorie=sc,
                         CoutStandard=cout, PrixVente=prix, PointCommande=int(round(p * rng.uniform(8, 15))), Pop=p, Saison=False, FournisseurID=f))

# Équipement Graco (codes réels de pièces Graco), livré par le centre de distribution
graco = [
 ("Pompes sans air", "19D531", "Pompe sans air Graco Ultra 490 XT (sur support)", 2899.99, 0.05),
 ("Pompes sans air", "19D532", "Pompe sans air Graco Ultra 495 XT (sur support)", 3299.99, 0.06),
 ("Pompes sans air", "20B328", "Pompe sans air Graco Ultra 650 XT (Hi-Boy)", 4199.99, 0.04),
 ("Pompes sans air", "19F712", "Pompe sans air Graco Ultra 695 XT (Hi-Boy)", 5499.99, 0.03),
 ("Buses", "LTX515", "Buse Graco RAC X LTX 515", 54.99, 0.9),
 ("Buses", "LTX517", "Buse Graco RAC X LTX 517", 54.99, 1.2),
 ("Buses", "LP517", "Buse Graco RAC X LP 517 (basse pression)", 59.99, 0.8),
 ("Buses", "FFLP210", "Buse Graco RAC X FFLP 210 (fini fin)", 64.99, 0.6),
 ("Pistolets et pièces", "17Y042", "Pistolet Graco Contractor PC avec buse LTX 517", 249.99, 0.15),
 ("Pistolets et pièces", "17Y043", "Pistolet Graco Contractor PC avec buse LP 517", 259.99, 0.12),
 ("Pistolets et pièces", "17Y297", "Cartouche de remplacement ProConnect Contractor PC", 89.99, 0.2),
 ("Entretien et accessoires", "243103", "Liquide d'entreposage Graco Pump Armor", 24.99, 0.6),
 ("Entretien et accessoires", "247340", "Boyau Graco DuraFlex 15 m x 1/4 po", 129.99, 0.15),
 ("Entretien et accessoires", "18B057", "Ensemble de filtre-entonnoir Graco", 14.99, 0.4),
 ("Entretien et accessoires", "248212", "Ensemble de garnitures de pompe Graco Ultra Max II 695/795", 149.99, 0.08),
]
for sc, code, nom, prix, p in graco:
    cout = round(prix * float(rng.uniform(0.62, 0.72)), 2)
    rp = 1 if sc == "Pompes sans air" else int(max(2, round(p * rng.uniform(6, 10))))
    rows.append(dict(NumeroProduit=code, Produit=nom, Base="—", Marque="Graco", Gamme="Graco", Fini="—", Format="Unité",
                     Categorie="Équipement de pulvérisation", SousCategorie=sc, CoutStandard=cout, PrixVente=prix,
                     PointCommande=rp, Pop=p, Saison=False, FournisseurID=1))

prod = pd.DataFrame(rows)
prod.insert(0, "ProduitID", range(1, len(prod) + 1))
prod["StockSecurite"] = (prod.PointCommande * 0.5).round().astype(int)
prod["Statut"] = "Actif"
N = len(prod)

# produits discontinués et produits qui ne se vendent plus
disc = rng.choice(prod.index, size=int(N * 0.08), replace=False)
prod.loc[disc, "Statut"] = "Discontinué"
autres = [i for i in prod.index if i not in disc]
slow = set(disc) | set(rng.choice(autres, size=12, replace=False))

w = prod.Pop.values * (rng.pareto(2.5, N) + 0.6)
w = w / w.sum()

four = pd.DataFrame(dict(
    FournisseurID=[1, 2, 3],
    Fournisseur=["Centre de distribution Dulux", "Bennett", "Richard"],
    TypeProduits=["Peintures, apprêts, équipement Graco, rubans, bâches et produits de réparation", "Rouleaux, bacs et manches", "Pinceaux et outils de préparation"]))

dates = pd.date_range("2024-01-01", "2025-12-31")
end = dates[-1]
def saison_mult(m, ext):
    if ext:
        return {5: 2.4, 6: 2.8, 7: 2.6, 8: 2.0, 9: 1.3, 4: 1.2}.get(m, 0.25)
    return {5: 1.3, 6: 1.4, 7: 1.3, 8: 1.3, 4: 1.1, 9: 1.1}.get(m, 0.85)
ext = prod.Saison.values
sales = []; lid = 1
for d in dates:
    if d.dayofweek == 6:  # dimanche plus calme
        base_n = 22
    else:
        base_n = 42
    wd = w * np.where(ext, saison_mult(d.month, True), saison_mult(d.month, False))
    wd = wd / wd.sum()
    n = int(rng.poisson(base_n * (1.35 if d.month in (5, 6, 7, 8) else 1.0)))
    ok_idx = np.array([i for i in range(N) if i not in slow])
    wd_ok = wd[ok_idx] / wd[ok_idx].sum()
    for p in rng.choice(N, size=n, p=wd):
        if p in slow and (end - d).days < 200 + rng.integers(0, 150):
            p = int(rng.choice(ok_idx, p=wd_ok))  # la demande se reporte sur un autre produit
        pr = prod.loc[p]
        q = 1 if pr.Marque == "Graco" and pr.PrixVente > 200 else (int(rng.integers(1, 4)) if pr.Format in (GAL, PINTE, "Unité") else int(rng.integers(1, 3)))
        rab = float(rng.choice([1, 1, 1, 0.9, 0.8]))
        sales.append((lid, int(pr.ProduitID), d.date().isoformat(), q, round(q * pr.PrixVente * rab, 2), round(q * pr.CoutStandard, 2))); lid += 1
ventes = pd.DataFrame(sales, columns=["LigneVenteID", "ProduitID", "DateCommande", "Quantite", "Montant", "CoutVentes"])

q90 = ventes[pd.to_datetime(ventes.DateCommande) > end - pd.Timedelta(days=90)].groupby("ProduitID").Quantite.sum()
st = []
for i, pr in prod.iterrows():
    daily = q90.get(pr.ProduitID, 0) / 90
    if i in slow:
        tot = int(rng.integers(6, 40))
    else:
        r = rng.random()
        if r < 0.17: tot = int(rng.integers(0, max(1, pr.PointCommande)))
        elif r < 0.28: tot = int(daily * rng.uniform(150, 280)) + pr.PointCommande
        else: tot = int(daily * rng.uniform(25, 60)) + pr.PointCommande
    if tot > 0:
        st.append((int(pr.ProduitID), tot, round(tot * pr.CoutStandard, 2)))
stock = pd.DataFrame(st, columns=["ProduitID", "Quantite", "ValeurStock"])

rej = {1: 0.004, 2: 0.008, 3: 0.008}
monthly = ventes.assign(m=pd.to_datetime(ventes.DateCommande).dt.to_period("M")).groupby(["ProduitID", "m"]).Quantite.sum()
pi = prod.set_index("ProduitID")
ach = []; aid = 1
for (p, m), q in monthly.items():
    pr = pi.loc[p]; f = int(pr.FournisseurID)
    od = m.start_time + pd.Timedelta(days=int(rng.integers(0, 20)))
    rng.integers(5, 18)  # conserve la même suite aléatoire
    qc = int(q * rng.uniform(0.9, 1.2)) + 3
    qr = qc if rng.random() > (0.05 if f == 1 else 0.08) else int(qc * rng.uniform(0.6, 0.95))
    qj = int(round(qr * rej[f] * rng.uniform(0.5, 1.5)))
    ach.append((aid, int(p), f, od.date().isoformat(), qc, qr, qj, round(qc * pr.CoutStandard, 2))); aid += 1
achats = pd.DataFrame(ach, columns=["LigneAchatID", "ProduitID", "FournisseurID", "DateCommande", "QuantiteCommandee", "QuantiteRecue", "QuantiteRejetee", "Montant"])

dim = prod[["ProduitID", "Produit", "NumeroProduit", "Marque", "Gamme", "Fini", "Base", "Format", "Categorie", "SousCategorie",
            "CoutStandard", "PrixVente", "PointCommande", "Statut"]]
tables = [("DimProduit", dim), ("DimFournisseur", four), ("FaitStock", stock), ("FaitVentes", ventes), ("FaitAchats", achats)]
os.makedirs("data", exist_ok=True)
with pd.ExcelWriter("data/donnees_stocks.xlsx") as xw:
    for n, df in tables:
        df.to_excel(xw, sheet_name=n, index=False)
if os.path.exists("data/donnees_stocks.db"):
    os.remove("data/donnees_stocks.db")
con = sqlite3.connect("data/donnees_stocks.db")
for n, df in tables:
    df.to_sql(n, con, index=False)
con.close()
print(N, len(ventes), len(stock), len(achats))
print(prod.Categorie.value_counts())
