import pandas as pd
import joblib
import matplotlib.pyplot as plt


print("=" * 70)
print("ÉTAPE 15 — ANALYSE DU MODÈLE FINAL")
print("=" * 70)


# ============================================================
# 1. CHARGEMENT DU MODÈLE
# ============================================================

model = joblib.load("final_model.pkl")

print("\nMODÈLE")
print("-" * 70)
print("Fichier chargé : final_model.pkl")


# ============================================================
# 2. RÉCUPÉRATION DES ÉTAPES DU PIPELINE
# ============================================================

preprocessor = model.named_steps["preprocessor"]
random_forest = model.named_steps["model"]


# ============================================================
# 3. NOMS DES FEATURES APRÈS PREPROCESSING
# ============================================================

feature_names = preprocessor.get_feature_names_out()


# ============================================================
# 4. IMPORTANCE DES FEATURES
# ============================================================

importances = random_forest.feature_importances_


importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importances
})


importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)


# ============================================================
# 5. AFFICHAGE
# ============================================================

print("\nIMPORTANCE DES FEATURES")
print("-" * 70)

print(
    importance_df.to_string(
        index=False
    )
)


# ============================================================
# 6. TOP 15
# ============================================================

top_features = importance_df.head(15)


print("\nTOP 15 FEATURES")
print("-" * 70)

print(
    top_features.to_string(
        index=False
    )
)


# ============================================================
# 7. SAUVEGARDE
# ============================================================

importance_df.to_csv(
    "final_feature_importance.csv",
    index=False
)


print("\nFICHIER SAUVEGARDÉ")
print("-" * 70)

print("final_feature_importance.csv")


# ============================================================
# 8. GRAPHIQUE TOP 15
# ============================================================

plot_df = top_features.sort_values(
    by="Importance"
)


plt.figure(figsize=(10, 7))

plt.barh(
    plot_df["Feature"],
    plot_df["Importance"]
)

plt.xlabel("Importance")
plt.ylabel("Feature")
plt.title(
    "Top 15 — Importance des variables"
)

plt.tight_layout()

plt.savefig(
    "final_feature_importance.png",
    dpi=300
)

plt.show()


# ============================================================
# 9. INFORMATION SUR LE MODÈLE
# ============================================================

print("\nPARAMÈTRES DU RANDOM FOREST")
print("-" * 70)

print(
    random_forest.get_params()
)


# ============================================================
# 10. RÉSUMÉ FINAL
# ============================================================

print("\n" + "=" * 70)
print("RÉSUMÉ DU MODÈLE FINAL")
print("=" * 70)

print("\nAlgorithme : Random Forest")

print(
    "Nombre d'arbres :",
    random_forest.n_estimators
)

print(
    "Profondeur maximale :",
    random_forest.max_depth
)

print(
    "Nombre de features après preprocessing :",
    len(feature_names)
)

print(
    "\nNombre de variables originales : 13"
)

print(
    "Nombre de features après One-Hot Encoding :",
    len(feature_names)
)


print("\nFichiers générés :")
print(" - final_feature_importance.csv")
print(" - final_feature_importance.png")


print("\n" + "=" * 70)
print("ÉTAPE 15 — TERMINÉE")
print("=" * 70)