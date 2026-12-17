# Conception TangyVizir V2

Dossier documentaire préparé le 17 décembre 2026 pour revue avant publication dans `zaklearn/tangyvizir`.

## Objet

Documenter l’adaptation de l’existant vers une chaîne DOCX → analyse par API IA → modèle commun → gabarit DOCX, prompt MD et HTML TangyForm, avec contrôles de fidélité et recette Tangerine.

V2 désigne le dossier de conception demandé. Les archives peuvent porter d’autres versions ; leurs intitulés et octets sont conservés. Les développements proposés ne sont pas présentés comme implémentés.

## Lecture conseillée

1. [Plan en Word](01_Plan_Conception_TangyVizir_V2.docx) ou [version Markdown](01_Plan_Conception_TangyVizir_V2.md).
2. [Cartographie de l’existant](02_Cartographie_Existant.md).
3. [Référentiel technique ciblé](03_Referentiel_Technique_TangyForm.md).
4. [Spécification du modèle commun](04_Specification_Modele_Commun.md).
5. [Plan de développement et recette](05_Plan_Developpement_Recette.md).
6. [Sources et provenance](06_Sources_Provenance.md).
7. [Inventaire proposé à validation](07_Inventaire_A_Valider.md).

## Pièces de référence

- [Gabarits](gabarits/README.md) : six DOCX fournis et leurs deux scripts de génération.
- `outils_poc/` : cinq prototypes fournis, conservés comme références.
- [Historique](historique/README.md) : référentiel de contexte et documentation antérieure, dont les limites sont indiquées.
- `schemas/` : diagramme Mermaid et illustration vectorielle de l’architecture proposée.
- `MANIFESTE_SHA256.txt` : empreintes des fichiers du dossier, hors manifeste lui-même.

Le code applicatif déjà présent dans le dépôt est référencé par chemins et liens au commit vérifié, sans copie parallèle dans ce dossier. La documentation correspondante est également indexée.

## Versions et publication

Référence TangyVizir : [be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a](https://github.com/zaklearn/tangyvizir/commit/be22bcd15ec1bb620462a1a90c7ab3cb0a95e35a).
Références techniques : tangy-form v4.48.2 et Tangerine v3.32.1. La version réellement chargée dans une installation reste à relever pendant la recette.

Dossier GitHub cible : `conception tangyvizir v2/`.
La publication de la liste exacte de fichiers attend la validation du propriétaire. Aucun développement ni déploiement applicatif n’est inclus dans ce dossier.

