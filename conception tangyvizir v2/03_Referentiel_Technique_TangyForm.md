# Référentiel technique TangyForm pour TangyVizir v2

Date : 17 décembre 2026  
Statut : référence ciblée vérifiée dans le code officiel ; tests de conformité à construire.

## 1 Périmètre et versions

Ce document encadre la génération des instruments EGRA, EGMA, observations et questionnaires, y compris leurs assemblages. Il couvre les composants ci-dessous et leur intégration dans l’éditeur. Il ne constitue pas un audit exhaustif de TangyForm.

Références : **tangy-form v4.48.2** et **Tangerine v3.32.1**. Le client Tangerine déclare `^4.48.2` : ce choix autorise d’autres versions compatibles, sans prouver celle installée. Fixer la version utilisée pour les tests et relever celle du déploiement avant validation finale. Aucun essai sur le VPS n’est attesté ici. [S14]

Le contrat d’entrée doit fournir les textes, modalités, codes, durées, règles et ressources validés. Une ambiguïté reste conservée et signalée ; aucune valeur métier ne doit provenir d’une supposition du générateur.

## 2 Structure du formulaire

Le conteneur `tangy-form` porte les sections `tangy-form-item`. Chaque section conserve un contenu `template`, instancié à son ouverture. Donner un identifiant distinct à chaque section et un `name` distinct à chaque champ ; conserver la correspondance avec les codes sources. Des sections mixtes sont possibles, mais leur notation exige une règle explicite. [S01] [S02]

Structure minimale indicative, à intégrer aux modèles testés :

```html
<tangy-form id="instrument" title="Titre" linear-mode>
  <tangy-form-item id="section_01" title="Section">
    <template>
      <tangy-input name="identifiant" label="Identifiant"></tangy-input>
    </template>
  </tangy-form-item>
</tangy-form>
```

## 3 Composants du périmètre

Les attributs suivants sont une sélection opérationnelle. Les structures indiquées décrivent l’état natif, pas un format CSV garanti.

| Composant | Configuration utile | Valeur ou comportement |
|---|---|---|
| `tangy-form` [S01] | `id`, `title`, `linear-mode`, `hide-closed-items` | Réponse comprenant formulaire et sections. |
| `tangy-form-item` [S02] | `id`, `title`, `right-to-left`, `show-complete-button` | Collection `inputs` ; navigation et validation. |
| `tangy-input` [S04] | `name`, `label`, `type`, `required`, `min`, `max` | Chaîne, y compris pour une saisie numérique ; conversion explicite si calcul. |
| `tangy-radio-buttons` [S05] | `name`, `label`, `required`, `columns` ; enfants `option value` | Tableau d’états d’options ; une sélection. |
| `tangy-checkboxes` [S07] | `name`, `label`, `required` ; enfants `option value` | Tableau d’états d’options ; plusieurs sélections. |
| `tangy-checkbox` [S08] | `name`, `label`, `required` | `"on"` ou chaîne vide. |
| `tangy-box` [S09] | `name`, contenu HTML enfant | Affichage de consignes ; aucune réponse métier implicite. |
| `tangy-timed` [S10] | `name`, `duration`, `columns`, `auto-stop`, `capture-item-at`, `required` | États des items, dernier item tenté, chronométrage. |
| `tangy-untimed-grid` [S11] | `name`, `columns`, `auto-stop` | États des items ; aucun chronomètre natif. |
| `tangy-consent` [S12] | `name`, `prompt`, `required`, `confirm-no` | `"yes"`, `"no"` ou chaîne vide. |
| `tangy-location` [S13] | `name`, `location-src`, `show-levels`, `required` | Tableau de niveaux, identifiants et libellés. |

Les groupes radio et cases lisent les enfants `option` ; le code source va dans `value`, le libellé dans le contenu. L’état associe notamment `name` au code et `value` à `"on"` ou au vide. Une case exclusive se déclare par `mutually-exclusive` sur son option, uniquement si le protocole l’exige. [S05] [S06] [S07]

Les booléens doivent être émis selon la convention du composant : présence pour activation, absence pour désactivation. Ne pas produire `required="false"` pour désactiver l’obligation. Échapper correctement textes et attributs HTML sans altérer les libellés. [S04] [S19]

## 4 Conditions et données

Dans les hooks de section, `getValue('code')` cherche d’abord le champ courant, puis l’état enregistré. Il renvoie un scalaire pour les radios et un tableau de codes pour les cases. Un nom absent renvoie `''`, ce qui peut masquer une référence erronée. Les noms sont sensibles à la casse. La méthode homonyme du formulaire ne doit pas être confondue avec ce helper. [S01] [S03]

