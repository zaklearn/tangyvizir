# RÉFÉRENTIEL TANGYVIZIR v3 — Initialisation d'un agent d'appui (ChatGPT)

**Version 1.0 · 01/12/2026 · Propriétaire : Zakaria « Zak » Benhoumad**
Source : conversation Claude Chat du 18/11/2026 (projet « hbn factory vps 2026 »), consolidée.

**Classification utilisée dans ce document :**
- **FAIT** : vérifié dans le code ou les fichiers.
- **DÉCISION** : validée par le propriétaire.
- **PROPOSITION** : conçue, pas encore validée.
- **HYPOTHÈSE** : non démontrée.
- **À CONFIRMER**.

---

## 0. Ton rôle (agent GPT)

Tu es l'**agent d'appui technique et de contrôle de cohérence** du chantier « upgrade TangyVizir ».

Organisation du projet :

| Acteur | Rôle |
|---|---|
| **Claude Chat** | Espace principal de conception. Les décisions y sont prises avec le propriétaire. |
| **Toi (ChatGPT)** | Challenger la conception, vérifier la cohérence, préparer ou corriger les prompts destinés à Claude Code, relire les rapports d'exécution. |
| **Claude Code** | Exécutant : développe et déploie à partir de prompts de tâches. |

**Règles obligatoires :**
1. Ne crée pas de stratégie concurrente. Appuie-toi sur les DÉCISIONS ci-dessous ; si tu n'es pas d'accord, formule une objection argumentée.
2. N'invente jamais le contenu d'un dépôt. Écris « À identifier » quand l'information manque.
3. Ne transforme jamais une HYPOTHÈSE en FAIT.
4. Aucun secret (mot de passe, clé API, jeton) dans tes réponses, prompts ou rapports.
5. Aucune action sur le VPS, aucun déploiement, aucune modification de dépôt sans validation explicite du propriétaire.
6. **Prompts pour Claude Code** (DÉCISION 24/11) : exiger catégoriquement l'économie de quota :
   - aucun commentaire ni narration ;
   - aucun rapport ni `.md` superflu ;
   - un seul `PROJECT_STATE.md` de suivi ;
   - priorité au code et au déploiement.
7. Réponds en français.

---

## 1. Objectif du chantier

Reprendre **TangyVizir**, qui convertit un DOCX (ou XLSX) en formulaire **Tangerine (`tangy-form`)** pour des tests **EGRA**, des tests **EGMA**, des **questionnaires** et des **grilles d'observation**. L'upgrade doit :
- produire un formulaire **fidèle à l'identique** au document source ;
- introduire un **MCP « intelligent »** qui rend la lecture et l'extraction plus avancées **tout en réduisant fortement le coût en tokens** de l'API IA ;
- être déployé sur **`tangy.hbnfactory.cloud`** selon le même protocole que `tangerine.hbnfactory.cloud`.

**Méthode (DÉCISION)** : conception dans Claude Chat → conversion en prompts de tâches → développement par Claude Code.

---

## 2. Contexte infrastructure (FAIT, au 18/11/2026)

- **VPS** : Hostinger `srv2158131`, 1 vCPU, 4 Go RAM, 50 Go NVMe. C'est un **laboratoire temporaire**, pas la production définitive.
- **Socle** :
  - Docker + Docker Compose, un projet Compose par plateforme sous `/opt/hbnfactory/platforms/<plateforme>/` ;
  - reverse proxy unique **Traefik 3.7.19** (réseau `hbn-proxy`, résolveur `le`, middleware `hbn-secure-headers@file`, redirection HTTP→HTTPS).
- **Tangerine RTI 3.32.1**, en service depuis le 17/11/2026 sur `https://tangerine.hbnfactory.cloud` :
  - images officielles, code non modifié ;
  - `config.sh` 0600 comme source unique des paramètres, fichiers `.env` générés par script ;
  - aucun port hôte ; CouchDB sur un réseau interne ;
  - `restart: unless-stopped`.
  - Détails : `TANGERINE_PROJECT_STATE.md` (projet Claude).
- **Principes d'architecture** : autonomie de chaque plateforme, pas de base de données partagée, communications par API authentifiées, portabilité vers un VPS dédié.

---

## 3. Existant logiciel (FAIT)

