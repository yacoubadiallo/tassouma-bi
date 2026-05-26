import os
import time
import pandas as pd
from sqlalchemy import create_engine, text
import boto3
from botocore.client import Config

print("[INGESTION] Démarrage du pipeline d'ingestion Tassouma...")

# Attente de sécurité pour s'assurer que MySQL et Postgres ont fini d'initialiser leurs données
print("Attente des bases de données (15 secondes)...")
time.sleep(15)

# Connexions aux bases
mysql_engine = create_engine("mysql+pymysql://root:root_password@mysql_source:3306/projetbi")
postgres_engine = create_engine("postgresql+psycopg2://de_senior:dwh_password_2026@postgres_dwh:5432/tassouma_dwh")

# Connexion à MinIO (S3)
s3 = boto3.client(
    's3',
    endpoint_url='http://minio:9000',
    aws_access_key_id='admin_tassouma',
    aws_secret_access_key='strong_password_2026',
    config=Config(signature_version='s3v4')
)

# 1. Création automatique du Bucket dans le Data Lake
bucket_name = 'tassouma-bronze'
try:
    s3.create_bucket(Bucket=bucket_name)
    print(f"[MINIO] Bucket '{bucket_name}' créé avec succès.")
except Exception as e:
    print(f"[MINIO] Bucket '{bucket_name}' déjà existant.")

# 2. Création du schéma brut dans PostgreSQL
with postgres_engine.connect() as conn:
    conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw_source;"))
    conn.commit()
    print("[POSTGRES] Schéma 'raw_source' validé.")

# Liste des tables à extraire de l'application Django de Tassouma
tables = [
    "core_pays", "core_ville", "core_boutique", "core_categorie", 
    "core_marque", "core_promotion", "core_produit", "core_stock", 
    "core_centre", "core_commandeachat", "core_lignecommandeachat", 
    "core_achat", "core_vente", "core_lignevente", "auth_user"
]

# 3. Boucle d'ingestion ELT
for table in tables:
    try:
        print(f"Traitement de la table : {table}")
        
        # Extraction (Extract)
        df = pd.read_sql(f"SELECT * FROM {table}", mysql_engine)
        print(f"   ↳ {len(df)} lignes extraites de MySQL.")
        
        # Stockage local temporaire en Parquet
        local_file = f"{table}.parquet"
        df.to_parquet(local_file, index=False)
        
        # Chargement dans MinIO (Load Bronze Layer)
        s3.upload_file(local_file, bucket_name, f"landing/{table}.parquet")
        print(f"   ↳ Fichier poussé dans MinIO (s3://{bucket_name}/landing/{table}.parquet)")
        
        # Chargement dans PostgreSQL (Load Raw Source Schema)
        df.to_sql(table, postgres_engine, schema='raw_source', if_exists='replace', index=False)
        print(f"   ↳ Données brutes copiées dans Postgres (raw_source.{table})")
        
        # Nettoyage du fichier local temporaire
        os.remove(local_file)
        
    except Exception as e:
        print(f"Erreur lors du traitement de la table {table}: {str(e)}")

print("[INGESTION] Pipeline terminé avec succès ! Toutes les données sont centralisées.")