| Règle | Effet vérifié |
|---|---|
| `show-if` | Faux marque le champ `skipped` ; vrai retire ce statut. |
| `skip-if` | Vrai marque le champ `skipped`. |
| `valid-if` | Expression évaluée lors de la validation de section. |
| `on-open`, `on-change` | Hooks JavaScript ; contexte défini par la section. |

Un champ masqué ou sauté échappe à la validation de section. Plusieurs composants réinitialisent leur valeur lorsqu’ils deviennent sautés : tester le retour arrière et les changements de réponse. Ne pas combiner des conditions contradictoires. Dans `valid-if`, le dictionnaire `inputs` concerne les champs de la section ; les expressions intersections nécessitent une vérification spécifique. [S02] [S04] [S07]

Exemples de logique à adapter aux codes validés :

- Radio : `getValue('Q1') === '1'`.
- Option parmi plusieurs : `Array.isArray(getValue('Q6')) && getValue('Q6').includes('5')`.
- Exactement trois réponses : vérifier le tableau et `.length === 3`. « Au maximum trois » utilise une autre règle.

Conserver les codes de non-réponse, zéros et modalités particulières. Le consentement natif utilise `yes/no` : si la source impose `1/2`, définir et tester leur correspondance au lieu de modifier silencieusement les codes. La réponse structurée comporte des états et métadonnées ; vérifier séparément le rendu de l’export Tangerine. [S12] [S16] [S18] [S19]

## 5 Chronométrage arrêt et notation

`duration` est exprimé en secondes ; son défaut est 60. `columns` vaut 4 par défaut. Le générateur doit inscrire les paramètres du protocole. Les stimuli sont des `option value="identifiant"` ordonnés ; leurs identifiants doivent être uniques même lorsque deux stimuli ont le même texte. [S10] [S11]

Pendant une grille, marquer un item signifie le déclarer incorrect ; `highlighted` repère le dernier tenté. `numberOfItemsAttempted(input)` utilise cette position, tandis que `numberOfCorrectItems(input)` soustrait les erreurs. Ces quantités ne sont pas interchangeables pour conditionner des questions de compréhension. [S03] [S10] [S17]

L’attribut réel est **`auto-stop`**, propriété JavaScript `autoStop`. Les deux grilles arrêtent lorsque les N premiers items sont tous marqués incorrects. Cela ne décrit pas toute règle d’erreurs consécutives. `auto-stop-mode` n’est pas implémenté dans les composants inspectés. Toute autre règle demande une logique explicitement définie et testée. [S10] [S11]

`tangy-timed.required` vérifie notamment la présence d’un dernier item tenté. En revanche, `tangy-untimed-grid.validate()` renvoie toujours vrai : sa complétude doit avoir un contrôle adapté. [S10] [S11]

Le seuil `incorrect-threshold` des sections suit un autre chemin, fondé sur des radios et la présence de `[correct]`. Une modalité portant `correct="false"` possède encore cet attribut. Ne pas activer ce mécanisme sans scénario vérifiant les modalités justes et fausses. Le calcul natif de score peut utiliser les codes numériques ; chaque formule métier doit donc être vérifiée indépendamment. [S02] [S03]

## 6 Affichage ressources et import

**Arabe.** `right-to-left` modifie la navigation de section ; il ne prouve pas le rendu correct de tous les textes. Prévoir la direction du contenu et contrôler chiffres, ponctuation, diacritiques et mélanges AR/FR/EN sur le support cible. [S02]

**Ressources.** `tangy-location` charge le JSON de `location-src`. Son défaut est `./assets/location-list.json`. Un champ obligatoire dont la liste n’est pas chargée bloque sa validation. Déclarer les ressources nécessaires et vérifier leurs chemins après import. Le HTML dépend également du moteur Tangerine et de ses composants. [S13]

**Refus.** Le consentement affiche `prompt` et déclenche un événement de refus. La section se valide avant de terminer ce parcours : d’autres champs obligatoires peuvent intervenir. Tester ce cas explicitement. [S02] [S12]

**Import manuel.** L’éditeur crée un nouvel identifiant, remplace celui de `tangy-form`, enregistre les métadonnées dans `forms.json` et le formulaire sous `assets/form-…/form.html`. Éviter les références figées à l’ancien identifiant. L’import manuel reste le mode prévu ; aucune injection par API n’est ajoutée. [S15]

