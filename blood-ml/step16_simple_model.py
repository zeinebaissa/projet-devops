import json

import joblib
import numpy as np
import pandas as pd
import sklearn

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    RepeatedStratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


print("=" * 70)
print("ÉTAPE 16 — MODÈLE SIMPLE (4 VARIABLES)")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET")
print("-" * 70)
print("Dimensions :", df.shape)


# ============================================================
# 2. CIBLE
# ============================================================

target = "availability"

df[target] = df[target].map({"No": 0, "Yes": 1})

print("\nDistribution de la cible :")
print(df[target].value_counts())


# ============================================================
# 3. VARIABLES
# ============================================================
# Ces 4 variables sont celles qui portent le signal dans les données.
# Les variables médicales (bmi, tension, pouls, hémoglobine...) ajoutent
# du bruit et font baisser l'AUC : elles servent à l'éligibilité médicale,
# pas à prédire la réponse du donneur.

features = [
    "days_since_last_donation",
    "total_donations",
    "months_since_first_donation",
    "show_rate",
]

X = df[features]
y = df[target]

print("\nVARIABLES UTILISÉES")
print("-" * 70)

for f in features:
    print(" -", f)


# ============================================================
# 4. PIPELINE (imputation + standardisation + régression logistique)
# ============================================================

def build_pipeline():
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=3000, random_state=42)),
    ])


# ============================================================
# 5. VALIDATION CROISÉE RÉPÉTÉE (5 plis x 5 répétitions = 25 scores)
# ============================================================

print("\n" + "=" * 70)
print("VALIDATION CROISÉE RÉPÉTÉE (5x5)")
print("=" * 70)

cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=42)

scores = cross_validate(
    build_pipeline(),
    X,
    y,
    cv=cv,
    scoring=["roc_auc", "accuracy", "precision", "recall", "f1"],
    n_jobs=-1,
)

cv_results = {}

for metric in ["roc_auc", "accuracy", "precision", "recall", "f1"]:
    values = scores[f"test_{metric}"]
    cv_results[metric] = {
        "mean": float(values.mean()),
        "std": float(values.std()),
    }
    print(f"{metric:10s}: {values.mean():.4f} +/- {values.std():.4f}")

print("\nRéférence hasard : AUC = 0.50, accuracy = ~0.50")


# ============================================================
# 6. CONTRÔLE SUR UN SPLIT TRAIN / TEST
# ============================================================

print("\n" + "=" * 70)
print("CONTRÔLE TRAIN / TEST (80 / 20)")
print("=" * 70)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

check_pipe = build_pipeline()
check_pipe.fit(X_train, y_train)

y_pred = check_pipe.predict(X_test)
y_proba = check_pipe.predict_proba(X_test)[:, 1]

print(f"Accuracy : {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision: {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall   : {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1-score : {f1_score(y_test, y_pred, zero_division=0):.4f}")
print(f"ROC-AUC  : {roc_auc_score(y_test, y_proba):.4f}")

print("\nMatrice de confusion :")
print(confusion_matrix(y_test, y_pred))

print(
    "\nATTENTION : sur 200 lignes, ces valeurs varient de plusieurs points "
    "selon le split. Fie-toi à la validation croisée ci-dessus."
)


# ============================================================
# 7. COEFFICIENTS (interprétation)
# ============================================================

print("\n" + "=" * 70)
print("COEFFICIENTS DU MODÈLE (variables standardisées)")
print("=" * 70)

# Entraînement final sur toutes les données
final_pipeline = build_pipeline()
final_pipeline.fit(X, y)

coefs = final_pipeline.named_steps["model"].coef_[0]

coef_df = pd.DataFrame({
    "feature": features,
    "coefficient": coefs,
}).sort_values("coefficient", key=abs, ascending=False)

print(coef_df.to_string(index=False))

print("\nLecture : coefficient > 0 => augmente la probabilité de disponibilité,")
print("          coefficient < 0 => la diminue.")


# ============================================================
# 8. SAUVEGARDE
# ============================================================

model_filename = "final_model_simple.pkl"

joblib.dump(final_pipeline, model_filename)

metadata = {
    "model": "LogisticRegression",
    "features": features,
    "target": "availability (1 = Yes, 0 = No)",
    "sklearn_version": sklearn.__version__,
    "cv_5x5": cv_results,
}

with open("final_model_simple_meta.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

coef_df.to_csv("final_model_simple_coefficients.csv", index=False)

print("\n" + "=" * 70)
print("SAUVEGARDE")
print("=" * 70)
print("Modèle      :", model_filename)
print("Métadonnées :", "final_model_simple_meta.json")
print("Coefficients:", "final_model_simple_coefficients.csv")
print("Version scikit-learn :", sklearn.__version__)


# ============================================================
# 9. TEST DE RECHARGEMENT + PRÉDICTION SUR UN NOUVEAU DONNEUR
# ============================================================

loaded = joblib.load(model_filename)

new_donor = pd.DataFrame([{
    "days_since_last_donation": 120,
    "total_donations": 5,
    "months_since_first_donation": 60,
    "show_rate": 0.60,
}])

proba = loaded.predict_proba(new_donor[features])[0]

print("\n" + "=" * 70)
print("TEST : NOUVEAU DONNEUR")
print("=" * 70)

print(new_donor.T.to_string(header=False))
print(f"\nProbabilité de disponibilité : {proba[1] * 100:.1f} %")
print(f"Probabilité d'indisponibilité: {proba[0] * 100:.1f} %")

print("\n" + "=" * 70)
print("ÉTAPE 16 — TERMINÉE")
print("=" * 70)

print("\nRappel : à ~0.60 d'AUC, utilise le score pour TRIER les donneurs,")
print("pas pour exclure quelqu'un automatiquement.")
