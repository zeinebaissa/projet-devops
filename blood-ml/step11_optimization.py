import pandas as pd
import numpy as np

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)

from sklearn.preprocessing import (
    OneHotEncoder,
    StandardScaler
)

from sklearn.compose import ColumnTransformer

from sklearn.pipeline import Pipeline

from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression

from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)


print("=" * 70)
print("ÉTAPE 11 — AMÉLIORATION ET OPTIMISATION")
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
# 3. COLONNES À EXCLURE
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


# ============================================================
# 4. DATASET ML
# ============================================================

df_ml = df.drop(
    columns=columns_to_remove
)


# ============================================================
# 5. VARIABLES BASELINE
# ============================================================

X = df_ml.drop(
    columns=[target]
)

y = df_ml[target]


print("\nVARIABLES BASELINE")
print("-" * 70)

for col in X.columns:
    print(" -", col)


# ============================================================
# 6. MODÈLE B
#    SUPPRESSION HEIGHT + WEIGHT
# ============================================================

X_reduced = X.drop(
    columns=[
        "height_cm",
        "weight_kg"
    ],
    errors="ignore"
)


print("\nVARIABLES MODÈLE B")
print("-" * 70)

for col in X_reduced.columns:
    print(" -", col)


# ============================================================
# 7. MODÈLE C
#    VARIABLES PRINCIPALES
# ============================================================

important_variables = [
    "age",
    "bmi",
    "systolic_bp",
    "diastolic_bp",
    "pulse_rate",
    "hemoglobin_g_dl",
    "months_since_first_donation",
    "days_since_last_donation",
    "total_donations",
    "gender",
    "medications",
    "city",
    "blood_group"
]

important_variables = [
    col for col in important_variables
    if col in X.columns
]

X_important = X[
    important_variables
]


print("\nVARIABLES MODÈLE C")
print("-" * 70)

for col in X_important.columns:
    print(" -", col)


# ============================================================
# 8. FONCTION DE PREPROCESSING
# ============================================================

def create_preprocessor(X_data):

    categorical = X_data.select_dtypes(
        include=["object", "str"]
    ).columns.tolist()

    numerical = X_data.select_dtypes(
        include=["int64", "float64"]
    ).columns.tolist()

    preprocessor = ColumnTransformer(
        transformers=[

            (
                "categorical",
                Pipeline([
                    (
                        "imputer",
                        SimpleImputer(
                            strategy="most_frequent"
                        )
                    ),
                    (
                        "encoder",
                        OneHotEncoder(
                            handle_unknown="ignore"
                        )
                    )
                ]),
                categorical
            ),

            (
                "numerical",
                Pipeline([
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
                ]),
                numerical
            )
        ]
    )

    return preprocessor


# ============================================================
# 9. MODÈLES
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
# 10. CROSS VALIDATION
# ============================================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


# ============================================================
# 11. FONCTION D'ÉVALUATION
# ============================================================

def evaluate_dataset(
    dataset_name,
    X_data
):

    print("\n" + "=" * 70)
    print("DATASET :", dataset_name)
    print("=" * 70)

    results = []

    for model_name, model in models.items():

        print("\nModèle :", model_name)

        preprocessor = create_preprocessor(
            X_data
        )

        pipeline = Pipeline([
            (
                "preprocessing",
                preprocessor
            ),
            (
                "model",
                model
            )
        ])

        scores = cross_validate(
            pipeline,
            X_data,
            y,
            cv=cv,
            scoring=[
                "accuracy",
                "precision",
                "recall",
                "f1"
            ],
            n_jobs=-1
        )

        accuracy_mean = scores[
            "test_accuracy"
        ].mean()

        accuracy_std = scores[
            "test_accuracy"
        ].std()

        precision_mean = scores[
            "test_precision"
        ].mean()

        recall_mean = scores[
            "test_recall"
        ].mean()

        f1_mean = scores[
            "test_f1"
        ].mean()

        print(
            "Accuracy :",
            round(accuracy_mean, 4),
            "+/-",
            round(accuracy_std, 4)
        )

        print(
            "Precision:",
            round(precision_mean, 4)
        )

        print(
            "Recall   :",
            round(recall_mean, 4)
        )

        print(
            "F1-score :",
            round(f1_mean, 4)
        )

        results.append({
            "Dataset": dataset_name,
            "Model": model_name,
            "Accuracy": accuracy_mean,
            "Accuracy_std": accuracy_std,
            "Precision": precision_mean,
            "Recall": recall_mean,
            "F1-score": f1_mean
        })

    return results


# ============================================================
# 12. ÉVALUATION DES 3 DATASETS
# ============================================================

all_results = []


all_results.extend(
    evaluate_dataset(
        "Baseline",
        X
    )
)


all_results.extend(
    evaluate_dataset(
        "Sans height + weight",
        X_reduced
    )
)


all_results.extend(
    evaluate_dataset(
        "Variables principales",
        X_important
    )
)


# ============================================================
# 13. TABLEAU FINAL
# ============================================================

results_df = pd.DataFrame(
    all_results
)


print("\n" + "=" * 70)
print("COMPARAISON FINALE")
print("=" * 70)

print(
    results_df.to_string(
        index=False
    )
)


# ============================================================
# 14. SAUVEGARDE
# ============================================================

results_df.to_csv(
    "optimization_results.csv",
    index=False
)


print("\nRésultat sauvegardé :")
print("optimization_results.csv")


# ============================================================
# 15. FIN
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 11 — OPTIMISATION TERMINÉE")
print("=" * 70)

print("\nProchaine étape :")
print("ÉTAPE 12 — VALIDATION FINALE DU MODÈLE")