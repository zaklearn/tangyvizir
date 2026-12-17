# Plan de conception TangyVizir V2

Adaptation de l’existant par les API IA

Version documentaire 1.0, 17 décembre 2026
Statut : proposition de conception à valider

La cible est de conserver TangyVizir comme outil de travail et de lui ajouter un moteur commun capable de traiter un document complet, y compris lorsqu’il mélange tests EGRA, tests EGMA, questionnaires et observations.

Les deux chaînes actuelles, EGRA/EGMA et questionnaires/observations, utiliseront progressivement ce même moteur. Le document présente les connexions, les éléments à conserver ou adapter, les développements nécessaires et l’ordre de réalisation.

## 1. Schéma des connexions

```mermaid
flowchart TD
    S["Document DOCX original"] --> UI["TangyVizir — interface adaptée"]
    UI --> E["Extraction complète et inventaire"]
    E --> A["Pilotage de l’analyse"]
    A <-->|"Contenus et annotations"| IA["API IA"]
    A --> M["Description structurée commune"]
    M --> V{"Contenu et règles vérifiés ?"}
    V -->|"Écart ou ambiguïté"| R["Révision dans TangyVizir"]
    R --> M
    V -->|"Oui"| G["Génération et contrôles techniques"]
    REF["Références GitHub versionnées"] -.-> A
    REF -.-> G
    G --> D["Gabarit DOCX et prompt MD"]
    G --> H["HTML TangyForm et ressources"]
    H --> T["Import manuel et recette dans Tangerine"]
```

Le schéma décrit l’architecture proposée. Les contrôles de fidélité confrontent la description au DOCX original et à son rendu visuel. Une ambiguïté conserve le dossier à l’état « à clarifier » et n’entraîne aucune suppression du contenu.

### Rôle de chaque acteur

| Acteur | Responsabilité |
| --- | --- |
| TangyVizir | Organiser la lecture, les appels IA, la révision, la génération et les contrôles. |
| API IA | Comprendre les sections, identifier les questions et interpréter les règles avec leur provenance. |
| Claude Code | Développer et maintenir le moteur, les composants et les tests dans le dépôt. |
| GitHub | Conserver le code, les références, les gabarits et les dossiers d’instruments versionnés. |
| Utilisateur | Résoudre les ambiguïtés de la source et valider les adaptations nécessaires. |
| Tangerine | Exécuter le formulaire et permettre la vérification des réponses enregistrées. |

## 2. Ce que l’on conserve, adapte ou développe

