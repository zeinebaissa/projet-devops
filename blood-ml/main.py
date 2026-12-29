
# ============================================================
# ÉTAPE 7 — ANALYSE DE LA VARIABLE CIBLE : AVAILABILITY
# ============================================================

import pandas as pd


# ============================================================
# 1. CHARGEMENT DU DATASET
# ============================================================

df = pd.read_csv("donors_clean.csv")

print("=" * 70)
print("DATASET CHARGÉ")
print("=" * 70)

print("Dimensions :", df.shape)
print()


# ============================================================
# 2. AFFICHER LES COLONNES DISPONIBLES
# ============================================================

print("=" * 70)
print("COLONNES DU DATASET")
print("=" * 70)

for i, col in enumerate(df.columns, start=1):
    print(i, "->", col)

print()


# ============================================================
# 3. VÉRIFICATION DE LA VARIABLE CIBLE
# ============================================================

print("=" * 70)
print("3. VARIABLE CIBLE : AVAILABILITY")
print("=" * 70)

if "availability" not in df.columns:
    print("ERREUR : la colonne 'availability' n'existe pas.")
    exit()

print("Valeurs uniques :")
print(df["availability"].unique())
print()

print("Nombre de valeurs manquantes :",
      df["availability"].isna().sum())
print()


# ============================================================
# 4. DISTRIBUTION GLOBALE DE AVAILABILITY
# ============================================================

print("=" * 70)
print("4. DISTRIBUTION DE AVAILABILITY")
print("=" * 70)

availability_counts = df["availability"].value_counts()

print(availability_counts)
print()

