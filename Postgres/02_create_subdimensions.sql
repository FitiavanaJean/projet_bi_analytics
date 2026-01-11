-- ==========================================
-- SOUS-DIMENSIONS (Tables de référence)
-- À créer en premier car référencées par les dimensions
-- ==========================================

-- Table DIM_CATEGORIE_CLIENT
CREATE TABLE IF NOT EXISTS dwh.dim_categorie_client (
    id_categorie_client INT PRIMARY KEY,
    libelle_categorie VARCHAR(50) NOT NULL UNIQUE
);

-- Table DIM_VILLE
CREATE TABLE IF NOT EXISTS dwh.dim_ville (
    id_ville INT PRIMARY KEY,
    nom_ville VARCHAR(100) NOT NULL UNIQUE
);

-- Table DIM_CATEGORIE_PRODUIT
CREATE TABLE IF NOT EXISTS dwh.dim_categorie_produit (
    id_categorie_produit INT PRIMARY KEY,
    libelle_categorie VARCHAR(50) NOT NULL UNIQUE
);
