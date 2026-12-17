# Dictionnaire des composants Tangy Form pour les évaluations EGRA

## Composants principaux

| Nom Élément | Description | Déclaration Correcte |
|-------------|-------------|----------------------|
| `tangy-form` | Conteneur principal pour un formulaire Tangerine | ```html
<tangy-form id="egra-assessment" title="Early Grade Reading Assessment">
  <!-- formulaire complet -->
</tangy-form>
``` |
| `tangy-form-item` | Section ou page du formulaire | ```html
<tangy-form-item id="section_letter_knowledge" title="Task 1: Letter Knowledge">
  <template>
    <!-- contenu de la section -->
  </template>
</tangy-form-item>
``` |
| `tangy-box` | Boîte de texte pour instructions ou informations | ```html
<tangy-box name="intro_instructions" class="instructions-admin">
  <p>Instructions pour l'évaluateur...</p>
</tangy-box>
``` |

## Composants d'évaluation

| Nom Élément | Description | Déclaration Correcte |
|-------------|-------------|----------------------|
| `tangy-timed` | Grille d'éléments avec chronomètre (lettres, mots, passages) | ```html
<tangy-timed name="letter_knowledge" duration="60" auto-stop="true" columns="10">
  <option value="1">a</option>
  <option value="2">n</option>
  <!-- autres options -->
</tangy-timed>
``` |
| `tangy-radio-buttons` | Groupe de boutons radio pour évaluation à choix unique | ```html
<tangy-radio-buttons name="phoneme_blend1" required="true" 
  label="m/a/n" hint-text="man" error-text="Veuillez sélectionner une réponse">
  <option value="1" correct>Correct</option>
  <option value="0">Incorrect</option>
  <option value="9">No response</option>
</tangy-radio-buttons>
``` |
| `tangy-checkbox` | Case à cocher unique (pour arrêt anticipé, etc.) | ```html
<tangy-checkbox name="early_stop" 
  label="Check this box if the exercise was discontinued because the child had no correct answers in the first line">
</tangy-checkbox>
``` |
| `tangy-input` | Champ de saisie (pour enregistrer temps, erreurs, etc.) | ```html
<tangy-input name="error_count" label="Number of errors" type="number" required></tangy-input>
``` |
| `tangy-timer` | Chronomètre autonome (sans éléments associés) | ```html
<tangy-timer name="passage_timer" duration="60" auto-stop="true"></tangy-timer>
``` |

## Composants de localisation et données démographiques

| Nom Élément | Description | Déclaration Correcte |
|-------------|-------------|----------------------|
| `tangy-location` | Sélecteur de localisation hiérarchique (école, classe, etc.) | ```html
<tangy-location name="student_location" required="true" 
  label="Student Location" 
  show-levels="School,Grade,Section" 
  location-src="./assets/locations/schools.json">
</tangy-location>
``` |
| `tangy-input-date` | Champ de saisie de date | ```html
<tangy-input name="assessment_date" label="Date of Assessment" type="date" required></tangy-input>
``` |
| `tangy-select` | Liste déroulante (pour sélection unique) | ```html
<tangy-select name="student_gender" label="Gender" required>
  <option value="M">Male</option>
  <option value="F">Female</option>
</tangy-select>
``` |

## Attributs clés et directives conditionnelles

| Attribut | Description | Exemple d'utilisation |
|----------|-------------|----------------------|
| `show-if` | Attribut pour logique conditionnelle | ```html
<tangy-box show-if="getValue('phoneme_blend1') === '1' || getValue('phoneme_blend2') === '1'">
  Questions supplémentaires...
</tangy-box>
``` |
| `hidden-if` | Attribut pour masquer conditionnellement | ```html
<tangy-input name="time_remaining" hidden-if="getValue('early_stop') === 'true'" 
  label="Time remaining">
</tangy-input>
``` |
| `on-change` | Attribut pour action JavaScript lors d'un changement | ```html
<tangy-radio-buttons on-change="calculateScore()" name="question1"></tangy-radio-buttons>
``` |
| `incorrect-threshold` | Attribut pour définir un seuil d'erreur | ```html
<tangy-form-item incorrect-threshold="5" id="section_phoneme">
``` |

## Attributs communs à plusieurs éléments

| Attribut | Description | Exemple d'utilisation |
|----------|-------------|----------------------|
| `name` | Identifiant unique de l'élément | `name="phoneme_blend1"` |
| `label` | Libellé affiché à l'utilisateur | `label="What are the letter sounds you hear in the word 'dad'?"` |
| `required` | Rend le champ obligatoire | `required="true"` |
| `hint-text` | Information supplémentaire | `hint-text="d/a/d"` |
| `error-text` | Message affiché en cas d'erreur | `error-text="Cette réponse est nécessaire"` |
| `warn-text` | Message d'avertissement | `warn-text="Vérifiez votre réponse"` |
| `question-number` | Numéro de la question | `question-number="1"` |
| `option-font-size` | Taille de police pour les options | `option-font-size="1.2"` |
| `columns` | Nombre de colonnes pour tangy-timed | `columns="10"` |
| `correct` | Attribut pour marquer l'option correcte | `correct` |

## Implémentation des règles d'arrêt précoce

```html
<!-- Vérification si les 5 premières questions sont échouées -->
<tangy-box show-if="getValue('phoneme_blend1') === '0' && 
                    getValue('phoneme_blend2') === '0' && 
                    getValue('phoneme_blend3') === '0' && 
                    getValue('phoneme_blend4') === '0' && 
                    getValue('phoneme_blend5') === '0'">
  <p>Discontinue cette section et passez à la suivante.</p>
