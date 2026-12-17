Conception et modélisation de l'application Word to Tangerine Converter
Voici une conception simplifiée mais complète pour notre application de conversion de documents Word en formulaires Tangerine RTI.
1. Architecture globale
L'architecture suivra un modèle en couches:
┌─────────────────────────────────────────────────┐
│                Interface Utilisateur             │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────┐
│            Gestionnaire de Documents             │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────┐
│             Analyseur de Document                │
│  ┌──────────────┐   ┌────────────┐  ┌─────────┐ │
│  │Extracteur de │   │Classifieur │  │Extracteur│ │
│  │  Structure   │-->│ de Question│->│d'Options │ │
│  └──────────────┘   └────────────┘  └─────────┘ │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────┐
│            Générateur de Formulaires             │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────┐
│            Gestionnaire de Sortie                │
└─────────────────────────────────────────────────┘
2. Composants principaux
2.1 Interface Utilisateur (UI)

Interface Web Streamlit

Zone de téléchargement de fichiers
Paramètres de configuration
Prévisualisation du résultat
Boutons d'action (traiter, télécharger)
Mode édition manuelle (optionnel)



2.2 Gestionnaire de Documents

Adaptateur de Format

Gestion des fichiers DOCX, DOC, PDF
Extraction de texte avec formatage


Stockage Temporaire

Cache des documents traités



2.3 Analyseur de Document

Extracteur de Structure

Identification des sections/titres
Reconnaissance de la hiérarchie


Classifieur de Question

Détection de type de question
Analyse de formatage et contexte


Extracteur d'Options

Détection des options de réponse
Identification des réponses correctes



2.4 Générateur de Formulaires

Bibliothèque de Composants

Modèles de composants Tangerine
Règles de formatage et validation


Assembleur de Formulaire

Organisation en sections
Génération d'identifiants et attributs
Validation de structure



2.5 Gestionnaire de Sortie

Formatter XML

Génération du code XML final
Indentation et formatage


Export Manager

Téléchargement du fichier
Options de format (XML, HTML)



3. Modèles de données
3.1 Document
pythonclass Document:
    id: str                      # Identifiant unique
    filename: str                # Nom du fichier original
    content: str                 # Contenu texte brut
    formatted_content: List[FormatNode]  # Contenu avec formatage
    language: str                # Langue détectée
    sections: List[Section]      # Sections identifiées
    metadata: Dict               # Métadonnées (auteur, date, etc.)
3.2 FormatNode
pythonclass FormatNode:
    text: str                    # Texte du nœud
    bold: bool                   # Texte en gras
    italic: bool                 # Texte en italique
    underline: bool              # Texte souligné
    level: int                   # Niveau hiérarchique (titres)
    indent: int                  # Niveau d'indentation
    position: Tuple[int, int]    # Position (début, fin) dans le document
3.3 Section
pythonclass Section:
    id: str                      # Identifiant unique
    title: str                   # Titre de la section
    level: int                   # Niveau hiérarchique
    content: List[FormatNode]    # Contenu de la section
    questions: List[Question]    # Questions dans cette section
3.4 Question
pythonclass Question:
    id: str                      # Identifiant unique
    number: int                  # Numéro de la question
    text: str                    # Texte de la question
    type: str                    # Type de question (multiple_choice, etc.)
    options: List[Option]        # Options de réponse
    hint: str                    # Texte d'indice
    required: bool               # Question obligatoire
    section_id: str              # ID de la section parente
    metadata: Dict               # Métadonnées supplémentaires
3.5 Option
pythonclass Option:
    id: str                      # Identifiant unique
    value: str                   # Valeur de l'option (A, B, C, etc.)
    text: str                    # Texte de l'option
    correct: bool                # Option correcte?
    question_id: str             # ID de la question parente
3.6 TangerineComponent
pythonclass TangerineComponent:
    type: str                    # Type de composant
    xml_template: str            # Modèle XML
    option_template: str         # Modèle d'option (si applicable)
    detection_patterns: List[str] # Motifs de détection
    attributes: Dict             # Attributs spécifiques
    validation_rules: Dict       # Règles de validation
3.7 FormOutput
pythonclass FormOutput:
    id: str                      # Identifiant unique du formulaire
    title: str                   # Titre du formulaire
    form_type: str               # Type de formulaire (EGRA, EGMA, etc.)
    language: str                # Langue du formulaire
    grade: str                   # Niveau scolaire
    sections: List[Dict]         # Sections avec leurs questions
    xml_content: str             # Contenu XML généré
    metadata: Dict               # Métadonnées (auteur, date, etc.)
