import os
import time
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

print("[DATA LAB] Démarrage de l'analyse prédictive Tassouma...")

# 1. Connexion au Data Warehouse PostgreSQL (Couche Mart de dbt)
engine = create_engine("postgresql+psycopg2://de_senior:dwh_password_2026@postgres_dwh:5432/tassouma_dwh")

# Requête pour extraire le CA Net quotidien historique calculé par dbt
query = """
    SELECT 
        v.date_id,
        t.date_complete,
        SUM(v.montant_net) as ca_net_journalier
    FROM mart.fact_ventes v
    JOIN mart.dim_temps t ON v.date_id = t.date_id
    GROUP BY v.date_id, t.date_complete
    ORDER BY t.date_complete ASC;
"""

# Chargement dans un DataFrame Pandas
print("Extraction des données de fact_ventes depuis PostgreSQL...")
df = pd.read_sql(query, engine)

if df.empty:
    print("Aucune donnée trouvée dans mart.fact_ventes. Assurez-vous d'avoir lancé 'dbt run'.")
else:
    df['date_complete'] = pd.to_datetime(df['date_complete'])
    print(f"{len(df)} jours d'historique de ventes chargés.")

    # 2. Préparation des données pour le Machine Learning (Feature Engineering)
    # On crée une variable numérique continue pour représenter le temps (le numéro du jour)
    df['jour_index'] = np.arange(len(df))
    
    X = df[['jour_index']] # Variable explicative : le temps
    y = df['ca_net_journalier'] # Variable à prédire : le CA Net

    # 3. Entraînement du modèle de prévision (Régression Linéaire)
    print("Entraînement du modèle de Machine Learning...")
    model = LinearRegression()
    model.fit(X, y)

    # 4. Prévision sur les 30 prochains jours (Forecasting)
    print("Génération des prévisions pour les 30 prochains jours...")
    futur_jours_index = np.arange(len(df), len(df) + 30).reshape(-1, 1)
    predictions_futures = model.predict(futur_jours_index)

    # Création des dates futures pour le reporting
    derniere_date = df['date_complete'].max()
    dates_futures = pd.date_range(start=derniere_date + pd.Timedelta(days=1), periods=30)

    df_forecast = pd.DataFrame({
        'date': dates_futures,
        'ca_net_predit': predictions_futures
    })

    # 5. Export des résultats dans la couche d'analyse de la base décisionnelle
    # Cela permet à Apache Superset d'afficher plus tard les prévisions !
    df_forecast.to_sql('ml_predictions_ventes', engine, schema='mart', if_exists='replace', index=False)
    print("Les prévisions ont été sauvegardées dans la table 'mart.ml_predictions_ventes'.")

    # 6. Génération du graphique de soutenance
    plt.figure(figsize=(12, 6))
    plt.plot(df['date_complete'], df['ca_net_journalier'], label='Historique Réel (DWH)', color='#1F4E79')
    plt.plot(df_forecast['date'], df_forecast['ca_net_predit'], label='Prévisions IA (30 jours)', color='#E27D60', linestyle='--')
    plt.title('Projet Tassouma - Sales Forecasting via Machine Learning', fontsize=14, fontweight='bold')
    plt.xlabel('Dates')
    plt.ylabel('Chiffre d\'Affaires Net ($)')
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)
    
    # Sauvegarde de l'image pour ton rapport ou ta présentation de soutenance
    plt.savefig('previsions_ventes_tassouma.png', dpi=300)
    print("Graphique de prévision généré avec succès sous le nom 'previsions_ventes_tassouma.png'.")

print("[DATA LAB] Travail terminé. Prêt pour la démo live !")