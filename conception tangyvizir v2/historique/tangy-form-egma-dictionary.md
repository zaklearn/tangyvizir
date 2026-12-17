# Dictionnaire des composants Tangy Form pour les évaluations EGMA

## Composants principaux

| Nom Élément | Description | Déclaration Correcte |
|-------------|-------------|----------------------|
| `tangy-form` | Conteneur principal pour un formulaire Tangerine | ```html
<tangy-form id="egma-assessment" title="Early Grade Mathematics Assessment">
  <!-- formulaire complet -->
</tangy-form>
``` |
| `tangy-form-item` | Section ou page du formulaire | ```html
<tangy-form-item id="section_number_identification" title="Task 1: Number Identification">
  <template>
    <!-- contenu de la section -->
  </template>
</tangy-form-item>
``` |
| `tangy-box` | Boîte de texte pour instructions ou informations | ```html
<tangy-box name="intro_Number_Identification" class="instructions-admin">
  <p>Instructions pour l'évaluateur...</p>
</tangy-box>
``` |

## Composants d'évaluation mathématique

| Nom Élément | Description | Déclaration Correcte |
|-------------|-------------|----------------------|
| `tangy-timed` | Grille d'items chronométrée pour identification de nombres ou opérations | ```html
<tangy-timed name="nbrs_identification" duration="60" auto-stop="true" columns="5">
  <option value="1">1</option>
  <option value="2">3</option>
  <!-- autres nombres -->
</tangy-timed>
``` |
| `tangy-untimed-grid` | Grille d'items non chronométrée pour les nombres manquants | ```html
<tangy-untimed-grid name="missing_number" columns="4" auto-stop="4">
  <option value="1">1</option>
  <option value="2">2</option>
  <option value="3">[3]</option>
  <!-- autres nombres -->
</tangy-untimed-grid>
``` |
| `tangy-radio-buttons` | Groupe de boutons radio pour comparaison de nombres et problèmes | ```html
<tangy-radio-buttons name="discrimin1" required="true" 
  label="Look at these numbers. Tell me which is more? [ 7 3 ]">
  <option value="1" correct>7</option>
  <option value="0">3</option>
</tangy-radio-buttons>
``` |
| `tangy-input` | Champ de saisie pour temps, erreurs, et calculs | ```html
<tangy-input name="error_count" label="Number of errors" type="number" required></tangy-input>
``` |
| `tangy-checkbox` | Case à cocher pour arrêt anticipé ou comportements observés | ```html
<tangy-checkbox name="used_fingers" 
  label="Has the child used his or her fingers to solve any of the problems?">
</tangy-checkbox>
``` |

## Éléments spécifiques EGMA par tâche

### Tâche 1: Identification de nombres

```html
<tangy-form-item id="section_number_identification" title="Task 1: Number Identification (Timed Activity)">
  <template>
    <tangy-box name="intro_Number_Identification" class="instructions-admin">
      <p><strong>Look at this number 4. What is this number?</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-timed name="nbrs_identification" duration="60" auto-stop="true" columns="5">
      <option value="1">1</option>
      <option value="2">3</option>
      <!-- Autres nombres à identifier -->
    </tangy-timed>
    
    <tangy-input name="time_remaining" label="Time remaining (seconds)" type="number"></tangy-input>
    <tangy-checkbox name="early_stop" label="Exercise was discontinued"></tangy-checkbox>
  </template>
</tangy-form-item>
```

### Tâche 2: Discrimination de nombres (comparaison)

```html
<tangy-form-item id="section_number_discrimination" title="Task 2: Number Discrimination" incorrect-threshold="4">
  <template>
    <tangy-box name="intro_Number_Discrimination" class="instructions-admin">
      <p><strong>Look at these numbers. Tell me which is more?</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-radio-buttons name="discrimin1" required="true" 
      label="Look at these numbers. Tell me which is more? [ 7 3 ]" 
      error-text="Please select an answer">
      <option value="1" correct>7</option>
      <option value="0">3</option>
    </tangy-radio-buttons>
    
    <!-- Autres questions de discrimination -->
    
    <tangy-box show-if="getValue('discrimin1') === '0' && 
                        getValue('discrimin2') === '0' && 
                        getValue('discrimin3') === '0' && 
                        getValue('discrimin4') === '0'">
      <p>Discontinue this section and move to the next.</p>
    </tangy-box>
  </template>
