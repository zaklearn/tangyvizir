#!/bin/bash
# Lance les 5 applications et la page d'accueil. Si l'une s'arrête, le conteneur s'arrête et Docker le relance.
set -u
appli() { (cd "/srv/apps/$1" && exec streamlit run app.py --server.port "$2" --server.baseUrlPath "$3") & }
appli datavizir_egra_egma      8501 egra
appli datavizir_pupilcard      8502 pupilcard
appli datavizir_contextual     8503 contextual
appli datavizir_tangy_egraegma 8504 tangy-egra
appli datavizir_tangy_qobs     8505 tangy_qobs_app
python -m http.server 8500 --bind 0.0.0.0 --directory /srv/accueil &
trap 'kill $(jobs -p) 2>/dev/null; wait; exit 0' TERM INT
wait -n
echo "Une application s'est arrêtée : redémarrage du conteneur" >&2
kill $(jobs -p) 2>/dev/null; exit 1
