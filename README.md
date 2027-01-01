# Dernier Bastion

Tower defense post-apocalyptique pour téléphone, en vue 3/4 de nuit : un homme seul tient un bastion contre des hordes de zombies. La tour centrale évolue des sacs de sable jusqu'au bastion blindé.

**Jouer :** https://renanmoreau2-create.github.io/jeu-renan/

- Jouable dans le navigateur, installable sur l'écran d'accueil et utilisable sans réseau.
- Un guide pas à pas pour la première partie, puis plus rien : l'aide tient en un écran.
- Un arbre d'évolution unique : on démarre par un nid de mitrailleuse, puis on part en Tir (12 armes, de l'arbalète au lance-roquettes thermobarique), Appui (tours), Génie (pièges) ou Fortification (bunker et modules).
- Tours et pièges uniquement sur des emplacements balisés : on touche un emplacement libre pour construire directement.
- Des hordes : neuf types de zombies, une Abomination toutes les 6 vagues, trois chemins qui s'ouvrent au fil des vagues.
- Une tour ne tire que si quelqu'un la tient. Deux volontaires au départ ; les autres appellent à la radio : vous choisissez qui guider, puis vous le faites courir d'abri en abri pendant l'assaut. Trente et un métiers, seize spécialités de tour, deux postes au bastion.
- Campagne « Apocalypse » : trois missions de 12 à 15 vagues sur trois cartes, étoiles, défis « Génie » (sans tour) et « Arsenal unique ».
- Partie libre : trois difficultés, victoire à la vague 25 puis mode infini, records par carte et par difficulté.
- Après l'arbre, de quoi dépenser : renforts à appeler la nuit (bombe tactique, mercenaires, hélicoptère, napalm...), doctrines sans fin et cartes d'élite.
- Un réseau électrique sur le bastion (groupe électrogène, batteries, panneaux solaires, éolienne, mini-réacteur) pour alimenter bobines Tesla, lasers, canons à plasma et à impulsion ; et des dalles pour poser plus de tours.
- Cartes aléatoires tirées d'un code (TANGO-482) : même code, même terrain, à partager par un lien.
- Un niveau d'alerte : si vous dominez vos nuits, les hordes grossissent et rapportent plus d'insignes, sans plafond pour qui n'est jamais touché ; si le bastion souffre, il retombe (jamais en Cauchemar).
- Cinq décors à l'échelle de l'homme : ville en ruine, neige, désert, forêt, friche.
- Un bac à sable où tout se règle : argent, vague, météo, décor, routes, zombies lâchés à volonté.
- Après une victoire, cinq niveaux de menace cumulables, mieux payés en insignes.
- Aperçu de la prochaine vague, appel anticipé contre une prime, bilan des dégâts par défense, priorité de tir réglable par tour.
- Les hordes attaquent de nuit : éclairage améliorable en 3 niveaux, lampes que les zombies cassent, stress et fatigue des équipes qui font partir des tirs à côté. Le jour revient à la fin de chaque vague.
- Des nuits qui ne se ressemblent pas : pluie, orage, brouillard, pleine lune, gel, hordes à thème, annoncées six nuits à l'avance.
- Au niveau 3, chaque tour choisit définitivement une voie parmi deux. Chaque niveau et chaque voie se voient sur la carte : fortification, arme, fanion.
- Des servants tous différents, qui se tournent vers leur cible, rechargent et tremblent quand le stress monte.
- Vue tactique avant la nuit : ce que les tours couvrent, ce qui sera dans le noir.
- Une seconde chance par partie : reprendre à l'aube avec l'argent gagné (sauf en Cauchemar et au défi du jour).
- Le bastion garde la trace de la partie : dégâts visibles selon ses points de vie, nuits survécues comptées à la craie sur le mur.
- Un bestiaire avec portraits, faiblesses et paliers.
- Un thème musical original, « Les deux soupirs » : calme le jour, tendu la nuit, où les instruments entrent un par un à mesure que la horde approche.
- Du son entièrement synthétisé, avec une ambiance par météo et une horde qui gronde de plus en plus fort. Volumes séparés pour les effets, la musique et l'ambiance ; le jeu s'entend même quand l'iPhone est en mode silencieux (réglable).
- Trois styles visuels : réaliste, encre (roman graphique), thermique (caméra infrarouge).
- Réalisme des armes : chargeurs et rechargement pour l'homme et les tireurs d'élite, surchauffe des mitrailleuses, réservoirs des lance-flammes, mêmes règles pour les armes du bastion, avec jauges sur la carte.
- L'arbre s'ouvre entre deux vagues ; pendant l'assaut, on achète sur la carte ce qui est déjà débloqué.
- Toutes les 3 vagues, une carte de ravitaillement parmi 3. Entre les parties, des insignes à dépenser au Quartier général.
- Cinquante-huit succès, du bronze au platine, avec progression, vignettes et quelques-uns cachés ; et un défi du jour sur une carte neuve, identique pour tous, à partager.
- Un classement façon borne d'arcade : pseudo de dix caractères, dix premiers et votre place, pour le défi du jour et la partie libre. Sans pseudo, rien n'est publié.
- Écran de défaite utile : ce qui a percé, ce qu'il manquait, et « Rejouer » en un appui.
- L'arbre débloque, la carte améliore : défenses et bastion se gèrent en les touchant. Les entrées des routes annoncent la prochaine vague.
- Sauvegarde automatique sur l'appareil entre deux vagues, une par mode. Un code permet d'emporter toute sa progression sur un autre appareil.

Laboratoire (prototype séparé, `labo.html`, sous « Prototypes » à l'accueil) : défenses posées librement, horde qui s'accumule, pousse, déborde sur les tours voisines et escalade les murs. Reprise à la dernière vague de contrôle en gardant l'argent.

Version VR (`vr.html`, sous « Prototypes » à l'accueil) : sur Meta Quest, dans le navigateur du casque, vous êtes l'homme sur le toit du bastion. Vous visez et tirez vous-même (4 armes), la lampe torche à la main gauche ; de jour, une table de commandement achète armes et tours. Jouable aussi à l'ordinateur.

Fichiers :
- `index.html` : le jeu complet, sans dépendance. Les valeurs d'équilibrage sont en tête du script.
- `labo.html` : le prototype « la horde qui pousse ».
- `vr.html`, `vr/jeu-vr.js` : la version VR ; source dans `vr/src/main.js`, compilation avec `vr/build.sh` (three.js et esbuild).
- `manifest.webmanifest`, `sw.js`, `icones/` : installation et jeu hors ligne.
- `serveur/` : le classement en ligne (une fonction Vercel et une base Redis), avec son mode d'emploi.
- `tests/` : vérifications automatiques et outils de calibrage (Python, Playwright, Chrome). `python3 tests/regression.py` lance tout, `node tests/serveur.js` vérifie le classement ; `tests/courbe.py`, `tests/bilan.py` et `tests/profils.py` mesurent la difficulté.
- `DESIGN.md` : document de conception et sources.
