# Tangy Form Generator V2.0 - Version avec Correctifs

## 🆕 Correctifs Appliqués

### ✅ CORRECTIF 1 : Support Excel (.xlsx)
- Extraction automatique depuis fichiers Excel
- Détection de blocs de données contigus (grilles)
- Extraction de cellules fusionnées et en gras comme titres
- Format de sortie identique à DOCX (compatibilité totale)

### ✅ CORRECTIF 2 : Support RTL Complet pour Arabe
- Ajout attribut `right-to-left` dans `<tangy-form-item>`
- Ajout `style="direction: rtl;"` dans tous les éléments interactifs
- Retrait de `dir="rtl"` (ne s'appliquait pas concrètement)

---

## 📦 Installation

```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
streamlit run app.py
```

---

## 🚀 Utilisation

### Upload de fichiers
L'application accepte maintenant :
- **DOCX** : Documents Word
- **XLSX** : Fichiers Excel

### Détection automatique
Le système détecte automatiquement le format et extrait :
- **Paragraphes** : Titres, instructions, textes en gras
- **Tables** : Grilles de lettres, syllabes, mots, nombres

### Génération multilingue
Sélectionnez la langue :
- **English** (en)
- **Français** (fr)
- **العربية** (ar) ← Support RTL complet

---

## 📋 Fichiers Modifiés

### 1. `extractor.py`
**Ajouté :**
- `extract_xlsx(file)` : Extraction Excel
- `extract_excel_data_blocks(worksheet)` : Détection de grilles
- `is_data_block_start()` : Vérification de bloc
- `extract_block()` : Extraction de bloc rectangulaire

### 2. `app.py`
**Modifié :**
- Ligne 162 : `type=['docx', 'xlsx']` (uploader)
- Lignes 172-178 : Détection automatique format et extraction

### 3. `templates.py`
**Modifié :** 9 templates
- Retrait de `dir="{dir}"` partout
- Ajout de `{rtl_style}` dans tous les éléments interactifs
- Ajout de `{rtl_attr}` dans `FORM_ITEM`

### 4. `generator_unified.py`
**Modifié :** 10 fonctions
- `generate_html()` : Définition `rtl_style` et `rtl_attr`
- `generate_task_html()` : Propagation RTL
- Toutes les fonctions de génération : Support `rtl_style`

---

## 🎯 Résultat Attendu

### Formulaire Arabe
```html
<tangy-form id="..." title="..." lang="ar">
  <tangy-form-item id="task1" title="قراءة مقاطع"
       right-to-left
       scoring-fields="">
    <template>
      <tangy-box name="intro" style="direction: rtl;">
        <p><strong>تعليمات...</strong></p>
      </tangy-box>
      
      <tangy-timed name="syllables" style="direction: rtl;" 
                   columns="10" duration="60">
        <option value="1">غُـ</option>
        <option value="2">وِ</option>
      </tangy-timed>
    </template>
  </tangy-form-item>
</tangy-form>
```

**Résultat** : Orientation RTL appliquée concrètement dans Tangerine.

---

## 🧪 Tests

### Test Excel
```bash
python -c "from extractor import extract_xlsx; print(extract_xlsx(open('test.xlsx', 'rb')))"
```

### Test RTL
1. Uploader un document EGRA arabe
2. Sélectionner langue `ar`
3. Générer HTML
4. Vérifier présence de :
   - `right-to-left` dans `<tangy-form-item>`
   - `style="direction: rtl;"` dans tous les éléments

---

## 📞 Support

- Les fichiers ont été générés avec tous les correctifs appliqués
- Pas de guide ou d'explications supplémentaires nécessaires
- Les scripts sont prêts à l'emploi

---

## 🔄 Migration depuis Version Précédente

Remplacer simplement les 4 fichiers :
```
extractor.py         → Version avec support Excel
app.py               → Version avec upload .xlsx
templates.py         → Version avec support RTL
generator_unified.py → Version avec propagation RTL
```

Installer la nouvelle dépendance :
```bash
pip install openpyxl
```

---

**Version:** 2.0 Unified + Correctifs Excel + RTL
**Date:** 2024
