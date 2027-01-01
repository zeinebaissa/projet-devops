import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer

print("=" * 70)
print("ÉTAPE 8 — PRÉPARATION DU MODÈLE MACHINE LEARNING")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT DU DATASET
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET CHARGÉ")
print("-" * 70)
print("Dimensions :", df.shape)


# ============================================================
# 2. VARIABLE CIBLE
# ============================================================

target = "availability"

print("\nVARIABLE CIBLE :", target)

print("\nValeurs de la cible :")
print(df[target].value_counts())


# ============================================================
# 3. ENCODAGE DE LA VARIABLE CIBLE
# ============================================================

# No  -> 0
# Yes -> 1

df[target] = df[target].map({
    "No": 0,
    "Yes": 1
})

print("\nCIBLE APRÈS ENCODAGE :")
print(df[target].value_counts())


# ============================================================
# 4. SUPPRESSION DES VARIABLES INUTILES
# ============================================================

columns_to_remove = [
    "donor_code",
    "full_name",
    "email",
    "mobile",

    # Variables temporelles / administratives
    "last_donation_date",
    "record_created",

    # Localisation précise
    "latitude",
    "longitude",

    # Variable textuelle redondante
    "blood_pressure",

    # Variable redondante avec total_donations
    "total_litres_donated",

    # Risque de data leakage
    "response_history",

    # Historique comportemental
    "show_rate",
    "avg_response_time_hours"
]

# Garder uniquement les colonnes réellement présentes
columns_to_remove = [
    col for col in columns_to_remove
    if col in df.columns
]

print("\nCOLONNES SUPPRIMÉES :")

for col in columns_to_remove:
    print(" -", col)

df_ml = df.drop(columns=columns_to_remove)


# ============================================================
# 5. AFFICHER LES VARIABLES CONSERVÉES
# ============================================================

print("\nVARIABLES CONSERVÉES :")
print("-" * 70)

for i, col in enumerate(df_ml.columns, start=1):
    print(f"{i:2} -> {col}")


# ============================================================
# 6. SÉPARATION X / y
# ============================================================

X = df_ml.drop(columns=[target])
y = df_ml[target]

print("\nDIMENSIONS :")
print("-" * 70)
print("X :", X.shape)
print("y :", y.shape)


# ============================================================
# 7. IDENTIFICATION DES VARIABLES CATÉGORIELLES
# ============================================================

categorical_features = X.select_dtypes(
    include=["object"]
).columns.tolist()

print("\nVARIABLES CATÉGORIELLES :")
print("-" * 70)

if categorical_features:
    for col in categorical_features:
        print(" -", col)
else:
    print("Aucune")


# ============================================================
# 8. IDENTIFICATION DES VARIABLES NUMÉRIQUES
# ============================================================

numeric_features = X.select_dtypes(
    include=["int64", "float64"]
).columns.tolist()

print("\nVARIABLES NUMÉRIQUES :")
print("-" * 70)

for col in numeric_features:
    print(" -", col)


# ============================================================
# 9. PREPROCESSING
# ============================================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            ),
            categorical_features
        ),
        (
            "numeric",
            "passthrough",
            numeric_features
        )
    ]
)


# ============================================================
# 10. TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


print("\nTRAIN / TEST")
print("-" * 70)

print("X_train :", X_train.shape)
print("X_test  :", X_test.shape)

print("y_train :", y_train.shape)
print("y_test  :", y_test.shape)


# ============================================================
# 11. DISTRIBUTION DE LA CIBLE
# ============================================================

print("\nDISTRIBUTION DE y_train :")
print(y_train.value_counts())

print("\nDISTRIBUTION DE y_test :")
print(y_test.value_counts())


# ============================================================
# 12. APPLICATION DU PREPROCESSING
# ============================================================

X_train_processed = preprocessor.fit_transform(X_train)

X_test_processed = preprocessor.transform(X_test)


print("\nAPRÈS PREPROCESSING")
print("-" * 70)

print("X_train_processed :", X_train_processed.shape)
print("X_test_processed  :", X_test_processed.shape)


# ============================================================
# 13. NOMS DES FEATURES APRÈS ENCODAGE
# ============================================================

feature_names = preprocessor.get_feature_names_out()

print("\nFEATURES FINALES :")
print("-" * 70)

for i, feature in enumerate(feature_names, start=1):
    print(f"{i:3} -> {feature}")


# ============================================================
# 14. VÉRIFICATION DES VALEURS MANQUANTES
# ============================================================

print("\nVALEURS MANQUANTES DANS X :")
print("-" * 70)

missing = X.isnull().sum()

print(missing[missing > 0])

if missing.sum() == 0:
    print("Aucune valeur manquante.")


# ============================================================
# 15. RÉSUMÉ FINAL
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 8 — PRÉPARATION TERMINÉE")
print("=" * 70)

print("\nRésumé :")
print("Nombre total de lignes :", len(df))

print("Nombre de variables avant préparation :", len(df.columns) - 1)

print("Nombre de variables avant encodage :", X.shape[1])

print("Nombre de features après encodage :", X_train_processed.shape[1])

print("Taille train :", len(X_train))
print("Taille test  :", len(X_test))

print("\nProchaine étape :")
print("ÉTAPE 9 — ENTRAÎNEMENT DES MODÈLES")