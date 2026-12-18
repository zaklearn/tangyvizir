# TangyVizir 1.0 (sans IA)

https://tangyvizir.hbnfactory.cloud : les 5 applications DataVizir (Streamlit) de github.com/zaklearn/tangyvizir, commit 1c46985.
Mis en service le 17/12/2026. Projet Compose `hbn-tangyvizir`, conteneur `tangyvizir`, image `tangyvizir:1.0.0-1c46985`.

| Adresse | Application |
|---|---|
| `/` | Page d'accueil (5 cartes) |
| `/egra/` | datavizir_egra_egma |
| `/pupilcard/` | datavizir_pupilcard |
| `/contextual/` | datavizir_contextual |
| `/tangy-egra/` | datavizir_tangy_egraegma |
| `/tangy_qobs_app/` | datavizir_tangy_qobs |

- Traefik (hbn-core-proxy) remplace le Nginx d'origine : HTTPS Let's Encrypt, en-têtes `hbn-secure-headers`, aucun port publié.
- **Sans IA** : torch, transformers, anthropic et google-generativeai ne sont pas installés ; aucun modèle n'est téléchargé. Seule modification du code, faite à la construction : l'import Gemini de `datavizir_egra_egma/analyse2.py` est neutralisé. L'IA viendra dans une mise à jour ultérieure.
- Écartés : datavizir_sample, les 3 outils Tangerine (extracteur, générateur, convertisseur), le dossier de conception V2 et tout ce qui concerne SESA.
- Aucune donnée conservée : journaux et fichiers temporaires vivent dans le conteneur et disparaissent quand il est recréé.
- Versions installées : `versions.txt`. Plafond mémoire : 1 Gio.

Commandes, depuis ce dossier :
- État : `docker ps --filter name=tangyvizir` et `docker logs --tail 50 tangyvizir`
- Redémarrer : `docker compose restart`
- Nouvelle version : mettre à jour `apps/`, changer l'étiquette `image:` dans `compose.yaml`, puis `docker compose build` et `docker compose up -d`
- Éviter `docker compose down` : l'image, n'étant plus utilisée, serait effacée par le nettoyage Docker de la nuit (cron Hostinger).
