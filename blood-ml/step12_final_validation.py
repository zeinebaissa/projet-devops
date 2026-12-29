import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay
)


# ============================================================
# ÉTAPE 12 — VALIDATION FINALE DU MODÈLE
# ============================================================

print("=" * 70)
print("ÉTAPE 12 — VALIDATION FINALE DU MODÈLE")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT DU DATASET
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET")
print("-" * 70)
print("Dimensions :", df.shape)


# ============================================================
# 2. PRÉPARATION DE LA VARIABLE CIBLE
# ============================================================

df["availability"] = df["availability"].map({
    "No": 0,
    "Yes": 1
})

print("\nVARIABLE CIBLE")
print("-" * 70)

print(df["availability"].value_counts())
print("\n0 = No")
print("1 = Yes")


# ============================================================
# 3. SUPPRESSION DES VARIABLES NON UTILISÉES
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

df_model = df.drop(columns=columns_to_remove)


# ============================================================
# 4. VARIABLES DU MODÈLE FINAL
# ============================================================

features = [
    "gender",
    "age",
    "systolic_bp",
    "diastolic_bp",
    "pulse_rate",
    "bmi",
    "hemoglobin_g_dl",
    "medications",
    "city",
    "blood_group",
    "months_since_first_donation",
    "days_since_last_donation",
    "total_donations"
]

target = "availability"

X = df_model[features]
y = df_model[target]


print("\nVARIABLES UTILISÉES")
print("-" * 70)

for feature in features:
    print(" -", feature)


# ============================================================
# 5. SÉPARATION TRAIN / TEST
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nSÉPARATION DES DONNÉES")
print("-" * 70)

print("X_train :", X_train.shape)
print("X_test  :", X_test.shape)

print("\ny_train :")
print(y_train.value_counts())

print("\ny_test :")
print(y_test.value_counts())


# ============================================================
# 6. IDENTIFICATION DES VARIABLES
# ============================================================

categorical_features = [
    "gender",
    "medications",
    "city",
    "blood_group"
]

numerical_features = [
    "age",
    "systolic_bp",
    "diastolic_bp",
    "pulse_rate",
    "bmi",
    "hemoglobin_g_dl",
    "months_since_first_donation",
    "days_since_last_donation",
    "total_donations"
]


# ============================================================
# 7. PRÉTRAITEMENT
# ============================================================

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])


numerical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])


preprocessor = ColumnTransformer([
    ("num", numerical_pipeline, numerical_features),
    ("cat", categorical_pipeline, categorical_features)
])


# ============================================================
# 8. MODÈLES
# ============================================================

models = {

    "Logistic Regression": LogisticRegression(
        max_iter=3000,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}


# ============================================================
# 9. ENTRAÎNEMENT ET VALIDATION FINALE
# ============================================================

results = []

confusion_matrices = {}


for model_name, model in models.items():

    print("\n" + "=" * 70)
    print("MODÈLE :", model_name)
    print("=" * 70)

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    # Entraînement UNIQUEMENT sur train
    pipeline.fit(X_train, y_train)

    # Prédictions
    y_pred = pipeline.predict(X_test)

    # Probabilités pour ROC-AUC
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    # Métriques
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_proba)

    # Matrice de confusion
    cm = confusion_matrix(y_test, y_pred)

    confusion_matrices[model_name] = cm

    print("\nMÉTRIQUES")
    print("-" * 70)

    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1-score : {f1:.4f}")
    print(f"ROC-AUC  : {roc_auc:.4f}")

    print("\nMATRICE DE CONFUSION")
    print("-" * 70)

    print(cm)

    print("\nRAPPORT DE CLASSIFICATION")
    print("-" * 70)

    print(
        classification_report(
            y_test,
            y_pred,
            target_names=["No", "Yes"],
            zero_division=0
        )
    )

    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1,
        "ROC-AUC": roc_auc
    })


# ============================================================
# 10. TABLEAU FINAL
# ============================================================

results_df = pd.DataFrame(results)

print("\n")
print("=" * 70)
print("COMPARAISON FINALE")
print("=" * 70)

print(
    results_df.to_string(
        index=False
    )
)


# ============================================================
# 11. SAUVEGARDE DES RÉSULTATS
# ============================================================

results_df.to_csv(
    "final_model_results.csv",
    index=False
)

print("\nRésultats sauvegardés :")
print("final_model_results.csv")


# ============================================================
# 12. MATRICES DE CONFUSION
# ============================================================

fig, axes = plt.subplots(
    1,
    3,
    figsize=(15, 4)
)

for ax, (model_name, cm) in zip(
    axes,
    confusion_matrices.items()
):

    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["No", "Yes"]
    )

    disp.plot(
        ax=ax,
        values_format="d",
        colorbar=False
    )

    ax.set_title(model_name)


plt.tight_layout()

plt.savefig(
    "final_confusion_matrices.png",
    dpi=300
)

plt.show()


# ============================================================
# 13. GRAPHIQUE DES MÉTRIQUES
# ============================================================

metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1-score",
    "ROC-AUC"
]

x = np.arange(len(results_df))
width = 0.15

plt.figure(figsize=(12, 6))

for i, metric in enumerate(metrics):

    plt.bar(
        x + (i - 2) * width,
        results_df[metric],
        width,
        label=metric
    )

plt.xticks(
    x,
    results_df["Model"]
)

plt.ylabel("Score")
plt.title("Performance finale des modèles")
plt.ylim(0, 1)

plt.legend()

plt.tight_layout()

plt.savefig(
    "final_model_metrics.png",
    dpi=300
)

plt.show()


# ============================================================
# FIN
# ============================================================

print("\n")
print("=" * 70)
print("ÉTAPE 12 — VALIDATION FINALE TERMINÉE")
print("=" * 70)

print("\nFichiers générés :")
print(" - final_model_results.csv")
print(" - final_confusion_matrices.png")
print(" - final_model_metrics.png")

print("\nProchaine étape :")
print("ÉTAPE 13 — SÉLECTION ET SAUVEGARDE DU MODÈLE FINAL")