Les constats sur l’existant sont établis sur le commit [be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a](https://github.com/zaklearn/tangyvizir/commit/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a). Les actions de la dernière colonne sont des propositions à développer.

| Bloc | Ce qui existe | Travail à prévoir |
| --- | --- | --- |
| Interface | Deux applications Streamlit : [application EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/app.py) et [application QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/app.py). | Conserver et adapter les fonctions utiles de dépôt, configuration et téléchargement. Ajouter la révision et les états de traitement. |
| Lecture DOCX | Des extracteurs qui séparent actuellement les paragraphes et les tableaux : [extracteur EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/extractor.py) et [extracteur QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/extractor.py). | Refondre la lecture pour conserver l’ordre, les tableaux imbriqués, les ressources et les correspondances avec la source. |
| Appels IA | Des analyseurs Claude et Gemini. L’[analyseur Claude QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/claude_questionnaire_analyzer_v2.py) limite le contenu transmis. | Adapter les connecteurs et développer le traitement complet par blocs, la reprise des erreurs et la vérification des réponses. |
| Description de l’instrument | Des structures JSON utilisées par les générateurs actuels, notamment dans l’[analyseur hybride QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/questionnaire_analyzer_hybrid.py). | Développer un modèle commun couvrant questions, observations, grilles, passages, consignes et règles dans un même document. |
| Gabarits DOCX | Six gabarits EGRA/EGMA en AR, FR et EN dans le paquet fourni, répertoire 01_gabarits. | Adapter les gabarits aux documents mixtes et aux observations, avec provenance et gestion des informations non spécifiées. |
| Génération HTML | Des générateurs existants. Le [générateur QOBS](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_qobs/questionnaire_generator.py) renumérote les options. Le [générateur EGRA/EGMA](https://github.com/zaklearn/tangyvizir/blob/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a/datavizir_tangy_egraegma/generator_unified.py) assemble ses propres tâches. | Réutiliser les éléments vérifiés et développer un assemblage commun conservant textes, codes et règles. |
| Référentiel technique | Le [code officiel tangy-form v4.48.2](https://github.com/Tangerine-Community/tangy-form/tree/v4.48.2) et le [code Tangerine v3.32.1](https://github.com/Tangerine-Community/Tangerine/tree/v3.32.1). | Construire un catalogue vérifié : attributs, types de réponses, exemples, limites et tests, pour les versions retenues. |
| Contrôles et traçabilité | Des vérifications HTML limitées dans les générateurs actuels. | Développer les contrôles de fidélité, de logique et de fonctionnement, avec identification des versions utilisées. |

Organisation proposée : ajouter dans le dépôt un module commun, par exemple `tangy_core/`. Les interfaces existantes appelleront ses fonctions. Ce nom désigne un module à développer.

## 3. Les six fonctions du nouveau moteur

### 3.1. Lire intégralement le document

Entrée : DOCX original. Sortie : inventaire ordonné des contenus.

- Lire les paragraphes et les tableaux dans leur ordre.
- Prendre en compte les contenus imbriqués et les ressources.
- Attribuer un identifiant à chaque bloc.
- Conserver le texte exact et son emplacement.
- Confronter l’extraction au rendu visuel du DOCX.

Contrôle attendu : chaque élément du document original est retrouvé, y compris ceux qui ne sont pas des questions.

### 3.2. Faire analyser les contenus par l’API IA

Entrée : inventaire et contenus accessibles par blocs. Sortie : annotations sur leur rôle et leurs relations.

L’IA identifie les sections et leur ordre ; les consignes, questions, exemples et réponses attendues ; les types de saisie ; les conditions, durées et règles d’arrêt ; ainsi que les informations ambiguës ou absentes.

Le type général « EGRA », « EGMA » ou « observation » ne filtre aucun contenu. Le traitement par blocs conserve les relations entre sections et ne justifie aucune coupure silencieuse. Les textes et codes sont recopiés depuis les contenus conservés par le programme.

### 3.3. Construire la description commune

La description commune relie l’analyse et toutes les sorties.

| Groupe d’informations | Contenu |
| --- | --- |
| Identification | Instrument, version, langues, sections, identifiants techniques stables. |
| Contenu | Textes exacts, codes source, options, stimuli, illustrations et consignes. |
| Comportement | Choix unique ou multiple, contraintes, conditions, chronométrage et notation. |
| Provenance | Correspondance avec les blocs du document original. |
| Révision | Ambiguïtés, corrections proposées et décisions validées. |

Le DOCX, le MD et le HTML sont produits depuis cette même description. Une correction doit y être réintégrée avant de régénérer les fichiers. Une valeur absente reste non spécifiée : les paramètres proposés dans un gabarit ne remplacent pas le protocole source.

### 3.4. Réviser dans TangyVizir

Ajouter une vue permettant de consulter le passage source, son interprétation, le composant prévu, les règles associées et les éléments à clarifier.

Les corrections techniques peuvent être traitées par le moteur. Une décision concernant le protocole, par exemple une durée non précisée, reste explicitement soumise à l’utilisateur. Le dossier demeure consultable ; sa déclaration de conformité attend la résolution des points critiques.

### 3.5. Générer les livrables

| Livrable | Usage |
| --- | --- |
| Gabarit DOCX | Lecture et révision de l’instrument normalisé. |
| Prompt MD | Transmission complète à Claude Code ou à un autre agent. |
| HTML TangyForm | Import dans Tangerine. |
| Ressources nécessaires | Images, sons ou listes externes utilisés par le formulaire. |
| Bilan des contrôles | Résultats affichés dans TangyVizir et conservés avec la version traitée. |

### 3.6. Vérifier les trois correspondances

| Vérification | Question à résoudre |
| --- | --- |
| Source vers description | Tout le contenu et toutes les règles ont-ils été conservés correctement ? |
| Description vers HTML | Les composants, codes et conditions traduisent-ils correctement cette description ? |
| HTML vers Tangerine | Les parcours fonctionnent-ils et les réponses enregistrées puis exportées sont-elles correctes ? |

Le catalogue technique sera établi à partir de tangy-form v4.48.2 et du fonctionnement de Tangerine v3.32.1. La version réellement exécutée sera relevée lors de la recette : le [client de Tangerine v3.32.1](https://github.com/Tangerine-Community/Tangerine/blob/v3.32.1/client/package.json) déclare une dépendance `^4.48.2`, ce qui ne constitue pas un verrouillage sur cette seule version.

## 4. Ordre de développement recommandé

L’ordre de construction diffère de l’ordre d’utilisation : on vérifie d’abord le générateur avec une description connue, puis on branche l’IA. Les contrôles sont développés dès les premières phases.

| Phase | Travaux | Résultat permettant de poursuivre |
| --- | --- | --- |
| P0 Définir le contrat | Modèle commun, gabarit enrichi, règles de conservation, références techniques et petit corpus validé. | Une description complète d’instrument peut être préparée et contrôlée sans ambiguïté de format. |
| P1 Construire la génération | Description validée vers HTML, DOCX et MD ; identifiants stables ; conservation des codes ; contrôles techniques. | Les fichiers produits correspondent à une description préparée manuellement et le HTML passe une première recette Tangerine. |
| P2 Brancher lecture et IA | Extraction complète, traitement par blocs, annotations, correspondances source et détection des ambiguïtés. | Le DOCX brut produit une description conforme au résultat attendu sur le corpus. |
| P3 Intégrer dans l’interface | Révision, correction, suivi des étapes, reprise des traitements et téléchargement des livrables. | Le parcours complet fonctionne depuis TangyVizir. |
| P4 Valider sur le terrain cible | Documents longs, arabe, français, anglais, EGRA, véritable EGMA, observations et documents mixtes. | Fidélité vérifiée, scénarios réussis et données exportées conformes. |

Un véritable instrument EGMA doit compléter le corpus si aucun exemplaire exploitable n’est disponible. Les gabarits EGMA vides ne constituent pas une preuve de recette EGMA.

## 5. Parcours visible pour l’utilisateur

| État dans TangyVizir | Signification |
| --- | --- |
| Importé | Original conservé et identifié. |
| Analysé | Contenus inventoriés et description produite. |
| À clarifier | Une ou plusieurs décisions restent nécessaires. |
| Prêt pour recette | Contrôles de fidélité et contrôles techniques réussis ; fichiers disponibles. |
| Validé dans Tangerine | Fonctionnement et données enregistrées vérifiés après import. |

Le premier chantier est P0 : définir le modèle commun, le gabarit enrichi et les critères de contrôle. Ils serviront de contrat unique aux interfaces existantes, aux API IA et au générateur HTML.

## 6. Sources et documents de travail

### 6.1. Code existant vérifié

Référence de lecture : dépôt [zaklearn/tangyvizir](https://github.com/zaklearn/tangyvizir), commit be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a. Les liens de la section 2 pointent vers cette version précise.

Les fichiers examinés couvrent les deux applications, les deux extracteurs, les analyseurs Claude et Gemini, l’orchestrateur QOBS, les deux générateurs et les modèles HTML. Le détail des chemins et des empreintes figure dans `06_Sources_Provenance.md`.

### 6.2. Sources officielles des composants et de l’éditeur

- [Composants tangy-form, tag v4.48.2](https://github.com/Tangerine-Community/tangy-form/tree/v4.48.2) : référence des balises et comportements.
- [Helpers des conditions, tag v4.48.2](https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form-item-callback-helpers.js) : lecture des réponses et fonctions de règles.
- [Logique des sections, tag v4.48.2](https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form-item.js) : validation, navigation et traitement des conditions.
- [Service de formulaires de l’éditeur, tag v3.32.1](https://github.com/Tangerine-Community/Tangerine/blob/v3.32.1/editor/src/app/groups/services/tangerine-forms.service.ts) : création et stockage des formulaires.
- [Dépendances du client, tag v3.32.1](https://github.com/Tangerine-Community/Tangerine/blob/v3.32.1/client/package.json) : version déclarée de tangy-form.

Le document `03_Referentiel_Technique_TangyForm.md` consolide les éléments utiles au périmètre de conception. Il distingue les comportements vérifiés dans le code et les scénarios restant à exécuter.

### 6.3. Paquet documentaire fourni

Source : `TangyVizir_Pack_Agent.zip`.

- `01_gabarits/` : six gabarits DOCX et deux scripts de génération.
- `02_outils_poc/` : cinq scripts de preuve de concept.
- `05_existant/docs_historiques/` : sept documents historiques.
- `00_REFERENTIEL_TANGYVIZIR.md` : référentiel de contexte antérieur, conservé avec son intitulé historique.

Les gabarits et archives documentaires sont conservés sans modification. Leur présence dans le dossier ne vaut pas validation de toutes leurs instructions. Les références techniques actuelles reposent sur le code officiel aux versions indiquées.

### 6.4. Documentation de conception associée

- `02_Cartographie_Existant.md` : correspondance entre le point 2, les fichiers existants et les développements proposés.
- `03_Referentiel_Technique_TangyForm.md` : référence technique ciblée des composants.
- `04_Specification_Modele_Commun.md` : description du contrat partagé par l’analyse et les générateurs.
- `05_Plan_Developpement_Recette.md` : phases, critères de passage et contrôles.
- `06_Sources_Provenance.md` : sources, versions, chemins et empreintes.
- `07_Inventaire_A_Valider.md` : liste exacte du dossier proposé pour publication.

Les développements présentés dans ce plan restent à réaliser. Le dossier documente la conception et ses références ; il ne constitue pas un bilan de déploiement ou de tests sur le VPS.