## 7 Contrôles à construire avant qualification

1. Comparer sources, spécification et HTML : textes, ordre, stimuli, modalités, codes et règles ; toute omission doit être détectée.
2. Vérifier balises autorisées, attributs, identifiants uniques, références existantes, expressions syntaxiquement valides et ressources déclarées.
3. Tester chaque branche avec réponses admissibles, vides, refus, non-réponses, sélection multiple et corrections après retour arrière.
4. Vérifier durées, arrêts, dernier item tenté, comptages, formules et valeurs attendues après sauvegarde puis reprise.
5. Contrôler l’affichage AR/FR/EN et les consignes dans l’environnement cible.
6. Répéter les parcours critiques après import dans Tangerine et comparer les données exportées aux résultats attendus.

Ces contrôles constituent une condition de qualification à implémenter. Leur présence dans ce document n’atteste pas leur exécution ni l’absence universelle d’erreurs.

## Annexe Sources exactes

Les SHA ci-dessous identifient les blobs lus. Les réponses de récupération, incluant une tentative corrigée de chemin pour la classe de base, sont conservées dans le dossier de préparation, hors du paquet de conception.

| Source et fichier | SHA du blob |
|---|---|
| [S01] `tangy-form.js` | `3eed6b6c7ab1362a83c7e9632ec39120a444d4dc` |
| [S02] `tangy-form-item.js` | `2be18d2a01703405dcaf1f5fce9f35f88022c73a` |
| [S03] `tangy-form-item-callback-helpers.js` | `34e26c66c3c1dcfaca2dc2b65f64695175c4de55` |
| [S04] `input/tangy-input.js` | `bd7dc79c8af1a342fa73b570b9912e5a96583ca1` |
| [S05] `input/tangy-radio-buttons.js` | `d154c9be668381b2bed93183e87a3a2616f6827a` |
| [S06] `input/tangy-radio-button.js` | `4e9ad204ce7096c62601e80a9adf6137926ff18f` |
| [S07] `input/tangy-checkboxes.js` | `a162f86c26614829881a5b7382e74fa3cc1a764a` |
| [S08] `input/tangy-checkbox.js` | `3076ce6a585fe63f5feaee761c7d2e7c3ad44c4c` |
| [S09] `input/tangy-box.js` | `7576ca0b08f4ad47414e5130a4b75c3464b94ef1` |
| [S10] `input/tangy-timed.js` | `57060bce0da577abfe4efcb60937cbb5424cd9c3` |
| [S11] `input/tangy-untimed-grid.js` | `8f498327b8c4314b7c162e011e74df7c2abd921e` |
| [S12] `input/tangy-consent.js` | `4dcec250b5cd8098958b1af825a6a3ec34e538a3` |
| [S13] `input/tangy-location.js` | `40da76372d0921b7da1f1052a0e86b9cb6ae7422` |
| [S14] `client/package.json` | `c5c74a3b593d08f7466b26b52d950047d98ff114` |
| [S15] `editor/src/app/groups/services/tangerine-forms.service.ts` | `b7da83edb38aef10f6b16e4e56713e2cdc1bec10` |
| [S16] `tangy-input-base.js` | `c2f9cf8a41e383c464558259d70e59b2f4e4874e` |
| [S17] `input/tangy-toggle-button.js` | `dd80a2d2b7f4e3f1192e05c3bafa57020fb97a36` |
| [S18] `tangy-form-response-model.js` | `989e6d74a4ad283ffe595f4008716c67790953bb` |
| [S19] `util/html-element-props.js` | `13ddfa1d4a02b07bb3304786db717acd299f8881` |

[S01]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form.js
[S02]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form-item.js
[S03]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form-item-callback-helpers.js
[S04]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-input.js
[S05]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-radio-buttons.js
[S06]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-radio-button.js
[S07]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-checkboxes.js
[S08]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-checkbox.js
[S09]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-box.js
[S10]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-timed.js
[S11]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-untimed-grid.js
[S12]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-consent.js
[S13]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-location.js
[S14]: https://github.com/Tangerine-Community/Tangerine/blob/v3.32.1/client/package.json
[S15]: https://github.com/Tangerine-Community/Tangerine/blob/v3.32.1/editor/src/app/groups/services/tangerine-forms.service.ts
[S16]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-input-base.js
[S17]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/input/tangy-toggle-button.js
[S18]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/tangy-form-response-model.js
[S19]: https://github.com/Tangerine-Community/tangy-form/blob/v4.48.2/util/html-element-props.js

