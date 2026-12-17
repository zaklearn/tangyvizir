# Plan de développement et de recette

**Date :** 17/12/2026  
**Statut :** proposition pour revue — travaux et contrôles à réaliser, non implémentés.  
**Objectif :** adapter TangyVizir pour produire des formulaires fidèles aux sources et vérifiés dans Tangerine.

## Principe de progression

Le contrat documentaire et les résultats attendus précèdent la génération automatique. Le générateur est ensuite vérifié sur des spécifications validées manuellement, avant d’être alimenté par l’extraction et les API IA. Cet ordre permet d’identifier séparément une erreur de lecture, d’interprétation ou de génération.

Les deux chaînes existantes, EGRA/EGMA et questionnaires/observations, doivent progressivement utiliser le même modèle et le même moteur. Les entrées d’interface et les intégrations API utiles peuvent être conservées et adaptées. Ce plan ne suppose ni changement de technologie d’interface ni ajout d’un autre format d’import.

## P0 Définir le contrat et les attendus

Consolider le modèle commun, le gabarit DOCX, la structure du prompt MD, les états de clarification et le catalogue des composants. Pour chaque comportement utilisé, documenter les attributs, valeurs de réponse, règles et limites de la version de référence.

Constituer un premier corpus avec les sources déjà partagées : test français, test arabe, observation, questionnaire long et instrument comportant plusieurs types d’éléments. Comparer les originaux et leurs rendus ; préparer manuellement des spécifications et résultats attendus pour des cas représentatifs. Les anciens HTML apportent des exemples, mais leurs anomalies connues doivent être corrigées avant de les utiliser comme référence.

Si aucun corpus EGMA exploitable n’est disponible, demander des sources et un protocole de correction. La couverture EGMA reste alors explicitement non évaluée.

**Critère de passage :** contrat relu, cas de référence approuvés, contenu attendu inventorié et décisions nécessaires identifiées. Une section parent, une consigne et une question sont comptées selon leur rôle réel.

## P1 Générer depuis des spécifications validées

Développer un moteur commun qui traduit le modèle en composants documentés, avec des identifiants uniques et une table de correspondance conservant les codes source. Prévoir les textes, grilles, réponses simples et multiples, conditions, chronométrage, notation et ressources nécessaires au corpus validé.

Contrôler la structure du modèle, les composants et attributs autorisés, les dépendances entre éléments, les codes des options et les fichiers référencés. Comparer le contenu généré au modèle. Les transformations de texte nécessaires au HTML doivent préserver le contenu affiché et les données attendues.

**Critère de passage :** les cas préparés en P0 produisent les structures et comportements attendus dans le banc d’essai. Les limites techniques sont rapportées ; elles ne provoquent aucune suppression de contenu. La validation complète dans Tangerine reste à effectuer en P4.

## P2 Brancher l’extraction et les API IA

Adapter l’extraction pour respecter l’ordre documentaire, parcourir les structures imbriquées et conserver les ressources. Vérifier ses résultats contre le document rendu. Associer chaque bloc à un repère stable avant l’analyse IA.

Faire produire à l’IA une interprétation conforme au contrat, en réutilisant les textes et codes extraits. Pour les documents longs, traiter des blocs identifiés puis réconcilier sections, références et règles globales. Une sortie tronquée, un bloc manquant ou une dépendance non résolue doit être détecté et rester visible.

L’assemblage et les contrôles doivent distinguer contenu conservé, interprétation établie et décision encore nécessaire. Une nouvelle tentative IA ne remplace pas une information absente par une supposition.

**Critère de passage :** comparaison satisfaisante avec les spécifications manuelles, couverture documentaire vérifiée et ambiguïtés explicites, sans filtre silencieux sur les réponses ou les consignes.

## P3 Adapter la revue et les exports

Relier les parcours existants au moteur commun. Présenter la structure de l’instrument, les correspondances avec la source et les points à clarifier. Toute correction acceptée modifie le modèle de référence et invalide les sorties devenues obsolètes.

Produire ensemble le gabarit DOCX, le prompt MD, le HTML et les ressources requises. Un manifeste identifie source, révision, versions techniques, configuration de génération et résultats des contrôles. Le contrôle visuel du DOCX vérifie notamment la lisibilité de l’arabe, l’ordre des éléments et l’absence de texte tronqué.

**Critère de passage :** livrables cohérents issus de la même révision, téléchargement vérifié et état de validation clairement présenté. Une prévisualisation consultable ne doit pas être confondue avec une recette réussie.

## P4 Vérifier dans Tangerine

Préparer un environnement de recette basé sur [Tangerine v3.32.1](https://github.com/Tangerine-Community/Tangerine/tree/v3.32.1), avec [tangy-form v4.48.2](https://github.com/Tangerine-Community/tangy-form/tree/v4.48.2) comme référence des composants. Relever la version réellement chargée et les éventuels écarts. Les opérations décrites ici restent des travaux futurs ; aucun déploiement n’est effectué par cette préparation documentaire.

Importer les formulaires selon le parcours manuel prévu. Vérifier affichage, navigation, conditions, consentement, minuteries, arrêts, validation, sauvegarde, reprise et données exportées selon les fonctions présentes. Tester aussi le chargement des ressources dans l’environnement cible.

| Risque déjà rencontré dans le corpus | Vérification de non-régression |
|---|---|
| Contenu imbriqué ou questionnaire long incomplet | Confrontation au DOCX et au rendu ; couverture par rôle, sans assimiler chaque ligne à une question. |
| Codes remplacés ou réponses supprimées | Comparaison des couples code–libellé et des valeurs enregistrées. |
| Conditions visant un nom inexistant | Résolution de toutes les références et essais des branches concernées. |
| Choix multiples ou bornes mal appliqués | Sélections simples et combinées ; contrôle des limites exactes et maximales prévues. |
| Durée, arrêt ou accès à la compréhension incorrects | Scénarios établis à partir du protocole, sans compléter ses ambiguïtés arbitrairement. |
| Texte arabe altéré ou ressource manquante | Lecture visuelle, vérification des stimuli et contrôle du chargement effectif. |

**Critère de livraison :** tous les blocs source pris en compte, aucune omission non résolue, aucune référence invalide, aucun point critique ouvert et tous les scénarios convenus réussis. Le rapport final indique le corpus testé, les versions exécutées et les limites restantes. Ces résultats établissent un niveau de confiance mesuré sur le périmètre testé ; ils ne démontrent pas l’absence absolue de toute erreur possible.