</tangy-form-item>
```

### Tâche 3: Nombres manquants

```html
<tangy-form-item id="section_missing_numbers" title="Task 3: Missing Numbers" incorrect-threshold="4">
  <template>
    <tangy-box name="intro_Missing_Numbers" class="instructions-admin">
      <p><strong>This is a list of numbers</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-untimed-grid name="missing_number" columns="4" auto-stop="4">
      <option value="1">1</option>
      <option value="2">2</option>
      <option value="3">[3]</option>
      <option value="4">4</option>
      <!-- Autres séquences de nombres -->
    </tangy-untimed-grid>
    
    <tangy-checkbox name="early_stop" label="Exercise was discontinued"></tangy-checkbox>
  </template>
</tangy-form-item>
```

### Tâche 4: Addition (Niveau 1)

```html
<tangy-form-item id="section_addition_level1" title="Task 4: Addition Level 1 (Timed Activity)">
  <template>
    <tangy-box name="intro_Addition_Level1" class="instructions-admin">
      <p><strong>These are some additions:</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-timed name="addition_operations_l1" duration="60" auto-stop="true" columns="1">
      <option value="1">2+2</option>
      <option value="2">4+3</option>
      <!-- Autres additions -->
    </tangy-timed>
    
    <tangy-input name="time_remaining" label="Time remaining (seconds)" type="number"></tangy-input>
    <tangy-input name="correct_answers" label="Number of correct answers" type="number"></tangy-input>
  </template>
</tangy-form-item>
```

### Tâche 5: Soustraction (Niveau 1)

```html
<tangy-form-item id="section_subtraction_level1" title="Task 5: Subtraction Level I (Timed Activity)">
  <template>
    <tangy-box name="intro_Subtraction_Level1" class="instructions-admin">
      <p><strong>Now we shall do some subtractions.</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-timed name="subtraction_operations" duration="60" auto-stop="true" columns="1">
      <option value="1">5-2</option>
      <option value="2">7-3</option>
      <!-- Autres soustractions -->
    </tangy-timed>
    
    <tangy-input name="time_remaining" label="Time remaining (seconds)" type="number"></tangy-input>
    <tangy-input name="correct_answers" label="Number of correct answers" type="number"></tangy-input>
  </template>
</tangy-form-item>
```

### Tâche 6: Problèmes de mathématiques

```html
<tangy-form-item id="section_problems" title="Task 6: Problems (Untimed Activity)">
  <template>
    <tangy-box name="problems_tasks" class="instructions-admin">
      <p><strong>I have some problems that I'll ask you to solve.</strong></p>
      <!-- Instructions complètes -->
    </tangy-box>
    
    <tangy-radio-buttons name="probl1_task" required="true" 
      label="Pete has 7 oranges. He gives 5 oranges away. How many oranges does he have left?" 
      hint-text="Correct answer: 2">
      <option value="1" correct>Correct answer [2]</option>
      <option value="0">Incorrect or no answer</option>
    </tangy-radio-buttons>
    
    <!-- Autres problèmes -->
    
    <tangy-radio-buttons name="child_reaction1" required="true" 
      label="Has the child used his or her fingers to solve any of the problem?">
      <option value="1">Yes</option>
      <option value="0">No</option>
    </tangy-radio-buttons>
    
    <!-- Autres questions d'observation -->
  </template>
</tangy-form-item>
```

## Attributs clés et directives conditionnelles

| Attribut | Description | Exemple d'utilisation |
|----------|-------------|----------------------|
| `show-if` | Attribut pour logique conditionnelle | ```html
<tangy-box show-if="getValue('discrimin1') === '0' && getValue('discrimin2') === '0'">
  Stop the assessment.