</tangy-box>

<!-- Afficher les questions 6-10 seulement si au moins une des 5 premières est correcte -->
<tangy-box show-if="getValue('phoneme_blend1') === '1' || 
                    getValue('phoneme_blend2') === '1' || 
                    getValue('phoneme_blend3') === '1' || 
                    getValue('phoneme_blend4') === '1' || 
                    getValue('phoneme_blend5') === '1'">
  <!-- Questions 6-10 -->
  <tangy-radio-buttons name="phoneme_blend6" label="b/y" hint-text="by">
    <!-- options -->
  </tangy-radio-buttons>
  <!-- autres questions -->
</tangy-box>
```

## Exemple de structure complète d'une tâche EGRA

```html
<tangy-form-item id="section_letter_knowledge" title="Task 1: Letter Knowledge">
  <template>
    <!-- Instructions pour l'administrateur -->
    <tangy-box name="intro_Letter_Knowledge" class="instructions-admin">
      <p><strong>Here is a page full of letters of the alphabet. Please tell me the name of the letters.</strong></p>
      <p><strong>1. For example, the name of this letter is [point to P] is P</strong></p>
      <!-- autres instructions -->
    </tangy-box>
    
    <!-- Évaluation des lettres avec chronomètre -->
    <tangy-timed name="letter_knowledge" duration="60" auto-stop="true" columns="10">
      <option value="1">a</option>
      <option value="2">n</option>
      <!-- autres lettres -->
    </tangy-timed>
    
    <!-- Champs supplémentaires pour l'évaluation -->
    <tangy-input name="time_remaining" label="Time remaining on stopwatch (seconds)" type="number"></tangy-input>
    <tangy-checkbox name="early_stop" label="Exercise was discontinued (no correct answers in first line)"></tangy-checkbox>
    
    <!-- Message de fin de section -->
    <tangy-box name="end_letter_knowledge">
      <p><strong>Thank you! Let us try another exercise!</strong></p>
    </tangy-box>
  </template>
</tangy-form-item>
```

## Conseils d'implémentation pour EGRA

1. **Règles d'arrêt précoce**: Utilisez l'attribut `show-if` pour implémenter les règles d'arrêt précoce en fonction des réponses aux premières questions.

2. **Chronométrage**: Utilisez toujours `auto-stop="true"` avec `tangy-timed` plutôt qu'une valeur numérique.

3. **Validation**: Ajoutez l'attribut `required` aux champs importants et fournissez des messages d'erreur clairs avec `error-text`.

4. **Calcul de scores**: Utilisez des scripts JavaScript dans l'attribut `on-change` pour calculer automatiquement les scores.

5. **Organisation**: Créez une structure claire avec des `tangy-form-item` pour chaque tâche de l'évaluation.

6. **Instructions**: Utilisez `tangy-box` avec des styles appropriés pour distinguer les instructions destinées à l'évaluateur.

7. **Données démographiques**: Commencez le formulaire par une section complète de collecte d'informations sur l'étudiant.

8. **Gestion des erreurs**: Incluez des champs pour enregistrer le nombre d'erreurs et le temps restant dans les exercices chronométrés.

## Exemples de scripts pour calcul de scores

```html
<!-- Attribut on-change qui appelle une fonction -->
<tangy-form-item on-change="
  // Calculer le score pour phoneme_blend
  let phonemeBlendScore = 0;
  for (let i = 1; i <= 10; i++) {
    if (getValue('phoneme_blend' + i) === '1') {
      phonemeBlendScore++;
    }
  }
  // Stocker le score dans un champ caché
  setValue('phoneme_blend_score', phonemeBlendScore);
">
  <!-- Questions -->
</tangy-form-item>

<!-- Champ caché pour stocker le score -->
<tangy-input name="phoneme_blend_score" type="number" hidden></tangy-input>

<!-- Affichage du score -->
<tangy-box show-if="getValue('phoneme_blend1') !== undefined">
  <p>Score: <span id="score-display"></span>/10</p>
</tangy-box>

<script>
  // Mettre à jour l'affichage du score
  document.getElementById('score-display').textContent = getValue('phoneme_blend_score');
</script>
```

## Styles recommandés

```html
<style>
  /* Style pour les instructions à l'évaluateur */
  .instructions-admin {
    background-color: #f5f5f5;
    border-left: 4px solid #2196F3;
    padding: 10px;
    margin-bottom: 20px;
    font-style: italic;
  }
  
  /* Style pour les passages de lecture */
  .reading-passage {
    background-color: #fff;
    border: 1px solid #ddd;
    padding: 15px;
    margin: 15px 0;
    line-height: 1.5;
    font-size: 16px;
  }
  
  /* Style pour mettre en évidence les règles d'arrêt */
  .early-stop-warning {
    background-color: #ffebee;
    border-left: 4px solid #f44336;
    padding: 10px;
    margin: 10px 0;
    font-weight: bold;
  }
</style>
```
