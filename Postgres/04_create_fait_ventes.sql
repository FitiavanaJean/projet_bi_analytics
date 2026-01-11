-- ==========================================
-- TABLE DE FAITS CENTRALE
-- ==========================================

CREATE TABLE IF NOT EXISTS dwh.fait_ventes (
    id_vente INT PRIMARY KEY,
    id_client INT NOT NULL,
    id_produit VARCHAR(50) NOT NULL,
    id_temps DATE NOT NULL,
    quantite INT NOT NULL,
    prix_vente DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_vente_client 
        FOREIGN KEY (id_client) 
        REFERENCES dwh.dim_client(id_client),
    CONSTRAINT fk_vente_produit 
        FOREIGN KEY (id_produit) 
        REFERENCES dwh.dim_produit(id_produit),
    CONSTRAINT fk_vente_temps 
        FOREIGN KEY (id_temps) 
        REFERENCES dwh.dim_temps(id_temps)
);

-- Index pour optimiser les requêtes analytiques
CREATE INDEX IF NOT EXISTS idx_fait_ventes_client ON dwh.fait_ventes(id_client);
CREATE INDEX IF NOT EXISTS idx_fait_ventes_produit ON dwh.fait_ventes(id_produit);
CREATE INDEX IF NOT EXISTS idx_fait_ventes_temps ON dwh.fait_ventes(id_temps);