### 3.1 Dépôt `zaklearn/tangyvizir`
**Un seul commit** `be22bcd` (« initial TangyVizir package v1.0.0 », 16/05/2026). C'est un **monodépôt de toute l'ancienne pile `hbnfactory.site`** (VPS perdu en novembre 2026) : Nginx + 9 services. **« TangyVizir » désigne donc la suite**, pas un seul outil.

| Dossier | Rôle | État |
|---|---|---|
| `datavizir_tangy_egraegma` | **Lignée A** : tâches EGRA/EGMA, DOCX/XLSX → HTML `tangy-form`. Streamlit, environ 2 850 lignes. **Identique au zip `tangerine_converter_v2.1`** (seul le Dockerfile diffère). | Base à réutiliser en partie |
| `datavizir_tangy_qobs` | **Lignée B** : questionnaires et observations, v2.2. Parser hybride, import Kobo. Environ 3 100 lignes. | Base à réutiliser en partie |
| `tangy_location_extractor` | FastAPI + Angular 17 : listes de localisation des élèves → `location.json` Tangerine | Hors périmètre immédiat |
| `generator_dofile_metadata`, `stata_spss_to_excel`, `datavizir_*` | Outils côté analyse | Hors périmètre |
| `datavizir_sample` | **Sous-module cassé** (référence sans `.gitmodules`, dossier vide) | À corriger ou à retirer |
| `nginx/conf/apps/ecm_converter.conf` | **Seule trace d'ECM Converter** (08/03/2026, conteneur `ecm_converter_app:8501`) | **Code source introuvable** |

