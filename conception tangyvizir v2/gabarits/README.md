# Gabarits DOCX existants

Préparation documentaire du 17 décembre 2026.

Ce dossier conserve les six gabarits TangyVizir **v1.0** du pack source, ainsi que leurs deux fichiers de génération. Les fichiers importés sont recopiés octet pour octet. Ils constituent des matériaux de conception pour le dossier `conception tangyvizir v2` ; ils n'ont pas encore été adaptés à la nouvelle proposition.

## Fichiers disponibles

| Fichier | Instrument | Langue |
| --- | --- | --- |
| `TangyVizir_Gabarit_EGRA_AR.docx` | Lecture EGRA | Arabe |
| `TangyVizir_Gabarit_EGRA_FR.docx` | Lecture EGRA | Français |
| `TangyVizir_Gabarit_EGRA_EN.docx` | Lecture EGRA | Anglais |
| `TangyVizir_Gabarit_EGMA_AR.docx` | Mathématiques EGMA | Arabe |
| `TangyVizir_Gabarit_EGMA_FR.docx` | Mathématiques EGMA | Français |
| `TangyVizir_Gabarit_EGMA_EN.docx` | Mathématiques EGMA | Anglais |

Les six documents proviennent de `TangyVizir_Pack_Agent/01_gabarits/` dans `TangyVizir_Pack_Agent.zip`.

## Ce que les modèles représentent déjà

Les clés entre crochets sont communes aux trois langues. Elles identifient les métadonnées, le consentement, l'identification, les tâches, les questions complémentaires et la fin de l'instrument.

Les tâches disposent notamment de champs pour les consignes, les exemples, les stimuli, les réponses attendues, la durée, les règles d'arrêt et les colonnes des grilles. Les tableaux de questions comportent un code, un libellé, un type, des réponses codées et une condition d'affichage. Les choix uniques et multiples sont déjà prévus : un test accompagné de questions complémentaires entre donc dans leur périmètre initial.

## Précautions pour la nouvelle conception

Les valeurs préremplies, notamment les durées, les seuils d'arrêt, les tâches à inclure et les codes de réponse, sont des **propositions du modèle**. Elles ne doivent jamais remplacer une règle ou un code du document source. Une information absente ou ambiguë doit être identifiée explicitement.

La nouvelle proposition devra préciser la conservation intégrale des contenus, leur provenance, les règles complexes, les sections mixtes, les observations autonomes et les langues par bloc. Les instructions papier, les notes et les compteurs présents dans une source devront recevoir une destination traçable ; leur traitement ne peut pas résulter d'une suppression automatique fondée sur les anciennes consignes du gabarit.

La présence d'un champ dans le DOCX ne prouve pas que le générateur existant l'utilise, ni qu'un formulaire résultant s'exécute correctement dans Tangerine. La correspondance entre données, composants et comportement doit être vérifiée séparément.

## Générateur des modèles

| Fichier | Rôle observé |
| --- | --- |
| `generateur/gen.js` | Construit les six DOCX avec la bibliothèque JavaScript `docx` et écrit les fichiers dans un répertoire de sortie. |
| `generateur/i18n.js` | Fournit les textes et traductions utilisés pour les versions arabe, française et anglaise. |

Ces fichiers sont des sources historiques conservées à l'identique. Ils ont été lus, sans être exécutés lors de cette préparation.

## Outils de preuve de concept associés

Les cinq scripts du dossier voisin `../outils_poc/` proviennent de `TangyVizir_Pack_Agent/02_outils_poc/`.

| Fichier | Utilité et limite principale |
| --- | --- |
| `tvz_extract.py` | Extrait les clés des gabarits v1.0 en parcourant les blocs principaux. Ce prototype n'est pas un extracteur exhaustif de tout DOCX brut. |
| `dump.py` | Affiche les paragraphes et tableaux principaux dans leur ordre. Les textes affichés sont abrégés ; cette sortie ne constitue pas une copie intégrale. |
| `summary.py` | Résume les dimensions des tableaux, les paragraphes, les médias et certains marqueurs RTL. Il produit un inventaire technique partiel. |
| `compare.py` | Compare une grille normalisée particulière et un HTML sur les codes de champs, les libellés et les textes des options. Il ne valide pas l'exécution ni l'ensemble des règles du formulaire. |
| `fill_test.py` | Remplit un gabarit avec des données d'un test arabe pour une expérience historique. Il contient un chemin de corpus fixé dans le code et dépend d'un DOCX source absent du présent dossier. |

Aucun de ces scripts n'a été exécuté pour cette préparation. Les résultats d'expériences cités dans les documents historiques restent des résultats antérieurs ; ils ne valent pas validation de la nouvelle chaîne.
