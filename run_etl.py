#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script principal pour exécuter le pipeline ETL

Usage:
    python run_etl.py
    
Prérequis:
    1. Installer les dépendances : pip install -r requirements.txt
    2. Démarrer PostgreSQL : docker-compose -f Docker/docker-compose.yml up -d
"""
import sys
from pathlib import Path

# Ajouter le chemin du projet pour les imports
sys.path.insert(0, str(Path(__file__).parent))

from ETL.pipelines.etl_pipeline import run_etl

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("     PIPELINE ETL - DATA WAREHOUSE VENTES")
    print("=" * 60 + "\n")
    
    success = run_etl()
    
    if success:
        print("\n✅ ETL exécuté avec succès !")
    else:
        print("\n❌ ETL échoué. Consultez les logs pour plus de détails.")
    
    sys.exit(0 if success else 1)
