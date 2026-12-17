# Cartographie de l’existant et des développements

Date : 17 décembre 2026
Statut : proposition documentaire, développements à réaliser
Périmètre : point 2 du plan de conception TangyVizir V2

## 1. Référence de lecture

Dépôt [zaklearn/tangyvizir](https://github.com/zaklearn/tangyvizir), commit [be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a](https://github.com/zaklearn/tangyvizir/commit/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a). Les constats ci-dessous concernent les fichiers consultés à cette version. Ils ne décrivent pas un déploiement vérifié sur le VPS.

La bibliothèque commune `tangy_core/` est une proposition. Elle regrouperait la lecture, le modèle, l’analyse, la génération, la validation et l’export afin que les deux interfaces ne maintiennent plus deux interprétations incompatibles d’un même instrument.

## 2. Interface et parcours utilisateur

**Existant :** [app.py EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/app.py) et [app.py QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/app.py).

**À conserver :** dépôt des fichiers, choix de configuration, consultation des résultats et téléchargement. L’usage initial peut rester dans l’environnement Streamlit existant.

**À adapter :** faire appeler le même moteur par les interfaces. Le classement EGRA/EGMA/questionnaire/observation devient une information descriptive, jamais une autorisation d’éliminer un bloc. Les langues sont décrites au niveau pertinent, y compris par bloc.

**À développer :** comparaison source/interprétation, édition contrôlée, liste des décisions à prendre, affichage des contrôles et des états. Une modification de la source, du modèle ou des paramètres invalide les résultats qui en dépendent ; l’identité d’un traitement ne repose pas uniquement sur un nom de fichier.

## 3. Extraction DOCX

**Existant :** [extractor.py EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/extractor.py) et [extractor.py QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/extractor.py).

Les fonctions parcourent séparément les paragraphes et les tableaux. Une lecture des cellules par `cell.text` ne constitue pas un parcours récursif de tous leurs contenus.

**À développer :** lecture ordonnée de la structure DOCX, tableaux imbriqués, fusion de cellules sans duplication artificielle, inventaire des objets et ressources, localisation de chaque contenu, conservation des caractères et contrôle du rendu. Les images, équations ou objets non interprétés restent identifiés et conservés.

**Critère de passage :** chaque bloc significatif du document original a une destination et une provenance explicites. Les répétitions de stimuli voulues par la source ne sont pas dédupliquées.

## 4. Analyse et connecteurs IA

**Existant :** [Claude EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/claude_analyzer_v2.py), [Gemini EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/gemini_analyzer_v2.py), [Claude QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/claude_questionnaire_analyzer_v2.py), [Gemini QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/gemini_questionnaire_analyzer_v2.py) et [orchestrateur QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/questionnaire_analyzer_hybrid.py).

Le contexte Claude QOBS est limité aux cinq premiers tableaux, à cinquante lignes par tableau et aux cent premiers paragraphes. La branche EGRA/EGMA peut demander d’extraire uniquement le type sélectionné. Ces comportements sont à remplacer pour préserver les documents longs et mixtes.

**À adapter :** configuration des fournisseurs et modèles, appels, parsing et gestion d’erreur.

**À développer :** plan global de lecture, accès au contenu par références, traitement progressif sans omission, réponse structurée, réconciliation entre sections, détection d’une sortie tronquée et reprise ciblée. L’IA annote les contenus ; le programme recopie les textes et codes conservés. Un repli incomplet ne doit jamais être déclaré fidèle.

Le suivi conserve le fournisseur, la version du modèle, la version des consignes et les informations de consommation disponibles. Aucun objectif chiffré de coût ou d’exactitude n’est annoncé avant mesure.

## 5. Modèle commun

**Existant :** structures JSON spécifiques aux analyseurs et générateurs.

**À développer :** schéma unique et extensible décrit dans [la spécification](04_Specification_Modele_Commun.md). Il contient blocs ordonnés, sources, textes, codes, types, langues, ressources, règles et décisions. Les codes métier et les identifiants techniques sont distincts ; une création d’identifiant technique ne réécrit pas la source.

**Critère de passage :** un même modèle validé permet de produire tous les livrables, avec une correspondance vérifiable entre chacun d’eux.

## 6. Gabarits et documents de transmission

**Existant :** six DOCX dans [gabarits](gabarits/README.md), générateur `gen.js`, dictionnaire `i18n.js`, prototypes dans `outils_poc/`.

**À conserver :** les versions fournies comme témoins documentaires inchangés.

**À adapter :** blocs répétables et mixtes, observation, provenance, langues par bloc, contraintes et états non spécifiés. Les propositions de durée ou de code de non-réponse présentes dans les modèles ne deviennent pas des règles du protocole par défaut.

**À développer :** production DOCX/MD depuis le modèle commun et réintégration contrôlée d’une correction. Le gabarit s’adapte aux tests ; titres, contenus et disposition des grilles sources ne sont pas forcés à entrer dans des tailles prédéfinies.

## 7. Génération HTML et référentiel

**Existant :** [generator_unified.py](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/generator_unified.py), [templates.py](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/templates.py), [questionnaire_generator.py](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/questionnaire_generator.py).

Le générateur QOBS énumère les options en 1…n. Le modèle HTML EGRA/EGMA comprend notamment une balise `tangy-checkbox-group` qui doit être confrontée au registre officiel.

**À réutiliser :** uniquement les fragments dont la correspondance au composant réel et au protocole est vérifiée.

**À développer :** assemblage à partir du modèle commun, codes préservés, identifiants stables, textes échappés correctement, traduction des règles structurées, gestion des ressources et état explicite pour un cas technique non couvert.

**Référence :** [référentiel technique ciblé](03_Referentiel_Technique_TangyForm.md), code officiel tangy-form v4.48.2 et éditeur Tangerine v3.32.1. Les dictionnaires historiques ne prévalent pas sur le comportement vérifié.

## 8. Contrôles et traçabilité

Les fonctions `validate_html` actuelles recherchent des éléments de structure ; elles ne prouvent pas la fidélité au DOCX ni le comportement complet dans Tangerine.

**À développer :** comparaison source/modèle, contrôle modèle/HTML, validation des références et types des conditions, intégrité des ressources, recettes des parcours et des données exportées. Les contrôles de contenu sont indépendants de la seule opinion du modèle IA.

Le dossier d’un traitement conserve les versions de la source, du schéma, du référentiel, du générateur et des résultats. Les décisions validées doivent être identifiables. Les points critiques empêchent uniquement de déclarer le résultat prêt ; ils ne justifient ni suppression ni invention.

## 9. Documentation existante déjà dans le dépôt

Les documents suivants restent à leur emplacement et sont indexés dans `06_Sources_Provenance.md` : README EGRA/EGMA, GUIDE_RAPIDE_CORRECTIFS, GUIDE_VISUEL_LIGNES, PLAN_CORRECTIFS_TECHNIQUE, INDEX, LISEZ_MOI, VERIFICATION, README QOBS et CHANGELOG QOBS. Leur présence ne constitue pas une preuve d’exécution de leurs procédures.

Les documents du ZIP sont réunis dans [historique](historique/README.md). La préparation de ce dossier n’altère aucun fichier applicatif existant.

