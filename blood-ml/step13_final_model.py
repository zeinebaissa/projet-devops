import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier


print("=" * 70)
print("ÉTAPE 13 — ENTRAÎNEMENT ET SAUVEGARDE DU MODÈLE FINAL")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("\nDATASET")
print("-" * 70)
print("Dimensions :", df.shape)


# ============================================================
# 2. VARIABLE CIBLE
# ============================================================

df["availability"] = df["availability"].map({
    "No": 0,
    "Yes": 1
})


# ============================================================
# 3. VARIABLES DU MODÈLE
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


X = df[features]
y = df[target]


print("\nVARIABLES")
print("-" * 70)

for feature in features:
    print(" -", feature)


# ============================================================
# 4. TYPES DE VARIABLES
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
# 5. PREPROCESSING
# ============================================================

categorical_pipeline = Pipeline([
    (
        "imputer",
        SimpleImputer(
            strategy="most_frequent"
        )
    ),
    (
        "onehot",
        OneHotEncoder(
            handle_unknown="ignore"
        )
    )
])


numerical_pipeline = Pipeline([
    (
        "imputer",
        SimpleImputer(
            strategy="median"
        )
    ),
    (
        "scaler",
        StandardScaler()
    )
])


preprocessor = ColumnTransformer([
    (
        "num",
        numerical_pipeline,
        numerical_features
    ),
    (
        "cat",
        categorical_pipeline,
        categorical_features
    )
])


# ============================================================
# 6. RANDOM FOREST FINAL
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42
)


# ============================================================
# 7. PIPELINE FINAL
# ============================================================

final_pipeline = Pipeline([
    (
        "preprocessor",
        preprocessor
    ),
    (
        "model",
        model
    )
])


# ============================================================
# 8. ENTRAÎNEMENT
# ============================================================

print("\nENTRAÎNEMENT")
print("-" * 70)

print("Entraînement du Random Forest sur les 1000 observations...")

final_pipeline.fit(
    X,
    y
)

print("Entraînement terminé.")


# ============================================================
# 9. VÉRIFICATION
# ============================================================

print("\nVÉRIFICATION")
print("-" * 70)

predictions = final_pipeline.predict(X)

print(
    "Nombre de prédictions :",
    len(predictions)
)

print(
    "Classes prédites :",
    set(predictions)
)


# ============================================================
# 10. SAUVEGARDE
# ============================================================

model_filename = "final_model.pkl"

joblib.dump(
    final_pipeline,
    model_filename
)


print("\nMODÈLE SAUVEGARDÉ")
print("-" * 70)

print(
    "Fichier :",
    model_filename
)


# ============================================================
# 11. TEST DU CHARGEMENT
# ============================================================

print("\nTEST DU CHARGEMENT")
print("-" * 70)

loaded_model = joblib.load(
    model_filename
)

print("Modèle chargé avec succès.")


# ============================================================
# 12. TEST D'UNE PRÉDICTION
# ============================================================

sample = X.iloc[[0]]

prediction = loaded_model.predict(sample)

probability = loaded_model.predict_proba(sample)[0]


print("\nTEST DE PRÉDICTION")
print("-" * 70)

print(
    "Prédiction :",
    "Yes" if prediction[0] == 1 else "No"
)

print(
    "Probabilité No :",
    round(probability[0], 4)
)

print(
    "Probabilité Yes:",
    round(probability[1], 4)
)


# ============================================================
# FIN
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 13 — TERMINÉE")
print("=" * 70)

print("\nFichier final :")
print("final_model.pkl")

print("\nProchaine étape :")
print("ÉTAPE 14 — TEST AVEC UN NOUVEAU DONNEUR")