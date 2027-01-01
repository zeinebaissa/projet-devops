import pandas as pd
import joblib


print("=" * 70)
print("ÉTAPE 14 — PRÉDICTION SUR UN NOUVEAU DONNEUR")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT DU MODÈLE
# ============================================================

model = joblib.load("final_model.pkl")

print("\nModèle chargé : final_model.pkl")


# ============================================================
# 2. NOUVEAU DONNEUR
# ============================================================

new_donor = pd.DataFrame([{

    "gender": "Male",

    "age": 30,

    "systolic_bp": 120,

    "diastolic_bp": 80,

    "pulse_rate": 72,

    "bmi": 23.5,

    "hemoglobin_g_dl": 14.5,

    "medications": "No",

    "city": "Tunis",

    "blood_group": "O+",

    "months_since_first_donation": 60,

    "days_since_last_donation": 120,

    "total_donations": 5

}])


# ============================================================
# 3. AFFICHAGE DU DONNEUR
# ============================================================

print("\nDONNÉES DU NOUVEAU DONNEUR")
print("-" * 70)

for column in new_donor.columns:

    print(
        f"{column:35} : {new_donor[column].iloc[0]}"
    )


# ============================================================
# 4. PRÉDICTION
# ============================================================

prediction = model.predict(
    new_donor
)

probability = model.predict_proba(
    new_donor
)[0]


# ============================================================
# 5. RÉSULTAT
# ============================================================

prediction_label = (
    "Yes"
    if prediction[0] == 1
    else "No"
)


print("\n")
print("=" * 70)
print("RÉSULTAT DE LA PRÉDICTION")
print("=" * 70)

print(
    "\nAvailability :",
    prediction_label
)

print(
    "\nProbabilité No  :",
    f"{probability[0] * 100:.2f} %"
)

print(
    "Probabilité Yes :",
    f"{probability[1] * 100:.2f} %"
)


# ============================================================
# 6. INTERPRÉTATION
# ============================================================

print("\nINTERPRÉTATION")
print("-" * 70)

if prediction[0] == 1:

    print(
        "Le modèle estime que le donneur est disponible."
    )

else:

    print(
        "Le modèle estime que le donneur n'est pas disponible."
    )


# ============================================================
# FIN
# ============================================================

print("\n" + "=" * 70)
print("ÉTAPE 14 — TERMINÉE")
print("=" * 70)