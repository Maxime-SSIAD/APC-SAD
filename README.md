# APC — Soins à domicile

Site statique (HTML pur, aucun serveur) qui rassemble les pages du projet APC.

## Les pages

| Fichier | Contenu |
| --- | --- |
| `index.html` | L'accueil : liste les pages HTML du dépôt, lues depuis `versions.txt`. |
| `Droits du patient Décembre 2026.html` | Édition 1 — le mini-jeu APC : 10 situations, 9 pôles, récap' et envoi du score par mail. |
| `versions.txt` | La liste affichée par l'accueil (`fichier\|titre\|description\|tags\|date\|taille`). |

Le mini-jeu est stocké encodé en base64 (`document.write(atob(...))`) : il s'ouvre
normalement dans un navigateur, il faut juste le décoder pour en lire le source.

## Déploiement sur Vercel

1. [vercel.com](https://vercel.com) → **Add New… → Project** → importer `Maxime-SSIAD/APC-SAD`.
2. Framework Preset : **Other**. Build Command : *vide*. Output Directory : `.` (la racine). `vercel.json` le fixe déjà — c'est le premier réglage à vérifier si le site renvoie 404.
3. **Deploy**. Chaque push sur `main` redéploie automatiquement.

`vercel.json` sert `versions.txt` sans cache et ajoute deux en-têtes de sécurité.
Aucune variable d'environnement n'est nécessaire.

## Mettre à jour la liste

`.github/workflows/versions.yml` lance `.github/make-versions.py` à chaque push qui
touche une page `.html`, puis commite `versions.txt` si son contenu a changé.

Pour ajouter une page : déposer le fichier `.html` à la racine et pousser — elle
apparaît toute seule sur l'accueil. Pour un titre, une description ou des tags
soignés, compléter `PRESENTATION` dans `.github/make-versions.py` (les balises
`<title>`, `<meta name="description">` et `<meta name="keywords">` servent de
valeurs par défaut).