availability_percent = (
    df["availability"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("Pourcentages :")
print(availability_percent)
print()


# ============================================================
# 5. AVAILABILITY SELON LE GENRE
# ============================================================

print("=" * 70)
print("5. AVAILABILITY SELON LE GENRE")
print("=" * 70)

if "gender" in df.columns:

    gender_availability = pd.crosstab(
        df["gender"],
        df["availability"]
    )

    print("Effectifs :")
    print(gender_availability)
    print()

    print("Pourcentages par genre :")

    gender_availability_percent = pd.crosstab(
        df["gender"],
        df["availability"],
        normalize="index"
    ).mul(100).round(2)

    print(gender_availability_percent)

else:
    print("La colonne 'gender' n'existe pas.")

print()


# ============================================================
# 6. AVAILABILITY SELON LE GROUPE SANGUIN
# ============================================================

print("=" * 70)
print("6. AVAILABILITY SELON LE GROUPE SANGUIN")
print("=" * 70)

if "blood_group" in df.columns:

    blood_availability = pd.crosstab(
        df["blood_group"],
        df["availability"]
    )

    print("Effectifs :")
    print(blood_availability)
    print()

    print("Pourcentages par groupe sanguin :")

    blood_availability_percent = pd.crosstab(
        df["blood_group"],
        df["availability"],
        normalize="index"
    ).mul(100).round(2)

    print(blood_availability_percent)

else:
    print("La colonne 'blood_group' n'existe pas.")

print()


# ============================================================
# 7. AVAILABILITY SELON LA VILLE
# ============================================================

print("=" * 70)
print("7. AVAILABILITY SELON LA VILLE")
print("=" * 70)

if "city" in df.columns:

    city_availability = pd.crosstab(
        df["city"],
        df["availability"]
    )

    print("Effectifs :")
    print(city_availability)
    print()

    print("Pourcentages par ville :")

    city_availability_percent = pd.crosstab(
        df["city"],
        df["availability"],
        normalize="index"
    ).mul(100).round(2)

    print(city_availability_percent)

else:
    print("La colonne 'city' n'existe pas.")

print()


# ============================================================
# 8. VARIABLES NUMÉRIQUES SELON AVAILABILITY
# ============================================================

print("=" * 70)
print("8. VARIABLES NUMÉRIQUES SELON AVAILABILITY")
print("=" * 70)


numeric_features = [
    "age",
    "weight_kg",
    "height_cm",
    "systolic_bp",
    "diastolic_bp",
    "pulse_rate",
    "bmi",
    "hemoglobin_g_dl",
    "months_since_first_donation",
    "days_since_last_donation",
    "total_donations",
    "total_litres_donated",
    "show_rate",
    "avg_response_time_hours",
    "response_count",
    "responded_count",
    "no_response_count",
    "response_rate"
]


# Garder uniquement les colonnes qui existent
numeric_features = [
    col for col in numeric_features
    if col in df.columns
]


print("Variables numériques disponibles :")
print(numeric_features)
print()


if len(numeric_features) > 0:

    mean_by_availability = (
        df.groupby("availability")[numeric_features]
        .mean()
        .round(3)
    )

    print("MOYENNES :")
    print(mean_by_availability)

else:

    print("Aucune variable numérique disponible.")

print()


# ============================================================
# 9. MÉDIANES SELON AVAILABILITY
# ============================================================

print("=" * 70)
print("9. MÉDIANES SELON AVAILABILITY")
print("=" * 70)

if len(numeric_features) > 0:

    median_by_availability = (
        df.groupby("availability")[numeric_features]
        .median()
        .round(3)
    )

    print(median_by_availability)

else:

    print("Aucune variable numérique disponible.")

print()


# ============================================================
# 10. MÉDICAMENTS SELON AVAILABILITY
# ============================================================

print("=" * 70)
print("10. MÉDICAMENTS SELON AVAILABILITY")
print("=" * 70)

if "medications" in df.columns:

    medication_availability = pd.crosstab(
        df["medications"],
        df["availability"]
    )

    print("Effectifs :")
    print(medication_availability)
    print()

    print("Pourcentages :")

    medication_availability_percent = pd.crosstab(
        df["medications"],
        df["availability"],
        normalize="index"
    ).mul(100).round(2)

    print(medication_availability_percent)

else:

    print("La colonne 'medications' n'existe pas.")

print()


# ============================================================
# 11. RESPONSE RATE SELON AVAILABILITY
# ============================================================

print("=" * 70)
print("11. RESPONSE RATE SELON AVAILABILITY")
print("=" * 70)

if "response_rate" in df.columns:

    response_rate_analysis = (
        df.groupby("availability")["response_rate"]
        .agg([
            "count",
            "mean",
            "median",
            "min",
            "max"
        ])
        .round(3)
    )

    print(response_rate_analysis)

else:

    print("La colonne 'response_rate' n'existe pas.")
    print("Analyse ignorée.")

print()


# ============================================================
# 12. SHOW RATE SELON AVAILABILITY
# ============================================================

print("=" * 70)
print("12. SHOW RATE SELON AVAILABILITY")
print("=" * 70)

if "show_rate" in df.columns:

    show_rate_analysis = (
        df.groupby("availability")["show_rate"]
        .agg([
            "count",
            "mean",
            "median",
            "min",
            "max"
        ])
        .round(3)
    )

    print(show_rate_analysis)

else:

    print("La colonne 'show_rate' n'existe pas.")

print()


# ============================================================
# 13. DAYS SINCE LAST DONATION
# ============================================================

print("=" * 70)
print("13. DAYS SINCE LAST DONATION")
print("=" * 70)

if "days_since_last_donation" in df.columns:

    days_analysis = (
        df.groupby("availability")["days_since_last_donation"]
        .agg([
            "count",
            "mean",
            "median",
            "min",
            "max"
        ])
        .round(2)
    )

    print(days_analysis)

else:

    print("La colonne 'days_since_last_donation' n'existe pas.")

print()


# ============================================================
# 14. TOTAL DONATIONS
# ============================================================

print("=" * 70)
print("14. TOTAL DONATIONS")
print("=" * 70)

if "total_donations" in df.columns:

    donations_analysis = (
        df.groupby("availability")["total_donations"]
        .agg([
            "count",
            "mean",
            "median",
            "min",
            "max"
        ])
        .round(2)
    )

    print(donations_analysis)

else:

    print("La colonne 'total_donations' n'existe pas.")

print()


# ============================================================
# 15. RESPONSE HISTORY
# ============================================================

print("=" * 70)
print("15. RESPONSE HISTORY")
print("=" * 70)

if "response_history" in df.columns:

    print(
        "Nombre de valeurs différentes :",
        df["response_history"].nunique()
    )

    print()

    response_history_availability = pd.crosstab(
        df["response_history"],
        df["availability"]
    )

    print(response_history_availability)

else:

    print("La colonne 'response_history' n'existe pas.")

print()


# ============================================================
# 16. VARIABLES LES PLUS DIFFÉRENTES ENTRE YES ET NO
# ============================================================

print("=" * 70)
print("16. DIFFÉRENCE DES MOYENNES")
print("=" * 70)


difference = pd.DataFrame()


if (
    "Yes" in df["availability"].unique()
    and
    "No" in df["availability"].unique()
    and
    len(numeric_features) > 0
):

    means = (
        df.groupby("availability")[numeric_features]
        .mean()
    )

    difference = pd.DataFrame(index=numeric_features)

    difference["mean_No"] = means.loc["No"]

    difference["mean_Yes"] = means.loc["Yes"]

    difference["difference"] = (
        difference["mean_Yes"]
        -
        difference["mean_No"]
    )

    difference["abs_difference"] = (
        difference["difference"].abs()
    )

    difference = difference.sort_values(
        "abs_difference",
        ascending=False
    )

    print(difference.round(3))

else:

    print("Impossible de calculer les différences.")

print()


# ============================================================
# 17. VÉRIFICATION FINALE DES DONNÉES
# ============================================================

print("=" * 70)
print("17. VÉRIFICATION FINALE")
print("=" * 70)

print("Nombre de lignes :", len(df))
print("Nombre de colonnes :", len(df.columns))
print()

print("Valeurs manquantes :")

print(
    df.isna()
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print()

print("Doublons :", df.duplicated().sum())

print()


# ============================================================
# 18. SAUVEGARDE DES TABLEAUX D'ANALYSE
# ============================================================

if len(numeric_features) > 0:

    mean_by_availability.to_csv(
        "availability_numeric_means.csv"
    )

    median_by_availability.to_csv(
        "availability_numeric_medians.csv"
    )

    if not difference.empty:

        difference.to_csv(
            "availability_feature_differences.csv"
        )


# ============================================================
# FIN
# ============================================================

print("=" * 70)
print("ÉTAPE 7 — ANALYSE TERMINÉE")
print("=" * 70)

print()
print("Fichiers créés :")

if len(numeric_features) > 0:
    print("- availability_numeric_means.csv")
    print("- availability_numeric_medians.csv")

if not difference.empty:
    print("- availability_feature_differences.csv")

print()
print("Prochaine étape :")
print("ÉTAPE 8 — PRÉPARATION DU MODÈLE MACHINE LEARNING")

