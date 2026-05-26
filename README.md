# Case Study : Modern Data Stack & Predictive BI — Tassouma Group

[![Freelance Project](https://img.shields.io/badge/Status-Delivered%20%26%20Production-Ready-success?style=for-the-badge&logo=github)](https://github.com/)
[![Stack](https://img.shields.io/badge/Architecture-ELT%20%7C%20Conteneuris%C3%A9e-blue?style=for-the-badge)](https://github.com/)

**Consultant Data Engineer & BI :** Yacoub  
**Client :** Groupe Tassouma (Secteur Commercial / Retail — Afrique de l'Ouest)  
**Objectif de la mission :** Centralisation, modélisation multidimensionnelle et déploiement d'une infrastructure décisionnelle unifiée pour le pilotage des ventes multi-pays (Mali, Niger, Burkina Faso).

---

## Contexte et Enjeux Business

Le Groupe Tassouma faisait face à un éparpillement critique de ses flux de données (transactions gérées sur une application métier Django isolée). La direction générale manquait de visibilité consolidée pour piloter ses performances macro et micro-opérationnelles. 

### Mission réalisée :
* **Ingestion de masse :** Centralisation d'un historique de **148 408 lignes de ventes brutes**.
* **Fiabilisation financière :** Alignement des règles métiers (application automatique des remises complexes selon les calendriers de campagnes promotionnelles).
* **Création de valeur prédictive :** Intégration d'un module de Machine Learning pour anticiper les flux de trésorerie (Forecasting du Chiffre d'Affaires Net à J+30).
* **Gouvernance :** Implémentation d'une politique d'accès RBAC (Restitution No-Code sécurisée pour les décideurs, isolation des couches de données pour l'équipe technique).

---

## Architecture Technique de la Solution (Modern Data Stack)

La solution a été entièrement architecturée de manière moderne (approche **ELT**), modulaire et reproductible via **Docker Compose** afin de garantir l'indépendance de la maintenance pour les équipes internes du client (DSI).

* **Source (OLTP) :** MySQL (Base de production de l'application Django).
* **Data Lake (Couche Bronze) :** **MinIO** (S3-Compatible) avec stockage immuable compressé au format **Parquet**.
* **Data Warehouse (OLAP) :** **PostgreSQL** structuré en schémas de données isolés (`raw_source`, `staging`, `mart`).
* **Transformation de Données :** **dbt (Data Build Tool)** pour l'application des règles financières et la matérialisation du modèle en étoile.
* **Orchestration :** **Apache Airflow** garantissant le rafraîchissement quotidien automatique de la donnée.
* **Data Lab (IA) :** **Jupyter Lab / Python** pour le pipeline de régression linéaire prédictif.
* **Restitution (BI) :** **Metabase** pour la livraison des dashboards métiers interactifs.

---

## Représentation du Pipeline de Données (Data Flow)

```mermaid
graph LR
    %% Définition des styles de blocs
    classDef source fill:#f9f,stroke:#333,stroke-width:2px;
    classDef lake fill:#bbf,stroke:#333,stroke-width:2px;
    classDef dwh fill:#fbf,stroke:#333,stroke-width:2px;
    classDef bi fill:#bfb,stroke:#333,stroke-width:2px;

    subgraph OLTP [Production Client]
        A[(MySQL Source<br>core_*)]:::source
    end

    subgraph Storage [Data Lake - Bronze]
        B[MinIO Storage<br>Fichiers Parquet]:::lake
    end

    subgraph DWH [Data Warehouse Central]
        C[(Schéma: raw_source)]:::dwh
        D[(Schéma: staging)]:::dwh
        E[(Schéma: mart<br>Modèle en Étoile)]:::dwh
    end

    subgraph Analytics [Restitution Fine & IA]
        F[Jupyter Data Lab<br>Forecasting Modèle]:::bi
        G[Metabase BI<br>Dashboards Exécutifs]:::bi
    end

    %% Flux de données
    A -->|1. Extraction par lots| B
    B -->|2. Chargement brut copy| C
    C -->|3. dbt staging<br>Typage & Nettoyage| D
    D -->|4. dbt mart<br>Modélisation en Étoile| E
    E -->|5. Flux d'apprentissage| F
    F -->|6. Réinjection des Prévisions| E
    E -->|7. Requêtage Direct| G

    subgraph Orchestrateur [Moteur d'Orchestration]
        H[Apache Airflow Scheduler]
    end
    H -.->|Supervision| A
    H -.->|DockerOperator: Ingestion| B
    H -.->|DockerOperator: dbt run| C

````

## Structure des Livrables Code

```text
├── airflow/               # Configuration et scripts de l'orchestrateur central
│   └── dags/
│       └── Tassouma_orchestratio.py  # DAG de production gérant les dépendances
├── data_lab/              # Scripts du Data Lab (Modèles ML & Scoring)
│   └── sale_forecasting.py # Script de génération des prévisions à J+30
├── dbt_project/           # Projet dbt contenant la logique métier SQL
│   └── models/
│       └── marts/         # Matérialisation finale (fact_ventes, dim_boutiques...)
├── ingestion/             # Script d'ingestion brute (Python de production)
│   └── ingest.py          # Pipeline automatisé MySQL -> MinIO -> Postgres Raw
├── docker-compose.yaml    # Définition des conteneurs de la stack applicative
└── README.md              # Présentation de la mission


## Guide de Déploiement & Spécifications (Handover DSI)

### 1. Prérequis Système
* **Docker & Docker Compose** installés de manière native sur l'environnement d'hébergement du client.
* Ressources minimales recommandées et allouées à la VM Docker : **4 Go RAM**.

### 2. Lancement de l'Infrastructure
Pour instancier l'ensemble des conteneurs isolés et interconnectés sur le réseau privé virtuel du projet, exécutez la commande système suivante à la racine :

```bash
docker-compose up -d
````

### 3. Cartographie des Accès (Interfaces Éditeurs)
Une fois le déploiement validé, les différentes consoles d'administration et plateformes de restitution sont accessibles aux équipes habilitées via les URLs ci-dessous :

* **Portail Apache Airflow (Supervision des pipelines) :** `http://localhost:8080`
* **Metabase BI (Visualisation Métier & Dashboards) :** `http://localhost:3000`
* **Console MinIO (Vérification du Data Lake Bronze) :** `http://localhost:9001`
* **Jupyter Lab (Environnement Data Science & Lab IA) :** `http://localhost:8888`

---

## Maintenance et Procédures de Support Exceptionnelles

#### Actualisation forcée des données financières (dbt)
En cas de clôture comptable intermédiaire ou de demande métier urgente exigeant une reconstruction immédiate du modèle en étoile (couche `mart`) sans attendre l'exécution planifiée de la tâche Apache Airflow à minuit, exécutez la commande système suivante :

```bash
docker-compose run --rm dbt run
````

#### Recalcul du modèle prédictif (Data Science)
Pour forcer le réapprentissage de l'algorithme, la mise à jour des courbes prévisionnelles de Chiffre d'Affaires Net à J+30 et l'actualisation des données affichées sur le tableau de bord exécutif, exécutez la commande suivante :

```bash
docker exec -it tassouma_data_lab python /home/jovyan/work/sale_forecasting.py
````