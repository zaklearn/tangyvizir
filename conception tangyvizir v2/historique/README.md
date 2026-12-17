# Documents historiques

Préparation documentaire du 17 décembre 2026.

Ce dossier conserve huit documents du pack source, recopiés octet pour octet. Ils décrivent des états antérieurs, des propositions et des exemples. Ils servent à comprendre le projet et ses choix passés ; ils ne constituent pas, à eux seuls, une autorité technique pour produire un nouveau formulaire.

## Origine et statut

| Fichier | Origine dans le ZIP | Usage documentaire |
| --- | --- | --- |
| `00_REFERENTIEL_TANGYVIZIR_SOURCE.md` | `TangyVizir_Pack_Agent/00_REFERENTIEL_TANGYVIZIR.md` | Référentiel source conservé avec son titre et son contenu d'origine. |
| `ARCHITECTURE.md` | `TangyVizir_Pack_Agent/05_existant/docs_historiques/` | Description historique de l'architecture et des modules. |
| `Conception_et_mod_lisation_de_l_application_tangy_-_word.md` | Même dossier historique | Notes antérieures sur l'analyse et la génération. |
| `QUESTIONNAIRE_GENERATOR_DOCUMENTATION.md` | Même dossier historique | Documentation historique du générateur de questionnaires et observations. |
| `README_QUESTIONNAIRES.md` | Même dossier historique | Présentation et exemples d'utilisation de la lignée questionnaires. |
| `tangy-form-egra-dictionary.md` | Même dossier historique | Dictionnaire EGRA à confronter aux composants officiels. |
| `tangy-form-egma-dictionary.md` | Même dossier historique | Dictionnaire EGMA à confronter aux composants officiels. |
| `dictionnaire_tangy_form.xlsx` | Même dossier historique | Inventaire tabulaire historique à vérifier avant utilisation. |

Seul le nom de destination du référentiel source reçoit le suffixe `_SOURCE`. Son contenu n'a pas été réécrit.

## Relation avec le dossier demandé

Le titre interne du référentiel source porte la mention **TangyVizir v3**. Le dossier demandé pour la présente préparation porte le nom **conception tangyvizir v2**. Ces deux dénominations désignent des contextes documentaires différents : conserver l'archive ne renomme pas son architecture et ne transforme pas toutes ses propositions en décisions pour la nouvelle conception.

Les dates, modèles d'IA, dépendances, étapes proposées et résultats d'expériences contenus dans ces documents doivent être lus dans leur contexte d'origine. Aucune validation récente de ces affirmations n'est déduite de leur simple copie.

## Références à utiliser pour la suite

Pour le contenu d'un instrument, le document source et les clarifications validées doivent déterminer les textes, les codes et les règles à conserver.

Pour les composants et leur comportement, la documentation consolidée devra être confrontée au code officiel de [tangy-form au tag v4.48.2](https://github.com/Tangerine-Community/tangy-form/tree/v4.48.2) et de [Tangerine au tag v3.32.1](https://github.com/Tangerine-Community/Tangerine/tree/v3.32.1), puis à l'environnement réellement visé. Une description historique ou un exemple HTML existant ne suffit pas à démontrer une compatibilité.

Des incohérences de composants et de propriétés ont été relevées dans l'analyse antérieure. Par exemple, le dictionnaire EGRA cite `tangy-timer` : cette mention historique ne suffit pas à établir l'existence d'un composant utilisable dans la version cible. Chaque balise, attribut, règle d'arrêt et exemple conditionnel des dictionnaires devra être vérifié avant d'entrer dans le référentiel technique de la nouvelle chaîne.

## Périmètre de cette préparation

Les instruments de collecte, grilles remplies, HTML de comparaison et deux archives de logiciels du ZIP ne sont pas importés ici. Les documents et scripts sélectionnés ont été inspectés comme fichiers ; les commandes d'exemple et scripts importés n'ont pas été exécutés.