</tangy-box>
``` |
| `incorrect-threshold` | Attribut pour définir un seuil d'erreur | ```html
<tangy-form-item incorrect-threshold="4" id="section_number_discrimination">
``` |
| `required` | Attribut pour rendre un champ obligatoire | ```html
<tangy-radio-buttons name="probl1_task" required="true" label="Problem 1">
``` |
| `correct` | Attribut pour marquer l'option correcte | ```html
<option value="1" correct>Correct answer</option>
``` |

## Attributs communs à plusieurs éléments

| Attribut | Description | Exemple d'utilisation |
|----------|-------------|----------------------|
| `name` | Identifiant unique de l'élément | `name="discrimin1"` |
| `label` | Libellé affiché à l'utilisateur | `label="Look at these numbers. Tell me which is more? [ 7 3 ]"` |
| `hint-text` | Information supplémentaire | `hint-text="Correct answer: 2"` |
| `error-text` | Message affiché en cas d'erreur | `error-text="Please select an answer"` |
| `duration` | Durée de l'exercice chronométré | `duration="60"` |
| `columns` | Nombre de colonnes pour les grilles | `columns="5"` |
| `auto-stop` | Arrêt automatique après le temps écoulé | `auto-stop="true"` |

## Exemple de script pour calcul automatique des scores

```html
<tangy-form-item on-change="
  // Calculer le score pour l'identification des nombres
  let correctCount = 0;
  const results = getValue('nbrs_identification');
  
  if (results && results.items) {
    results.items.forEach(item => {
      if (item.tagName === 'OPTION' && item.selected && !item.disabled) {
        correctCount++;
      }
    });
  }
  
  // Stocker le score dans un champ caché
  setValue('number_identification_score', correctCount);
">
  <!-- Questions d'identification des nombres -->
</tangy-form-item>

<!-- Affichage du score -->
<tangy-box show-if="getValue('nbrs_identification') !== undefined">
  <p>Score: <span id="score-display"></span></p>
</tangy-box>

<script>
  // Mettre à jour l'affichage du score
  document.getElementById('score-display').textContent = getValue('number_identification_score');
</script>
```

## Implémentation des règles d'arrêt précoce

```html
<!-- Vérification si les 4 premières questions sont échouées -->
<tangy-box show-if="getValue('discrimin1') === '0' && 
                    getValue('discrimin2') === '0' && 
                    getValue('discrimin3') === '0' && 
                    getValue('discrimin4') === '0'">
  <p class="early-stop-warning">Discontinue this section and move to the next.</p>
</tangy-box>

<!-- Masquer les questions restantes si règle d'arrêt déclenchée -->
<tangy-box hidden-if="getValue('discrimin1') === '0' && 
                      getValue('discrimin2') === '0' && 
                      getValue('discrimin3') === '0' && 
                      getValue('discrimin4') === '0'">
  <!-- Questions 5-10 -->
</tangy-box>
```

## Styles recommandés pour EGMA

```html
<style>
  /* Style pour les instructions à l'évaluateur */
  .instructions-admin {
    background-color: #f5f5f5;
    border-left: 4px solid #FF9800;
    padding: 10px;
    margin-bottom: 20px;
    font-style: italic;
  }
  
  /* Style pour mettre en évidence les problèmes mathématiques */
  .math-problem {
    background-color: #fff;
    border: 1px solid #ddd;
    padding: 15px;
    margin: 15px 0;
    line-height: 1.5;
    font-size: 18px;
    font-weight: bold;
  }
  
  /* Style pour les opérations mathématiques */
  .math-operation {
    font-size: 20px;
    font-family: monospace;
    padding: 5px;
    margin: 5px 0;
  }
  
  /* Style pour mettre en évidence les règles d'arrêt */
  .early-stop-warning {
    background-color: #fff3e0;
    border-left: 4px solid #FF9800;
    padding: 10px;
    margin: 10px 0;
    font-weight: bold;
  }
</style>
```

## Conseils d'implémentation pour EGMA

1. **Règles d'arrêt précoce**: Utiliser `show-if` et `hidden-if` pour implémenter les règles d'arrêt précoce en fonction des réponses aux premières questions.

2. **Chronométrage**: Toujours utiliser `auto-stop="true"` avec `tangy-timed` pour respecter la durée spécifiée.

3. **Validation**: Ajouter l'attribut `required` aux champs importants et fournir des messages d'erreur clairs.

4. **Calcul de scores**: Utiliser des scripts JavaScript pour calculer automatiquement les scores par section.

5. **Formatage des opérations mathématiques**: Utiliser un formatage cohérent pour les opérations (espacement, taille de police) pour améliorer la lisibilité.

6. **Évaluation des stratégies**: Inclure des questions d'observation pour noter si l'enfant utilise ses doigts, manipule des objets, ou fait des calculs écrits.

7. **Feedback visuel**: Utiliser des styles CSS pour différencier les instructions, problèmes et opérations mathématiques.

8. **Organisation des données**: Commencer le formulaire par une section de collecte d'informations démographiques sur l'élève.