4. Dictionnaire de composants Tangerine
pythonTANGERINE_COMPONENTS = {
    "multiple_choice": {
        "class": "tangy-radio-buttons",
        "attributes": ["name", "question-number", "label", "hint-text", "required"],
        "child_elements": ["option"],
        "detection_patterns": ["choose", "select", "circle", "A)", "B)", "C)"]
    },
    "checkbox": {
        "class": "tangy-checkbox",
        "attributes": ["name", "question-number", "label", "hint-text", "required"],
        "child_elements": [],
        "detection_patterns": ["check all", "select all", "mark all"]
    },
    "text_input": {
        "class": "tangy-input",
        "attributes": ["name", "question-number", "label", "hint-text", "type", "required"],
        "child_elements": [],
        "detection_patterns": ["write", "fill in", "enter"]
    },
    "number_input": {
        "class": "tangy-input",
        "attributes": ["name", "question-number", "label", "hint-text", "type=number", "required"],
        "child_elements": [],
        "detection_patterns": ["enter number", "how many", "count"]
    },
    "timed_grid": {
        "class": "tangy-timed",
        "attributes": ["name", "columns", "duration", "auto-stop"],
        "child_elements": ["option"],
        "detection_patterns": ["timed", "grid", "word list", "reading fluency"]
    },
    "instructions": {
        "class": "tangy-box",
        "attributes": ["name"],
        "child_elements": [],
        "detection_patterns": ["instructions", "read the following", "note"]
    },
    "location": {
        "class": "tangy-location",
        "attributes": ["name", "question-number", "label", "hint-text", "show-levels"],
        "child_elements": [],
        "detection_patterns": ["location", "select location", "school"]
    }
}
5. Fonctions principales
python# Gestionnaire de Documents
def extract_document_content(file): ...
def detect_document_language(content): ...
def extract_formatting(document): ...

# Analyseur de Document
def identify_sections(document): ...
def detect_questions(section): ...
def classify_question_type(question, context): ...
def extract_options(question, context): ...
def identify_correct_answers(question, options): ...

# Générateur de Formulaires
def generate_component_xml(component_type, data): ...
def assemble_form_sections(sections): ...
def generate_full_form(document, config): ...
def validate_form_structure(form): ...

# Gestionnaire de Sortie
def format_xml_output(form): ...
def save_form_to_file(form, format="xml"): ...
6. Flux de traitement

Téléchargement et préparation

L'utilisateur télécharge un document
Le système extrait le contenu et le formatage
La langue est détectée automatiquement


Analyse structurelle

Identification des sections principales
Détection de la hiérarchie du document
Reconnaissance des patterns d'organisation


Analyse des questions

Détection des questions dans chaque section
Classification du type de chaque question
Extraction des options de réponse
Identification des réponses correctes


Génération du formulaire

Création de composants Tangerine pour chaque question
Assemblage des sections avec leurs questions
Génération des attributs (name, hint-text, etc.)
Organisation logique de la structure


Validation et sortie

Vérification de la structure XML
Formatage et indentation
Prévisualisation dans l'interface
Export du formulaire final



7. Interface utilisateur
7.1 Page principale
┌─────────────────────────────────────────────────────────┐
│ Word to Tangerine RTI Form Converter                    │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Upload Document                                     │ │
│ │ [Choose a Word document]     [Browse]               │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Form Configuration                                  │ │
│ │                                                     │ │
│ │ Form Type:  [EGRA ▼]                               │ │
│ │ Language:   [English ▼]                            │ │
│ │ Grade:      [Group 5 ▼]                            │ │
│ │                                                     │ │
│ │ Processing Method: ○ Direct  ● AI-assisted         │ │
│ │                                                     │ │
│ │ Advanced Options: [+]                              │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ [Process Document]                                      │
└─────────────────────────────────────────────────────────┘
7.2 Résultats et prévisualisation
┌─────────────────────────────────────────────────────────┐
│ Processing Results                                       │
│                                                         │
│ ✓ Document processed successfully!                      │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Document Analysis                                   │ │
│ │                                                     │ │
│ │ • Detected 4 sections and 32 questions              │ │
│ │ • Language: English                                 │ │
│ │ • Question types: 28 multiple choice, 4 other       │ │
│ │ [View Details]                                      │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Generated Tangerine RTI Form                        │ │
│ │                                                     │ │
│ │ <tangy-form id="form-z9r23gw5" title="EGMA_MATH... │ │
│ │ ...                                                 │ │
│ │                                                     │ │
│ │ [Copy XML]  [Download XML]                          │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ [Process Another Document]                              │
└─────────────────────────────────────────────────────────┘
8. Configuration et paramètres
pythonDEFAULT_CONFIG = {
    "form_types": ["EGRA", "EGMA", "Custom"],
    "languages": ["English", "Nederlands (Dutch)", "Français", "Español", "Auto-detect"],
    "grades": ["Group 3", "Group 4", "Group 5", "Group 6", "Custom"],
    "processing_methods": ["Direct", "AI-assisted"],
    "component_defaults": {
        "multiple_choice": {
            "add_no_response": True,
            "option_prefix_format": "{letter}) "
        },
        "timed_grid": {
            "duration": 60,
            "auto_stop": 5,
            "columns": 5
        }
    },
    "naming_conventions": {
        "EGRA": {
            "hint_prefix": {
                "letter_knowledge": "lk",
                "reading_comp": "rc",
                "listening_comp": "lc"
            }
        },
        "EGMA": {
            "hint_prefix": {
                "number_identification": "ni", 
                "quantity_discrimination": "qd",
                "missing_number": "mn",
                "addition": "a",
                "subtraction": "s"
            }
        }
    }
}