import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance


print("=" * 70)
print("ÉTAPE 10 — ANALYSE DES VARIABLES")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET")
print("-" * 70)
print("Dimensions :", df.shape)


# ============================================================
# 2. ENCODAGE DE LA CIBLE
# ============================================================

target = "availability"

df[target] = df[target].map({
    "No": 0,
    "Yes": 1
})


# ============================================================
# 3. SUPPRESSION DES VARIABLES INUTILES / RISQUEES
# ============================================================

columns_to_remove = [
    "donor_code",
    "full_name",
    "email",
    "mobile",
    "last_donation_date",
    "record_created",
    "latitude",
    "longitude",
    "blood_pressure",
    "total_litres_donated",
    "response_history",
    "show_rate",
    "avg_response_time_hours"
]

columns_to_remove = [
    col for col in columns_to_remove
    if col in df.columns
]

df_ml = df.drop(
    columns=columns_to_remove
)


# ============================================================
# 4. X / y
# ============================================================

X = df_ml.drop(
    columns=[target]
)

y = df_ml[target]


# ============================================================
# 5. VARIABLES
# ============================================================

categorical_features = X.select_dtypes(
    include=["object", "str"]
).columns.tolist()

numeric_features = X.select_dtypes(
    include=["int64", "float64"]
).columns.tolist()


print("\nVARIABLES CATÉGORIELLES :")
for col in categorical_features:
    print(" -", col)


print("\nVARIABLES NUMÉRIQUES :")
for col in numeric_features:
    print(" -", col)


# ============================================================
# 6. PREPROCESSING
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
# 7. TRAIN / TEST
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# ============================================================
# 8. ENCODAGE
# ============================================================

X_train_processed = preprocessor.fit_transform(
    X_train
)

X_test_processed = preprocessor.transform(
    X_test
)


feature_names = (
    preprocessor
    .get_feature_names_out()
)


# ============================================================
# 9. RANDOM FOREST
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=10,
    random_state=42
)


print("\nENTRAÎNEMENT RANDOM FOREST")
print("-" * 70)

model.fit(
    X_train_processed,
    y_train
)

print("Entraînement terminé.")


# ============================================================
# 10. IMPORTANCE DES FEATURES
# ============================================================

importance = pd.DataFrame({
    "feature": feature_names,
    "importance": model.feature_importances_
})


importance = importance.sort_values(
    by="importance",
    ascending=False
)


print("\n" + "=" * 70)
print("IMPORTANCE DES FEATURES")
print("=" * 70)

print(
    importance.head(20).to_string(
        index=False
    )
)


# ============================================================
# 11. AGRÉGER L'IMPORTANCE PAR VARIABLE ORIGINALE
# ============================================================

aggregated_importance = []


for col in numeric_features:

    matching = importance[
        importance["feature"].str.contains(
            f"numeric__{col}",
            regex=False
        )
    ]

    aggregated_importance.append({
        "variable": col,
        "importance": matching["importance"].sum()
    })


for col in categorical_features:

    prefix = f"categorical__{col}_"

    matching = importance[
        importance["feature"].str.startswith(
            prefix
        )
    ]

    aggregated_importance.append({
        "variable": col,
        "importance": matching["importance"].sum()
    })


aggregated_df = pd.DataFrame(
    aggregated_importance
)


aggregated_df = aggregated_df.sort_values(
    by="importance",
    ascending=False
)


print("\n" + "=" * 70)
print("IMPORTANCE PAR VARIABLE")
print("=" * 70)

print(
    aggregated_df.to_string(
        index=False
    )
)


# ============================================================
# 12. SAUVEGARDE
# ============================================================

importance.to_csv(
    "feature_importance.csv",
    index=False
)

aggregated_df.to_csv(
    "variable_importance.csv",
    index=False
)


# ============================================================
# 13. GRAPHIQUE
# ============================================================

top_features = aggregated_df.head(10)

plt.figure(
    figsize=(10, 6)
)

plt.barh(
    top_features["variable"][::-1],
    top_features["importance"][::-1]
)

plt.xlabel(
    "Importance"
)

plt.ylabel(
    "Variable"
)

plt.title(
    "Top 10 des variables importantes"
)

plt.tight_layout()

plt.savefig(
    "variable_importance.png"
)

plt.show()


# ============================================================
# 14. CORRELATIONS NUMERIQUES
# ============================================================

print("\n" + "=" * 70)
print("CORRÉLATIONS AVEC AVAILABILITY")
print("=" * 70)

correlations = df_ml[
    numeric_features + [target]
].corr()["availability"].drop(
    "availability"
).sort_values(
    key=abs,
    ascending=False
)

print(correlations)


# ============================================================
# 15. FIN
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 10 — ANALYSE TERMINÉE")
print("=" * 70)

print("\nFichiers créés :")
print("- feature_importance.csv")
print("- variable_importance.csv")
print("- variable_importance.png")

print("\nProchaine étape :")
print("ÉTAPE 11 — AMÉLIORATION ET OPTIMISATION DES MODÈLES")