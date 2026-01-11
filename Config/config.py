"""
Configuration ETL - Paramètres du pipeline
"""
import os
from pathlib import Path

# =============================================================================
# CHEMINS
# =============================================================================
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "Data"
OUTPUT_DIR = BASE_DIR / "Output"
LOGS_DIR = OUTPUT_DIR / "Logs"
OUTPUT_DATA_DIR = OUTPUT_DIR / "Data"

# =============================================================================
# FICHIERS SOURCES
# =============================================================================
SOURCE_FILES = {
    "clients": DATA_DIR / "clients.csv",
    "dim_client": DATA_DIR / "dim_client.csv",
    "produits": DATA_DIR / "produits.csv",
    "dim_produit": DATA_DIR / "dim_produit.csv",
    "dim_temps": DATA_DIR / "dim_temps.csv",
    "ventes": DATA_DIR / "ventes.csv",
}

# =============================================================================
# BASE DE DONNÉES POSTGRESQL
# =============================================================================
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "datawarehouse",
    "user": "bi_user",
    "password": "bi_password",
}

# =============================================================================
# PARAMÈTRES CSV
# =============================================================================
CSV_SEPARATOR = ";"
CSV_ENCODING = "utf-8"

# =============================================================================
# VALEURS PAR DÉFAUT
# =============================================================================
DEFAULT_VALUES = {
    "ville": "Inconnu",
    "nom": "N/A",
    "prenom": "N/A",
    "designation": "Inconnu",
}

# =============================================================================
# VALEURS AUTORISÉES
# =============================================================================
ALLOWED_VALUES = {
    "categorie_client": ["VIP", "Particulier", "Entreprise"],
    "categorie_produit": ["Alimentaire", "Textile", "Électronique"],
}

# =============================================================================
# VALIDATION
# =============================================================================
EMAIL_SUFFIX = "@mail.com"
MIN_YEAR = 1000
PRODUCT_CODE_PATTERN = r"^P\d{3}$"

# =============================================================================
# NOMS DES MOIS ET JOURS (FR)
# =============================================================================
NOMS_MOIS = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

NOMS_JOURS = {
    0: "Lundi", 1: "Mardi", 2: "Mercredi", 3: "Jeudi",
    4: "Vendredi", 5: "Samedi", 6: "Dimanche"
}
