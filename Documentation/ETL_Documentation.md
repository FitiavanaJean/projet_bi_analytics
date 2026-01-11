# Documentation ETL - Projet Data Warehouse Ventes

## 📋 Vue d'ensemble

Ce document décrit le pipeline ETL pour transformer les données sources vers un schéma en flocon (snowflake) pour l'analyse des ventes.

---

## 🎯 Objectif

Transformer les fichiers CSV sources en un Data Warehouse dimensionnel composé de :
- 1 table de faits : `FAIT_VENTES`
- 3 dimensions principales : `DIM_CLIENT`, `DIM_PRODUIT`, `DIM_TEMPS`
- 3 sous-dimensions : `DIM_CATEGORIE_CLIENT`, `DIM_VILLE`, `DIM_CATEGORIE_PRODUIT`

---

## 📁 Structure des fichiers

```
2025_11_25/
├── Data/                    # Sources
│   ├── clients.csv
│   ├── dim_client.csv
│   ├── produits.csv
│   ├── dim_produit.csv
│   ├── dim_temps.csv
│   └── ventes.csv
├── Schema/                  # Schémas PlantUML
├── ETL/                     # Scripts ETL
├── Output/                  # Tables finales
├── logs/                    # Fichiers de logs
└── Documentation/           # Documentation
```

---

## 🔄 Pipeline ETL

### Étape 1 : Extract + Validation

| Action | Description |
|--------|-------------|
| 1.1 | Charger `clients.csv` et `dim_client.csv` |
| 1.2 | **CHECK** : Vérifier que `id`, `nom`, `prenom` correspondent |
| 1.3 | Charger `produits.csv` et `dim_produit.csv` |
| 1.4 | **CHECK** : Vérifier que `code`, `designation` correspondent |
| 1.5 | Charger `ventes.csv` et `dim_temps.csv` |
| 1.6 | **CHECK** : Vérifier l'intégrité référentielle des FK |

> ⚠️ En cas d'erreur de validation : LOG ERROR + ARRÊT du pipeline

### Étape 2 : Transform

| Table cible | Source | Transformations |
|-------------|--------|-----------------|
| DIM_CATEGORIE_CLIENT | dim_client.csv | Extract distinct `categorie_client` + génération ID |
| DIM_VILLE | dim_client.csv | Extract distinct `ville` + gestion NULL → "Inconnu" |
| DIM_CATEGORIE_PRODUIT | dim_produit.csv | Extract distinct `categorie` + génération ID |
| DIM_CLIENT | dim_client.csv | Lookup FK catégorie + Lookup FK ville |
| DIM_PRODUIT | dim_produit.csv | Lookup FK catégorie produit |
| DIM_TEMPS | dim_temps.csv + ventes.csv | Complétion dates + calcul trimestre/semestre/nom_mois/nom_jour/est_weekend |
| FAIT_VENTES | ventes.csv | Renommage colonnes |

### Étape 3 : Load

Ordre de chargement (respect des dépendances FK) :
1. DIM_CATEGORIE_CLIENT
2. DIM_VILLE
3. DIM_CATEGORIE_PRODUIT
4. DIM_CLIENT
5. DIM_PRODUIT
6. DIM_TEMPS
7. FAIT_VENTES

---

## 🔧 Transformations détaillées par fichier source

### 📄 clients.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `id` | INT | Entier > 0, non NULL, unique | STOP si invalide |
| `nom` | VARCHAR | Trim espaces, Title Case | WARNING si vide → "N/A" |
| `prenom` | VARCHAR | Trim espaces, Title Case | WARNING si vide → "N/A" |
| `ville` | VARCHAR | Trim, Title Case, NULL/vide → "Inconnu" | WARNING + remplacer |
| `email` | VARCHAR | Trim, Lowercase, **doit se terminer par `@mail.com`** | STOP si format invalide |

---

### 📄 dim_client.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `id` | INT | Entier > 0, non NULL, unique | STOP si invalide |
| `nom` | VARCHAR | Trim espaces, Title Case | WARNING si vide → "N/A" |
| `prenom` | VARCHAR | Trim espaces, Title Case | WARNING si vide → "N/A" |
| `ville` | VARCHAR | Trim, Title Case, NULL/vide → "Inconnu" | WARNING + remplacer |
| `email` | VARCHAR | Trim, Lowercase, **doit se terminer par `@mail.com`** | STOP si format invalide |
| `categorie_client` | VARCHAR | Trim, Title Case, valeur ∈ {VIP, Particulier, Entreprise} | STOP si valeur inconnue |

---

### 📄 produits.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `code` | VARCHAR | Trim, Uppercase, format regex `^P\d{3}$` | STOP si format invalide |
| `designation` | VARCHAR | Trim, **vide → "Inconnu"** | WARNING + remplacer |
| `PrixHT` | DECIMAL | Numérique > 0, arrondi 2 décimales | STOP si ≤ 0 ou non numérique |

---

### 📄 dim_produit.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `code` | VARCHAR | Trim, Uppercase, format regex `^P\d{3}$` | STOP si format invalide |
| `designation` | VARCHAR | Trim, **vide → "Inconnu"** | WARNING + remplacer |
| `PrixHT` | DECIMAL | Numérique > 0, arrondi 2 décimales | STOP si ≤ 0 ou non numérique |
| `categorie` | VARCHAR | Trim, Title Case, valeur ∈ {Alimentaire, Textile, Électronique} | STOP si valeur inconnue |

---

