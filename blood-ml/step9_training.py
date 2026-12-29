import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


print("=" * 70)
print("ÉTAPE 9 — ENTRAÎNEMENT DES MODÈLES")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT DU DATASET
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET CHARGÉ")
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
# 3. SUPPRESSION DES COLONNES INUTILES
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

df_ml = df.drop(columns=columns_to_remove)


# ============================================================
# 4. X ET y
# ============================================================

X = df_ml.drop(columns=[target])
y = df_ml[target]


print("\nX :", X.shape)
print("y :", y.shape)


# ============================================================
# 5. VARIABLES CATÉGORIELLES
# ============================================================

categorical_features = X.select_dtypes(
    include=["object", "str"]
).columns.tolist()


# ============================================================
# 6. VARIABLES NUMÉRIQUES
# ============================================================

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
# 7. PREPROCESSING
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
# 8. TRAIN / TEST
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
# 9. PREPROCESSING DES DONNÉES
# ============================================================

X_train_processed = preprocessor.fit_transform(X_train)

X_test_processed = preprocessor.transform(X_test)


print("\nDONNÉES APRÈS ENCODAGE")
print("-" * 70)
print("X_train_processed :", X_train_processed.shape)
print("X_test_processed  :", X_test_processed.shape)


# ============================================================
# 10. CRÉATION DES MODÈLES
# ============================================================

models = {

    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        random_state=42
    ),

    "Decision Tree": DecisionTreeClassifier(
        random_state=42,
        max_depth=5
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        max_depth=10
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}


# ============================================================
# 11. ENTRAÎNEMENT + ÉVALUATION
# ============================================================

results = []


for name, model in models.items():

    print("\n" + "=" * 70)
    print(f"MODÈLE : {name}")
    print("=" * 70)

    # Entraînement
    model.fit(
        X_train_processed,
        y_train
    )

    # Prédiction
    y_pred = model.predict(
        X_test_processed
    )

    # Métriques
    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    # Sauvegarde
    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1
    })

    # Affichage
    print("\nAccuracy :", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall   :", round(recall, 4))
    print("F1-score :", round(f1, 4))

    print("\nClassification Report :")
    print(
        classification_report(
            y_test,
            y_pred,
            target_names=["No", "Yes"],
            zero_division=0
        )
    )

    # Matrice de confusion
    cm = confusion_matrix(
        y_test,
        y_pred
    )

    print("Matrice de confusion :")
    print(cm)


# ============================================================
# 12. COMPARAISON DES MODÈLES
# ============================================================

results_df = pd.DataFrame(results)

print("\n" + "=" * 70)
print("COMPARAISON DES MODÈLES")
print("=" * 70)

print(
    results_df.to_string(
        index=False
    )
)


# ============================================================
# 13. SAUVEGARDE DES RÉSULTATS
# ============================================================

results_df.to_csv(
    "model_comparison.csv",
    index=False
)

print("\nRésultats sauvegardés dans :")
print("model_comparison.csv")


# ============================================================
# 14. GRAPHIQUE COMPARATIF
# ============================================================

results_plot = results_df.set_index("Model")

results_plot.plot(
    kind="bar",
    figsize=(12, 6)
)

plt.title(
    "Comparaison des modèles ML"
)

plt.ylabel(
    "Score"
)

plt.xlabel(
    "Modèle"
)

plt.ylim(
    0,
    1
)

plt.xticks(
    rotation=20
)

plt.legend(
    loc="lower right"
)

plt.tight_layout()

plt.savefig(
    "model_comparison.png"
)

plt.show()


# ============================================================
# 15. FIN
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 9 — ENTRAÎNEMENT TERMINÉ")
print("=" * 70)

print("\nFichiers créés :")
print("- model_comparison.csv")
print("- model_comparison.png")

print("\nProchaine étape :")
print("ÉTAPE 10 — ANALYSE DES RÉSULTATS ET IMPORTANCE DES VARIABLES")