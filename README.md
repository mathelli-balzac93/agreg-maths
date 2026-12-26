# Agrég interne · écrit 2027

Appli de révision de l'écrit de l'agrégation interne de mathématiques : QCM, vrai ou faux et énoncés à trous, corrigés automatiquement, sur 20 chapitres du programme.

En ligne : https://mathelli-balzac93.github.io/agreg-maths/

- `src/*.txt` : les questions, un fichier par chapitre (format décrit en tête de `build.py`).
- `src/annales/*.txt` : les annales guidées (énoncé, exemple concret, rappel de cours, rédaction, rapport du jury), un fichier par épreuve.
- `python3 build.py` régénère `data/chapitres.json` et `data/annales.json`.
- Après une mise à jour, changer le numéro de version `V` dans `sw.js`.
- L'appli fonctionne hors ligne une fois ouverte (service worker), et s'installe sur l'écran d'accueil.