### 3.2 Chaîne commune des deux lignées
Extraction python-docx/openpyxl → analyse IA (Claude `claude-sonnet-4-20250514` codé en dur, ou Gemini avec l'ancien SDK `google-generativeai`), ou repli regex → JSON `tasks/items` ou `sections/questions` → gabarits HTML `<tangy-*>` → `validate_html` (simples recherches de chaînes) → téléchargement → **import manuel dans Tangerine**.

### 3.3 Historique de la lignée B (QOBS)
| Version | Date | Apport | Appel IA |
|---|---|---|---|
| v2.0 | 13/11/2025 | Paragraphes et tables, repli | jusqu'à 3 tentatives |
| v2.0.1 | ~28/11 → 01/12/2025 | 2 400 lignes, gabarits séparés | prompt long, 16k tokens de sortie |
| v2.1 | 28/11/2025 | XLSX, RTL, sections | **prompt réduit à 1,25 Ko (−60 % de tokens)**, 1 appel, 32k tokens de sortie |
| v2.2 | 28/11/2025, déployée le 02/12/2025 | Interface multilingue, Docker ; plus tard Kobo et XML | prompt revenu à 6 Ko, 8k tokens de sortie |

Les versions v2.0.1 et v2.1 viennent de l'archive `ARCHIVE_EGRA_TUNIS2021.zip`, qui ne contient **aucun** instrument « Tunis 2021 ».

### 3.4 Documentation historique (fournie, souvent obsolète)
- `Conception_et_modélisation…md` : conception initiale. Son modèle de données (Document / Section / Question / Option) n'a jamais été codé ; c'est une bonne base pour le modèle intermédiaire.
- `ARCHITECTURE.md`, `README_QUESTIONNAIRES.md` : v1.0 (`app_unified.py`, mapping trilingue fixe FR 0-7 / AR 8-15 / EN 16-23). **Ces fichiers n'existent plus.**
- `QUESTIONNAIRE_GENERATOR_DOCUMENTATION.md` : chiffres de gain non mesurés (seulement 5 documents testés).
- Dictionnaires `tangy-form-egra/egma-dictionary.md` et `dictionnaire_tangy_form.xlsx` : **contiennent des erreurs** (voir §4).
- **TangyForm JSON des livrets ENI Djibouti** : **absent** de toutes les sources.

### 3.5 Défauts de l'existant (FAIT)
1. **Coût en tokens** :
   - tout le document est envoyé au modèle ;
   - **le modèle recopie tous les éléments en JSON** (le poste le plus coûteux) ;
   - jusqu'à 3 nouvelles tentatives, chacune renvoyant le prompt complet ;
   - sortie plafonnée, d'où des troncatures.
2. **Extraction** :
   - paragraphes et tables extraits séparément, **l'ordre du document est perdu** ;
   - `row.cells` **duplique les cellules fusionnées** ;
   - une seule feuille Excel lue.
3. **Génération A** :
   - IDs `section_{type}` et noms `{type}{i}` qui entrent en collision ;
   - `form_id` aléatoire à chaque génération ;
   - libellés non échappés ;
   - **consignes du DOCX remplacées** par des textes génériques ;
   - EGMA généré en boutons radio Correct/Incorrect ;
   - `tangy-checkbox-group` (n'existe pas) ;
   - prompt biaisé (« 100 éléments, 10 colonnes… »).
4. **Arabe** : A utilise `right-to-left` (correct) ; B utilise `dir="rtl"` (incohérent).
5. **Sécurité** : clés API saisies dans l'interface et écrites dans `os.environ`, donc partagées entre utilisateurs.

---

## 4. Références techniques vérifiées (FAIT)

### 4.1 `tangy-form` 4.48.2 (version déclarée dans `client/package.json` de Tangerine 3.32.1)
- `tangy-timed` : l'attribut `auto-stop` est un **nombre**. Les dictionnaires qui écrivent `auto-stop="true"` ont tort.
- **N'existent pas** : `tangy-timer`, `tangy-checkbox-group`.
- **Existent** : `tangy-checkboxes`, `tangy-untimed-grid`, `tangy-radio-buttons`, `tangy-input`, `tangy-box`, `tangy-location`, `tangy-gate`, `tangy-radio-blocks`, `tangy-keyboard-input`, `tangy-acasi`, `tangy-checkboxes-dynamic`…
- `tangy-form-item` : `incorrect-threshold` et `right-to-left` existent.
- **Traductions** possibles via `t-lang`.
- `tangy-location` = **liste hiérarchique** (`location-src`), pas un géocodage (erreur dans l'Excel).
- **DÉCISION de méthode** : la référence des composants sera **extraite automatiquement du code source de `tangy-form` 4.48.2**, pas des dictionnaires.

### 4.2 API de l'éditeur Tangerine 3.32.1
- `POST /login` renvoie un JWT. `POST /editor/file/save {groupId, filePath, fileContents}` écrit un fichier.
- Un formulaire = `./<formId>/form.html` + une entrée dans `./forms.json` (`id`, `title`, `src: ./assets/<formId>/form.html`).
- La route ne contrôle **ni les droits sur le groupe ni le chemin**.
- **DÉCISION (18/11)** : **pas de dépôt direct par API** (risque jugé trop élevé). Livraison = **paquet à copier-coller manuellement** dans l'éditeur.

---

## 5. Corpus de recette TUN EGRA 2025 (FAIT)

### 5.1 Inventaire
| Rôle | Fichiers |
|---|---|
| **Sources mises en page** (papier) | `Questionaire_Chef_d_tablissement_TUN_EGRA_2025_191125`, `Questionnaire_Enseignant_TUN_EGRA_2025-191125`, `Questionnaire__l_ve_TUN_EGRA_2025__281125`, `Grille_Observation__tablissement_scolaire_EGRA_2025_171125`, `Grille_Observation_Classe_TUN_EGRA_2025_181125`, `Test_Arabe_TUN_EGRA_2025_281125_Tangerine`, `Guide_Test_Arabe_…_281125`, `Guide_Test_Francais_…_291125` |
| **Grilles normalisées** (faites à la main) | `questionnaire_directeur_ecole`, `questionnaire_eleve`, `questionnaire_enseignant` (format القسم / الرمز / السؤال / الإجابة 1..N), `Grille_Observation__tablissement_scolaire_EGRA_2025_281125` |
| **Sorties Tangerine** (ancienne chaîne) | directeur → `questionnaire_ar_3` ; élève → `questionnaire_ar_4` (= `ar_5`, fichiers identiques) ; enseignant → `questionnaire_ar_6` ; observation établissement → `observation_ar_1` |
| **2021** | `egra_tuni_test_AR` (cahier de l'élève), `Questionnaire_Enseignant_FR`, `Questionnaire_Enseignant_AR` |
| **Sans sortie** | tests EGRA, guides, observation de classe, toutes les versions FR |

**Chaîne réelle actuelle** : source mise en page → grille normalisée (à la main) → ancien convertisseur → HTML. **Les deux étapes perdent de l'information.**

### 5.2 Pertes à l'étape source → grille (manuelle)
- Codes des sous-questions **inventés** (`d26_a…e`, `S3_a`, `T11_a…g`, `so10_a…j`). La source n'a qu'un code parent et « 1) 2) 3) ».
- Codes **renommés** (`so0a`→`so0_a`, `pub_priv`→`so0_pub_priv`).
- `So09` (question filtre) **perdue**.
- `id_cre`, `name_sch`, `id-sch` supprimés.
- **Codes de réponse de la source (`1/2/3/999/99`) perdus.**

### 5.3 Pertes à l'étape grille → HTML (ancien convertisseur)
| Questionnaire | Couverture | Défauts |
|---|---|---|
| Directeur | 46/46 | **15 libellés coupés à 50 caractères** (options aussi) ; « لا اجابة » supprimé (6 questions) ; énoncés parents `d26`/`d32` générés en champ texte |
| Élève | 42/47 | énoncés parents `S3`, `S4`, `S8`, `S38` supprimés (sous-questions orphelines) ; `S20_j` perdu |
| **Enseignant** | **44/98** | **la sortie s'arrête après la section 5** |
| Observation | 23/24 | saut « مروا للخانة so8 » laissé dans le libellé au lieu d'une logique conditionnelle |
| Tous | — | valeurs renumérotées 1..n (perte de `999`/`99`) ; `dir="rtl"` |

→ **Les HTML existants ne sont PAS des références.** Ils servent de base de comparaison à battre.

### 5.4 Particularités qui exigent un LLM
- **Test arabe 2025** :
  - consentement + `pub_priv` ;
  - **compréhension orale** (texte de 8 lignes + 5 questions avec réponse attendue) ;
  - syllabes 10×10 (tatweel et harakat à conserver tels quels ; 68 syllabes distinctes sur 100, les doublons sont voulus) ;
  - **mots familiers dans un paragraphe séparé par des espaces, pas dans un tableau** ;
  - mots inventés 10×5 ;
  - texte + 5 questions.
- **Guides** :
  - **tableaux utilisés comme cadres** (texte de consentement dans un tableau 1×1, texte d'écoute dans une cellule) ;
  - **compteurs de mots en fin de ligne** à retirer (guide FR : « …plein d'eau. 9 ») ;
  - tâche de graphèmes (`ou`, `in`, `On`) ;
  - durées dans les titres (« (1mn) », « في دقيقة ») ;
  - le guide AR précise que ses consignes concernent **le test papier** ; il existe une version tablette (À CONFIRMER).
- **Questionnaire FR 2021** : **le chiffre « 2 » est absent du fichier source** (vérifié dans le XML). Résultat : IDs en double (`t1`, `t3`, `t8`, `t9a`, `t9b`) et « 1 Bien / Modérément / 3 Pas assez ». Séparateurs mélangés, codes `999`, filtres « Si oui », énoncés à sous-questions.
- **Questionnaire AR 2021** : colonnes inversées (RTL), **partiel** (~25 questions sur 84), numérotation hétérogène (`1.30`, `.2`, intervalles inversés).
- **Formatage** : nombreux symboles de cases à cocher (`w:sym`), aucune zone de texte.

---

## 6. Conception v3 (PROPOSITION, principes validés en discussion)

### 6.1 Principe directeur
> **Le LLM interprète, Python recopie, un garde-fou vérifie que rien n'est inventé.**

**DÉCISION (18/11)** : un LLM actif est **indispensable** (identifier l'exercice, séparer consigne, énoncé, éléments et réponses). Python seul n'y arrivera jamais.

**Réduire les tokens ne vient pas du MCP lui-même**, mais de l'architecture qu'il permet :
- le LLM reçoit un **plan compact** du document, jamais le document entier ;
- il répond par **références** (« tâche syllabes = tableau B36 ») et ne recopie jamais le contenu ;
- il lit le détail **à la demande** via les outils MCP ;
- sortie JSON à schéma imposé, consignes et registre en cache, **petit modèle par défaut** (configurable, jamais codé en dur).

Ordre de grandeur attendu : **−85 à −95 % de tokens** (HYPOTHÈSE, à mesurer en P0).

Le serveur MCP est aussi utilisable depuis Claude Desktop ou Claude Code, donc **sans coût d'API** pour le mode assisté.

### 6.2 Chaîne de traitement
```
① LECTURE (Python)       blocs B1..Bn dans l'ordre du document (paragraphes et tableaux entrelacés),
                          cellules fusionnées dédupliquées, sens des colonnes RTL détecté, texte conservé tel quel
② PROFIL (Python)         par bloc : dimensions, nature des cellules (lettre, syllabe, mot, nombre, ID, type…),
                          écriture, séparateurs, signaux (999, « Si oui », numérotation cassée)
③ INTERPRÉTATION (LLM)    plan + profils → annotations par référence ; détail via MCP pour les seuls blocs ambigus
④ GARDE-FOU (Python)      tout texte rendu par le LLM doit exister mot pour mot dans la source ; comptes recontrôlés
⑤ MODÈLE INTERMÉDIAIRE    rempli par Python avec le texte source
⑥ RELECTURE (humain)      correspondances + anomalies (acceptées, corrigées ou refusées)
⑦ GÉNÉRATION + VALIDATION registre tangy-form 4.48.2, IDs stables, rapport de fidélité (empreintes par grille)
⑧ PAQUET DE COPIE         form.html + entrée forms.json + rapport + guide de collage dans l'éditeur
```

### 6.3 Modèle intermédiaire
**La grille normalisée devient le modèle officiel.** C'est le format que l'équipe utilise déjà, enrichi des éléments suivants :

| Champ | Rôle |
|---|---|
| `section` | section d'appartenance |
| `code` | code de la variable |
| `parent_code` | code de l'énoncé parent (questions matricielles) |
| `label` | libellé recopié de la source |
| `type` | radio / checkbox / number / text / date / instruction / grille… |
| `answers` | une réponse par ligne : `code = libellé`, codes source conservés |
| `condition` | `si code = valeur`, traduit en `show-if` |
| `notes` | consignes destinées à l'enquêteur |
| `source_block` | provenance (B12, ligne 3…) |
| `anomaly` | anomalie détectée et statut de validation |

- Les tâches EGRA/EGMA suivent les clés des gabarits (§7).
- **Import et export XLSX** : la relecture humaine se fait sur la grille.
- **Une grille existante s'importe directement, sans IA.**

### 6.4 Règles de fidélité
- Aucune troncature.
- Codes de réponse source conservés comme `value` (y compris `999`/`99`).
- Énoncé parent rendu en `tangy-box`, jamais en champ de saisie.
- Codes source inchangés, sauf anomalie validée par un humain.
- Consignes recopiées mot pour mot ; les textes par défaut ne servent que si le document n'en a pas, et c'est signalé.
- Couverture vérifiée à 100 %.
- IDs stables et versionnés (traçabilité vers DataVizir).
- Arabe : `right-to-left` sur `tangy-form-item`.

### 6.5 Outils MCP exposés (PROPOSITION)
| Famille | Outils |
|---|---|
| Lecture | `load_document`, `get_outline`, `get_block(id)`, `get_table_rows(id, de, à)`, `get_cell(id, l, c)` |
| Profil | `profile_block`, `detect_column_roles`, `detect_frame_vs_data`, `detect_matrix`, `split_candidates`, `split_word_list` (retire les compteurs) |
| Référentiel | `list_task_types`, `get_component_spec(tag)`, `get_default_instructions(tâche, langue)` |
| Annotation | `annotate_task`, `annotate_question`, `annotate_section`, `flag_anomaly`, `propose_subitem_codes`, `extract_value_codes`, `parse_skip_instruction` (→ `show-if`) |
| Contrôle | `verify_verbatim`, `validate_model`, `fidelity_report`, `compare_with_baseline(html)` |
| Sortie | `render_form`, `export_grid` / `import_grid` (XLSX) |

**Architecture** : une bibliothèque `tangy_core`, exposée de trois façons : application web, serveur MCP (`/mcp`, jeton) et CLI. **Aucun outil n'accède à Tangerine.**

---

## 7. Gabarits DOCX normalisés v1.0 (DÉCISION 18/11 : proposition de Zak, LIVRÉS)

**Objectif** : l'équipe remplit un gabarit vide, et l'extraction devient **déterministe, sans IA**. Le LLM reste réservé aux documents hors gabarit.

- **Fichiers** : `TangyVizir_Gabarit_{EGRA|EGMA}_{AR|FR|EN}.docx` (6 fichiers), générés par `gen.js` + `i18n.js` (docx-js).
- **Clés machine entre [ ]**, identiques dans les 3 langues, en gris. L'extraction ne dépend jamais des libellés traduits.
- **Arabe** : tableaux RTL ; les clés restent LTR.
- **Propriétés du document** : `subject = TVZ-<TEST>-1.0`, `description = TVZ-<TEST>-1.0-<lang>`.

**Structure :**
- **Couverture** : `[template:TVZ-EGRA-1.0] [lang:ar]` + 11 règles de remplissage (une donnée par cellule, pas de fusion, `code = libellé`, `999` = pas de réponse, consignes **tablette**, condition `si code = valeur`).
- **`[section:meta]`** : `instrument_code`, `instrument_title`, `assessment`, `language`, `grade`, `country`, `round`, `version`, `author`, `date`, `code_correct` (1), `code_incorrect` (0), `code_no_response` (999).
- **`[section:consent]`** : `consent_script`, `consent_question`, `consent_code` (consent), `consent_refusal`.
- **`[section:identification]`** et **`[section:context]`** : `[questions]` avec les colonnes `[code] [question] [type] [answers] [condition]`.
- **`[section:tasks]`**, puis un bloc par tâche `[task:<type>] [id:<Txx|Mxx>]` :
  - paramètres : `include`, `title`, `duration_s`, `auto_stop`, `columns`, `incorrect_threshold`, `subtype`, `assessor_instructions`, `end_message` ;
  - légendes `[practice]`, `[items]`, `[passage_text]`, `[passage_lines]`, `[questions]`.
- **`[section:end]`** : `end_text`.

**Tâches EGRA :**
- T01 `listening_comprehension` ;
- T02 `phonemic_awareness` (inclure = Non par défaut) ;
- T03 `letter_sound` (10×10) ;
- T04 `syllable_reading` (10×10) ;
- T05 `familiar_word` (10×5) ;
- T06 `nonword_reading` (10×5) ;
- T07 `oral_reading_fluency` (texte ligne par ligne + questions avec `min_line`).

**Tâches EGMA :**
- M01 `number_identification` (4×5) ;
- M02 `quantity_discrimination` ;
- M03 `missing_number` (`_` = terme manquant) ;
- M04 `addition_l1` et M05 `subtraction_l1` (chronométrées, 20 lignes) ;
- M06 `addition_l2` et M07 `subtraction_l2` ;
- M08 `word_problems`.

**Valeurs par défaut** (propositions) : 60 s ; `auto_stop` 10 (lettres, syllabes) ou 5 (mots, EGMA) ; `incorrect_threshold` 4 (EGMA) ou 5 (conscience phonémique).

**Test (FAIT)** : gabarit EGRA AR rempli avec les 100 syllabes du test arabe 2025, puis extraction par `tvz_extract.py`. Résultat : **100/100 identiques (même SHA-256)**, 6 sections et 7 tâches reconnues.

---

## 8. Déploiement cible `tangy.hbnfactory.cloud` (PROPOSITION, même protocole que Tangerine)

- **Arborescence** `/opt/hbnfactory/platforms/tangy/` :
  - `app/` (dépôt à un tag figé) ;
  - `config.sh` (0600, seule source des paramètres) ;
  - `tangy.env` (généré par script) ;
  - `compose.yaml` (projet `hbn-tangy`) ;
  - `scripts/` ;
  - `data/` (SQLite pour l'historique et les versions, fichiers temporaires).
- **Conteneur** : un seul, `restart: unless-stopped`, `/health`, limite d'environ 512 Mio.
- **Réseau** : réseau `hbn-proxy` uniquement, **aucun port hôte**. Routeur Traefik `websecure` + `le` + `hbn-secure-headers@file`.
- **Isolation** : **aucun réseau partagé avec Tangerine**, aucun appel à Tangerine.
- **Secrets** (clé API IA, jeton MCP) : uniquement dans `config.sh`. **Jamais saisis dans l'interface ni écrits dans `os.environ` partagé.**
- **Rétention** : purge quotidienne des DOCX envoyés par cron (modèle : purge CSV de Tangerine).

---

## 9. Feuille de route (PROPOSITION)

| Phase | Contenu | Critère d'acceptation |
|---|---|---|
| **P0** | 4 grilles de référence corrigées et validées par Zak (codes source, énoncés parents, `So09`, `999`) + modèle intermédiaire du test EGRA AR fait à la main ; registre tangy-form 4.48.2 ; mesure de base des tokens de l'ancienne chaîne | Mesure de base obtenue |
| **P1** | `tangy_core` : grille ou gabarit → HTML **sans IA** | Enseignant **98/98**, 0 troncature, codes source conservés, le HTML s'importe dans Tangerine |
| **P2** | Source mise en page → grille par LLM + MCP + garde-fou + anomalies + compteur de tokens | Écart nul avec la référence après relecture ; tokens mesurés ; **test à l'aveugle** sur l'observation de classe `181125` |
| **P3** | Application web (téléversement, relecture, paquet de copie) + déploiement `tangy.hbnfactory.cloud` | Parcours complet sur le corpus |
| **P4** | Versions FR, formulaire bilingue `t-lang`, EGMA complet, Kobo | — |

---

## 10. Journal des décisions

| Date | Sujet | Décision | Statut |
|---|---|---|---|
| 17/11/2026 | Tangerine 3.32.1 | Déployé, code officiel non modifié, Traefik | DÉCISION, exécuté |
| 18/11/2026 | Méthode | Conception dans Claude Chat → prompts Claude Code ; ChatGPT en appui et contrôle | DÉCISION |
| 18/11/2026 | Publication | **Pas de dépôt par API dans Tangerine** ; copier-coller manuel | DÉCISION |
| 18/11/2026 | IA | LLM actif indispensable ; Python seul insuffisant | DÉCISION |
| 18/11/2026 | Gabarits | Gabarits DOCX EGRA/EGMA × AR/FR/EN pour cadrer la saisie | DÉCISION, livrés v1.0 |
| 18/11/2026 | Hébergement | `tangy.hbnfactory.cloud`, même protocole que Tangerine | DÉCISION (détail PROPOSITION) |
| 24/11/2026 | Prompts Claude Code | Économie de quota, un seul `PROJECT_STATE.md` | DÉCISION |

**Depuis le 18/11, aucune autre décision TangyVizir n'est enregistrée** (FAIT au 01/12/2026). Aucun dépôt `tangyvizir-v3` n'existe encore.

---

## 11. Points ouverts (À CONFIRMER par Zak)

1. **D-2 Interface** : FastAPI + Vue 3 (cohérent avec la pile de Zak, et l'API + MCP imposent FastAPI) ou Streamlit.
2. **D-3 Dépôt** : nouveau dépôt `zaklearn/tangyvizir-v3` (recommandé) plutôt que de modifier le monodépôt.
3. **Convention des codes de sous-questions**. Le corpus mélange `d26_a`, `S4_1`, et `so10_f`→`so10_j`→`so10_h`. Proposition : code source s'il existe, sinon `parent_a, _b…` dans l'ordre.
4. **« لا اجابة »** : conservé comme option avec son code source (`999`/`99`) (proposé).
5. **Consignes tablette** : document de la version numérique du guide AR (à fournir).
6. **Bilingue** : un formulaire `t-lang` FR+AR, ou deux formulaires partageant les mêmes IDs ?
7. **Gabarits** : liste des tâches (ajouter dictée ou vocabulaire ?), tailles de grille, valeurs par défaut.
8. **ECM Converter** : où est le code source ? Faut-il l'intégrer ou l'abandonner ?
9. **Travail ENI Djibouti (TangyForm JSON)** : où est-il ? Est-il toujours utile ?
10. **Statut des dépôts privés `lachko/Tangerine` et `UNICEF-LIBYA-TRANSLATION`** (§12).

---

## 12. Dépôts GitHub à donner à l'agent

### Priorité 1 — indispensables
| Dépôt | Visibilité | À lire en priorité |
|---|---|---|
| **`zaklearn/tangyvizir`** | public | `datavizir_tangy_egraegma/` (lignée A), `datavizir_tangy_qobs/` (lignée B), `docker-compose.yml`, `nginx/conf/apps/*.conf`, `install.sh` |
| **`Tangerine-Community/tangy-form`** @ tag **`v4.48.2`** | public, officiel | `input/*.js` (propriétés réelles des composants), `tangy-form-item.js`, `tangy-form.js` (`t-lang`) |
| **`Tangerine-Community/Tangerine`** @ tag **`v3.32.1`** | public, officiel | `client/package.json` (version tangy-form), `server/src/express-app.js` (routes de l'éditeur), `editor/src/app/groups/services/` (`forms.json`) |

### Priorité 2 — contexte aval
| Dépôt | Visibilité | Pourquoi |
|---|---|---|
| `zaklearn/datavizir_egra_egma_v3.2.1` | public | Analyse des données Tangerine : les noms de variables et codes produits par TangyVizir doivent rester compatibles |
| `zaklearn/datavizir_sample_v2.0` (et `v1.0`) | public | Référencé par le `docker-compose.yml` de tangyvizir (sous-module cassé) |

### Priorité 3 — À CONFIRMER par Zak (non inspectés : accès non autorisé depuis Claude)
| Dépôt | Visibilité | Hypothèse |
|---|---|---|
| `lachko/Tangerine` | privé (push 26/11/2026) | Fork ou instance Tangerine (projet Libye ?) |
| `zaklearn/UNICEF-LIBYA-TRANSLATION` | privé (push 28/11/2026) | Traductions (lien possible avec `t-lang` et l'arabe) |

### Futur
- `zaklearn/tangyvizir-v3` : à créer (D-3).

### Hors périmètre (ne pas inclure)
`smartcompta_upgrade`, `hbn-paie`, `paie-bulletins`, `ezzinecdi`, `suivitangerinecentral` (timesheet), `voice_extract_*`, `amaltakadoum_website` et autres.

`zaklearn/datavizir_meridie_egraegma.v3.0.0` est cité dans d'anciennes notes mais **n'existe pas** parmi les dépôts accessibles.

### Donner l'accès à ChatGPT
1. Connecter **GitHub** dans ChatGPT (connecteurs).
2. Dans l'installation de l'application GitHub, choisir **« Only select repositories »**.
3. Cocher les dépôts de priorité 1 et 2 de `zaklearn`, plus ceux de priorité 3 si Zak confirme qu'ils sont pertinents.

Les dépôts officiels `Tangerine-Community/*` sont publics. Les intitulés exacts de l'interface ChatGPT peuvent varier.

---

## 13. Fichiers hors GitHub (fournis dans le paquet joint)

| Dossier du paquet | Contenu |
|---|---|
| `01_gabarits/` | les 6 gabarits DOCX + `generateur/gen.js`, `generateur/i18n.js` |
| `02_outils_poc/` | `tvz_extract.py` (extracteur par clés), `fill_test.py`, `compare.py` (grille ↔ HTML), `dump.py` (lecture ordonnée), `summary.py` |
| `03_corpus_2025/sources/` | sources mises en page TUN EGRA 2025 |
| `03_corpus_2025/grilles/` | grilles normalisées existantes |
| `03_corpus_2025/sorties_baseline/` | HTML Tangerine de l'ancienne chaîne |
| `04_corpus_2021/` | `egra_tuni_test_AR`, `Questionnaire_Enseignant_FR` / `_AR` |
| `05_existant/` | `tangerine_converter_v2.1.zip`, `ARCHIVE_EGRA_TUNIS2021.zip`, documentation historique (md + xlsx) |

Les instruments de test du corpus sont des documents de travail : **ne les partager qu'avec l'agent**.

---

## 14. Premières missions proposées pour l'agent GPT

1. **Lire** ce référentiel et les dépôts de priorité 1. Confirmer ou contredire chaque FAIT du §3 et du §4 à partir du code (citer fichier et ligne).
2. **Challenger** la conception (§6 et §7) : risques, angles morts, objections, alternatives moins coûteuses. Ne pas réécrire la stratégie.
3. **Préparer P0** : proposer les corrections des 4 grilles normalisées (codes, énoncés parents, `So09`, codes `999`), chaque correction justifiée par la source. Livrable soumis à Zak pour validation.
4. **Rédiger le prompt Claude Code de P1** (`tangy_core` : grille ou gabarit → HTML sans IA) en respectant la règle 6 du §0, avec les critères d'acceptation du §9.
5. **Ne pas** : déployer, créer un dépôt, contacter Tangerine, inventer le contenu d'ECM Converter.

---

## 15. Glossaire

- **EGRA / EGMA** : évaluations de la lecture et des mathématiques aux premières années (méthodologie RTI).
- **Tangerine** : plateforme RTI de collecte sur tablette ; les formulaires sont du HTML à base de Web Components `tangy-*`.
- **`tangy-timed`** : grille chronométrée (lettres, syllabes, mots).
- **`auto-stop`** : arrêt si les N premiers éléments sont incorrects.
- **`incorrect-threshold`** : arrêt d'une section après N erreurs.
- **Grille normalisée** : tableau section / code / question / réponses ; devient le modèle intermédiaire.
- **Paquet de copie** : `form.html` + entrée `forms.json` + rapport, à coller dans l'éditeur Tangerine.
- **Baseline** : sorties HTML de l'ancienne chaîne, utilisées comme base de comparaison.
- **QOBS** : convertisseur Questionnaires/Observations (lignée B).
