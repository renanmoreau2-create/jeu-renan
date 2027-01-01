# Classement en ligne de Dernier Bastion

Une seule fonction, `api/scores.js`, hébergée sur Vercel, et une base Redis (Upstash) reliée au projet.

En ligne : `https://dernier-bastion-scores.vercel.app/api/scores`. Vercel construit ce service depuis le dépôt `dernier-bastion-scores`, une copie de ce dossier faite à l'installation : une modification faite ici doit y être reportée.

[Installer sur Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Frenanmoreau2-create%2Fjeu-renan%2Ftree%2Fmain%2Fserveur&project-name=dernier-bastion-scores&repository-name=dernier-bastion-scores&env=CLE_GERANT&envDescription=Mot%20de%20passe%20de%20g%C3%A9rant%2C%20%C3%A0%20inventer%20%3A%20il%20sert%20%C3%A0%20effacer%20une%20ligne%20du%20classement.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22upstash%22%2C%22productSlug%22%3A%22upstash-kv%22%2C%22protocol%22%3A%22storage%22%7D%5D)

- `GET /api/scores?b=normal` : les dix meilleurs. Tableaux : `facile`, `normal`, `cauchemar`, et `j-AAAA-MM-JJ` pour un défi du jour. Avec `&n=PSEUDO&i=appareil`, la place de ce joueur.
- `POST /api/scores` : `{ b, n, i, v, k }`, soit tableau, pseudo, numéro tiré au hasard sur l'appareil, vague atteinte, zombies abattus. Seul le meilleur score d'un pseudo sur un appareil est gardé.
- `POST /api/scores` avec `{ act: "retrait", n, i, j }` : un joueur efface ses propres lignes.
- `GET /api/scores?sante=1` : la base répond-elle ?

**Ce qui est gardé** : pseudo, score, et un numéro tiré au hasard par le jeu. Ni adresse, ni courriel. Un défi du jour s'efface au bout de 60 jours.

**Contre la triche** : le jeu envoie le même nombre de zombies à tout le monde, donc un score dont la vague et les zombies ne vont pas ensemble est refusé. Quelqu'un qui connaît le code peut tout de même fabriquer un score crédible : le gérant peut alors l'effacer.

**Gérant** : la variable `CLE_GERANT` du projet Vercel est le mot de passe qui permet d'effacer une ligne, depuis le classement du jeu.

Essais : `node tests/serveur.js` à la racine du dépôt ; `node tests/serveur_local.js` lance le service avec une base imitée.
