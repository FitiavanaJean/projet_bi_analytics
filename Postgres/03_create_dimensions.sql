-- ==========================================
-- DIMENSIONS PRINCIPALES
-- ==========================================

-- Table DIM_CLIENT
CREATE TABLE IF NOT EXISTS dwh.dim_client (
    id_client INT PRIMARY KEY,
    id_categorie_client INT NOT NULL,
    id_ville INT NOT NULL,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    CONSTRAINT fk_client_categorie 
        FOREIGN KEY (id_categorie_client) 
        REFERENCES dwh.dim_categorie_client(id_categorie_client),
    CONSTRAINT fk_client_ville 
        FOREIGN KEY (id_ville) 
        REFERENCES dwh.dim_ville(id_ville)
);

-- Table DIM_PRODUIT
CREATE TABLE IF NOT EXISTS dwh.dim_produit (
    id_produit VARCHAR(50) PRIMARY KEY,
    id_categorie_produit INT NOT NULL,
    designation VARCHAR(255) NOT NULL,
    prix_ht DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_produit_categorie 
        FOREIGN KEY (id_categorie_produit) 
        REFERENCES dwh.dim_categorie_produit(id_categorie_produit)
);

-- Table DIM_TEMPS
CREATE TABLE IF NOT EXISTS dwh.dim_temps (
    id_temps DATE PRIMARY KEY,
    jour INT NOT NULL,
    mois INT NOT NULL,
    annee INT NOT NULL,
    trimestre INT NOT NULL,
    semestre INT NOT NULL,
    nom_mois VARCHAR(20) NOT NULL,
    nom_jour VARCHAR(20) NOT NULL,
    est_weekend BOOLEAN NOT NULL DEFAULT FALSE
);