### 📄 dim_temps.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `date` | DATE | Format YYYY-MM-DD, date valide, **année ≥ 1000**, non NULL, unique | STOP si invalide |
| `jour` | INT | Entier 1-31, cohérent avec `date` | WARNING si incohérent → recalculer |
| `mois` | INT | Entier 1-12, cohérent avec `date` | WARNING si incohérent → recalculer |
| `annee` | INT | Entier ≥ 1000, cohérent avec `date` | WARNING si incohérent → recalculer |

**Enrichissement DIM_TEMPS :**

| Attribut | Calcul |
|----------|--------|
| trimestre | `(mois - 1) // 3 + 1` |
| semestre | `1 si mois <= 6, sinon 2` |
| nom_mois | Janvier, Février, Mars, Avril, Mai, Juin, Juillet, Août, Septembre, Octobre, Novembre, Décembre |
| nom_jour | Lundi, Mardi, Mercredi, Jeudi, Vendredi, Samedi, Dimanche |
| est_weekend | `True si samedi ou dimanche` |

---

### 📄 ventes.csv

| Colonne | Type | Transformations | Gestion erreur |
|---------|------|-----------------|----------------|
| `id_vente` | INT | Entier > 0, non NULL, unique | STOP si invalide ou doublon |
| `date` | DATE | Format YYYY-MM-DD, date valide, **année ≥ 1000**, non NULL | STOP si invalide |
| `produit` | VARCHAR | Trim, Uppercase, existe dans dim_produit | STOP si FK orpheline |
| `client` | INT | Entier > 0, existe dans dim_client | STOP si FK orpheline |
| `quantite` | INT | Entier > 0 | ERROR + rejeter ligne si ≤ 0 |
| `prix` | DECIMAL | Numérique > 0, arrondi 2 décimales | ERROR + rejeter ligne si ≤ 0 |

---

## ✅ Validations de cohérence

### Validation 1 : clients.csv ↔ dim_client.csv

| Colonne | Règle |
|---------|-------|
| id | Doit exister dans les deux fichiers |
| nom | Doit être identique pour chaque id |
| prenom | Doit être identique pour chaque id |

### Validation 2 : produits.csv ↔ dim_produit.csv

| Colonne | Règle |
|---------|-------|
| code | Doit exister dans les deux fichiers |
| designation | Doit être identique pour chaque code |

### Validation 3 : Intégrité référentielle (ventes.csv)

| FK | Table référencée |
|----|------------------|
| client | dim_client.csv (id) |
| produit | dim_produit.csv (code) |

---

## 🚦 Matrice des erreurs

| Niveau | Colonnes concernées | Action |
|--------|---------------------|--------|
| **STOP ETL** | id, id_vente, date (année < 1000), FK (client, produit), code invalide, categorie inconnue, email invalide | Arrêt immédiat + LOG ERROR |
| **ERROR + Rejeter ligne** | quantite ≤ 0, prix ≤ 0 | Log + ignorer la ligne |
| **WARNING + Corriger** | ville vide → "Inconnu", nom/prenom vide → "N/A", designation vide → "Inconnu", jour/mois/annee incohérent → recalculer | Log + appliquer valeur par défaut |

---

## 📊 Schéma cible (Flocon)

```
DIM_CATEGORIE_CLIENT ──┐
                       ├──► DIM_CLIENT ──┐
DIM_VILLE ─────────────┘                 │
                                         ├──► FAIT_VENTES
DIM_CATEGORIE_PRODUIT ──► DIM_PRODUIT ───┤
                                         │
DIM_TEMPS ───────────────────────────────┘
```

---

## 📝 Logging

### Niveaux de log

| Niveau | Utilisation |
|--------|-------------|
| INFO | Étapes réussies, statistiques |
| WARNING | Données manquantes, valeurs par défaut appliquées |
| ERROR | Validation échouée → ARRÊT |

### Format du fichier log

```
logs/etl_YYYY-MM-DD_HH-MM-SS.log
```

### Exemple de sortie

```
2026-01-08 14:30:00 | INFO    | ========== DÉMARRAGE ETL ==========
2026-01-08 14:30:01 | INFO    | ✓ clients.csv : 10 lignes chargées
2026-01-08 14:30:01 | INFO    | ✓ Validation réussie : 10/10 lignes OK
2026-01-08 14:30:02 | WARNING | DIM_VILLE : 1 valeur vide remplacée par 'Inconnu'
2026-01-08 14:30:02 | WARNING | dim_produit.csv : 0 designation vide remplacée par 'Inconnu'
2026-01-08 14:30:05 | INFO    | ========== ETL TERMINÉ AVEC SUCCÈS ==========
```

### Exemple d'erreur

```
2026-01-08 14:30:01 | ERROR   | ✗ clients.csv : email 'client1@gmail.com' invalide (doit se terminer par @mail.com)
2026-01-08 14:30:01 | ERROR   | ========== ETL ARRÊTÉ ==========
```

---

## 📤 Tables de sortie

| Table | Colonnes |
|-------|----------|
| dim_categorie_client.csv | id_categorie_client, libelle_categorie |
| dim_ville.csv | id_ville, nom_ville |
| dim_categorie_produit.csv | id_categorie_produit, libelle_categorie |
| dim_client.csv | id_client, id_categorie_client, id_ville, nom, prenom, email |
| dim_produit.csv | id_produit, id_categorie_produit, designation, prix_ht |
| dim_temps.csv | id_temps, jour, mois, annee, trimestre, semestre, nom_mois, nom_jour, est_weekend |
| fait_ventes.csv | id_vente, id_client, id_produit, id_temps, quantite, prix_vente |
