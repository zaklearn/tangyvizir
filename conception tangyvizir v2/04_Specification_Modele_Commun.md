# Spécification du modèle commun

**Date :** 17/12/2026  
**Statut :** proposition pour revue — spécification à développer, non implémentée.  
**Périmètre :** adaptation de TangyVizir pour les tests EGRA et EGMA, observations, questionnaires et documents mixtes, en arabe, français ou anglais.

## 1. Objet et autorité des contenus

Le modèle commun décrit un instrument complet dans son ordre de passation. Il relie chaque contenu du DOCX original à sa représentation dans le gabarit et dans le formulaire. La famille générale du document ne limite pas les éléments disponibles : un test peut contenir des grilles, du texte, des questions à choix multiples et des observations.

Le DOCX original demeure la référence documentaire. Le modèle contient sa transcription structurée et les interprétations explicites nécessaires à l’exécution. Le HTML est produit à partir de ce modèle. Une correction validée doit être enregistrée avec sa justification et sa provenance ; elle ne remplace jamais silencieusement le contenu original.

## 2. Objets à spécifier

Les noms suivants constituent un contrat de conception. Leur schéma formel et leurs validations restent à développer.

| Objet | Contenu et contraintes |
|---|---|
| Instrument | Identifiant stable, titre, familles présentes, langues, ordre des sections et état global. |
| Source | Fichier original, empreinte, révision et inventaire des blocs ; repères XML et repères dans le rendu lorsqu’ils sont disponibles. |
| Bloc source | Texte exact ou ressource, position, type, liens vers les éléments produits et état de traitement. Les relations des tableaux imbriqués sont conservées. |
| Section | Identifiant technique, titre, consignes, langue et direction d’affichage, éléments ordonnés et règles de navigation. |
| Élément | Rôle, type de réponse éventuel, code source, nom technique, texte, références sources et paramètres applicables. |
| Option | Code original conservé comme chaîne, libellé exact, ordre et éventuelle exclusivité explicitement établie. |
| Règle | Dépendances, opérateur, valeurs, effet attendu, justification et référence au passage source. |
| Ressource et version | Images, listes de localisation et autres fichiers requis ; versions du schéma, du référentiel, du générateur et de la configuration IA. |

Les rôles distinguent notamment titre, consigne, stimulus, question, groupe et information. Un intitulé parent reste conservé sans être compté automatiquement comme une question ni transformé en champ obligatoire. Une langue et une direction peuvent être précisées par bloc lorsque le document est bilingue.

## 3. Conservation et traçabilité

L’inventaire doit couvrir les paragraphes, cellules, tableaux imbriqués, notes, en-têtes, pieds de page et ressources présents. Les zones non interprétables restent signalées et conservées. Le contrôle confronte cet inventaire au DOCX original et à son rendu visuel : un comptage effectué uniquement sur le résultat d’extraction ne prouve pas son exhaustivité.

Les textes, accents, diacritiques arabes, espaces significatifs, codes de réponses et ordre des stimuli sont conservés. Une comparaison Unicode normalisée peut aider à reconnaître deux graphies équivalentes ; elle ne doit pas réécrire la source. La segmentation d’un passage en items doit rester traçable et être vérifiée séparément du simple nombre de mots.

Les identifiants techniques doivent être uniques. Ils restent distincts des codes source, dont la casse et la valeur sont préservées. Une table de correspondance explicite relie les deux. Aucun filtrage automatique ne supprime « sans réponse », « ne sait pas », « autre » ou les instructions répétées.

## 4. Règles fonctionnelles

Les conditions sont exprimées sous une forme structurée avant leur traduction en expressions TangyForm. Le contrat distingue valeur unique et liste de valeurs, visibilité et saut, obligation et validation. Toute dépendance doit désigner un élément existant.

Une sélection « exactement trois » impose un minimum et un maximum de trois ; « au maximum trois » fixe seulement une borne supérieure. Le caractère obligatoire se déduit d’une instruction ou d’une décision explicite. Il ne résulte pas automatiquement du type de composant.

Pour les épreuves, le modèle décrit durée et unité, déclenchement, arrêt, reprise éventuelle, ordre des items, notation et conditions d’accès aux questions suivantes. Nombre d’items tentés et nombre d’items corrects sont deux informations distinctes. Aucune durée, règle d’arrêt ou formule de score ne doit être inventée quand la source ne la définit pas.

## 5. Exemple minimal vérifiable

Le questionnaire élève fourni, `Questionnaire_Élève_TUN EGRA 2025 _281125.docx`, comporte pour **S7** les codes **1, 2, 4 et 999**. Le fragment suivant illustre leur conservation dans le futur contrat :

```json
{
  "code_source": "S7",
  "codes_reponses_source": ["1", "2", "4", "999"]
}
```

Ce fragment ne constitue pas un instrument générable. Les libellés exacts, le type et les repères de provenance doivent être repris du fichier. Il montre une contrainte précise : les positions des options ne doivent pas devenir de nouveaux codes 1, 2, 3 et 4.

## 6. États et livrables

Chaque élément peut être conservé, structuré, à clarifier ou techniquement non pris en charge. Une ambiguïté de protocole et une limite du générateur sont distinguées. Le dossier reste consultable ; un point critique ouvert empêche seulement de déclarer l’instrument validé. Aucun remplacement silencieux par une question texte n’est admis.

Le modèle produit les deux livrables de revue demandés : **gabarit DOCX** et **prompt MD structuré**. Il alimente également le **HTML TangyForm** et ses ressources. Une même révision lie ces sorties ; toute correction du modèle entraîne leur régénération. Sa sérialisation technique peut être interne ou jointe au MD, sans créer une seconde description concurrente.

Le catalogue de génération doit être documenté à partir de [tangy-form v4.48.2](https://github.com/Tangerine-Community/tangy-form/tree/v4.48.2) et de [Tangerine v3.32.1](https://github.com/Tangerine-Community/Tangerine/tree/v3.32.1). La version réellement exécutée lors de la recette doit être relevée séparément.
