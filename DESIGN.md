# DERNIER BASTION — document de conception (V6.3)

Tower defense post-apocalyptique. Un homme seul tient un bastion central contre des hordes de zombies qui arrivent par plusieurs chemins. Toute la progression passe par **un arbre d'évolution unique** : armes de l'homme, tours, pièges et bunker.

Titre provisoire. Toutes les valeurs d'équilibrage sont regroupées en tête du script de `index.html` (WEAPONS, DEF, MODULES, BUNKER_LV, ZT, TREE, UNLOCK_COST).

---

## 1. Boucle de jeu

1. **Préparation** (pas de chrono) : développer l'arbre d'évolution, poser des défenses, réparer le bunker.
2. **Vague** : les zombies sortent des bords de la carte et suivent les chemins jusqu'au bunker. L'homme tire automatiquement sur la cible la plus avancée. Un appui sur un zombie force la cible.
3. **Récompense** : chaque zombie tué rapporte de l'argent, plus une prime de fin de vague.
4. **Escalade** : plus de zombies, plus résistants, plus variés, et de nouveaux chemins s'ouvrent.
5. **Victoire** : tenir la vague 25 (V2.1, auparavant 40). La partie peut continuer en mode infini.
6. **Défaite** : les points de vie du bunker tombent à zéro. Le record est conservé par difficulté, et la partie est sauvegardée à chaque début de préparation.

Choix de conception (référence : boucle classique du genre et principes de Defender's Quest) :
- **Pas de défilement** : toute la carte tient sur l'écran du téléphone.
- **Information totale** : l'ouverture des chemins est annoncée à l'avance, et les chemins encore fermés restent visibles en grisé.
- **Pas de spirale de défaite** : la prime de fin de vague est garantie, même si des zombies ont atteint le bunker.

## 2. Carte et chemins

Grille de 9 × 13 cases, bunker au centre.

| Chemin | Entrée | Longueur | Ouverture |
|---|---|---|---|
| Nord | bord haut | 14 cases, en S | vague 1 |
| Sud | bord bas | 14 cases, en S | vague 4 |
| Est | bord droit, en bas | 10 cases, flanc court | vague 9 |

- Les **pièges** (barbelés, mines, fossés) se posent n'importe où **sur** le chemin.
- Les **tours** se posent **uniquement sur 10 emplacements balisés** (plateformes en béton) : 4 sur le chemin Nord, 3 sur le Sud, 2 sur l'Est et 1 au pied du bunker. Placer une tour devient un choix tactique : quel type sur quel emplacement, et lequel garder libre pour plus tard.
- Le chemin Est est volontairement court : c'est une brèche de fin de partie qui oblige à réorganiser la défense.

## 2 bis. Changements V1.4 (retours de Renan après une partie jusqu'à la vague 40)

**Emplacements limités pour les pièges aussi.** Les pièges ne se posent plus que sur 13 cases peintes sur la route, aux virages et aux abords du bastion. Les tours gardent leurs 10 emplacements balisés.

**Améliorations une à une.** L'arbre débloque les options : chaque défense a deux nœuds, niveau II et niveau III (par exemple mitrailleuse jumelée, puis mitrailleuse lourde 12,7). Ensuite, chaque défense posée s'améliore individuellement : on la touche sur la carte, puis « Améliorer celle-ci ». On peut ainsi ne faire évoluer que la mitrailleuse la mieux placée. Les prérequis qui demandaient un niveau de nid (mitrailleuse légère, mitrailleuse 12,7 du bunker) pointent désormais vers ces nœuds d'option.

**Armes de l'homme simplifiées.** Chaque arme a 3 améliorations uniques, au lieu de 3 × 5 :

| Amélioration | Effet |
|---|---|
| Cadence | +50 % de tirs par seconde |
| Puissance | +80 % de dégâts |
| Zone | balles : traversent 2 cibles de plus ; fusil à pompe : +3 plombs ; explosifs : rayon +40 % ; lance-flammes : cône +35 % |

**Bonus à recharge.** Ils se débloquent dans l'arbre, ont 3 rangs chacun et se déclenchent pendant une vague avec les boutons ronds à droite de la carte.

| Bonus | Branche de l'arbre | Effet | Rang 1 | Rang 2 | Rang 3 |
|---|---|---|---|---|---|
| Super tir | Tir, sous le pistolet | Multiplie les dégâts de l'arme de l'homme | ×4 pendant 3 s, recharge 180 s | ×5 pendant 4 s | ×6 pendant 5 s, recharge 120 s |
| Frappe d'artillerie | Appui, sous le mortier | On touche une zone, des obus y tombent | 6 obus | 9 obus | 12 obus |
| Réparation d'urgence | Fortification, sous le double muret | Rend une part des PV du bastion | 30 % | 45 % | 60 % |

**Directeur de vagues** (même principe que l'« AI Director » de Left 4 Dead). Il remplace la courbe fixe qui rendait le jeu trop facile puis infranchissable vers la vague 40.

1. **Puissance de feu** : estimée au début de chaque vague. On compte la meilleure arme de l'homme, plus toutes les tours, pièges et modules posés. Elle est affichée dans l'onglet Construire.
2. **Budget de la horde** : le total de PV de la horde est proportionnel à la puissance de feu (exposant 0,9), avec une lente montée dans le temps (+5 % par vague). Ce budget est réparti entre les zombies. Plus de zombies, c'est donc plus de zombies chacun moins résistants : l'effet horde est conservé, sans mur.
3. **Mesure après la vague** : le directeur regarde jusqu'où les zombies sont arrivés avant de mourir, et les dégâts subis par le bastion. Son objectif est que les zombies parcourent environ 60 % de la route avant de mourir, et que le bastion encaisse quelques dégâts réguliers.
   - **Défense trop confortable** : la horde suivante grossit, de 12 % au plus par vague.
   - **Trop de casse** : elle diminue franchement.
4. **Pas de partie infinie** : le répit ne descend jamais sous 80 % de la pression maximale déjà atteinte. La menace finit toujours par gagner, progressivement.

**Pourquoi pas un suivi total de la puissance de feu ?** Si la menace suivait la puissance à 100 %, chaque achat serait annulé aussitôt et la progression perdrait son sens. C'est pourquoi l'exposant est inférieur à 1 et la correction est bornée.

**Autres ajustements :**
- **Abomination allégée** (1 200 PV de base, 40 dégâts) : en simulation, chaque boss était un mur soudain.
- **Sauvegarde v4** : les anciennes sauvegardes ne sont pas reprises.

**Calibrage V1.4.** Trois profils de joueur automatique : équilibré, armes d'abord, génie d'abord. Les bonus sont utilisés automatiquement.
- **Fin de partie** : entre les vagues 30 et 70 selon le profil et la composition des hordes, avec une médiane d'environ 50.
- **Pertes** : elles apparaissent vers la vague 20, puis montent par paliers modérés.
- **Limite** : les joueurs automatiques jouent parfaitement. Un humain prendra des dégâts plus tôt, et le directeur l'accompagnera en conséquence.

## 2 novovicies. Changement V6.3 : images qui disparaissaient, défis de campagne, succès (jeu 2D)

**Demandes de Renan** : « Il y a des bugs graphiques, disparition de zombies, plus aucun bâtiment sur la carte, impossible de cliquer sur les menus. » « Il y a des demandes de mission où il faut n'utiliser qu'un type de tour. Or on ne peut pas car il faut débloquer celle d'avant. Il faut ajouter de nouveaux succès comme dans Steam. »

### Mémoire des images
Le jeu peint ses images lui-même et les garde. Chaque silhouette en fabriquait deux à quatre de travail, abandonnées sans être rendues, et toutes gardaient de larges bords vides. Un téléphone n'accorde qu'une quantité limitée de mémoire à ces images ; au-delà, les nouvelles sortent vides, et un menu qui en fabrique une échoue. En refusant toute nouvelle image à l'ancienne version, on retrouve exactement la panne décrite.

| Mesure (téléphone, somme des images jamais rendues) | Avant | Après |
|---|---|---|
| Accueil, dix secondes | 236 Mo | 93 Mo |
| Deux cartes, zooms | 272 Mo | 85 Mo |
| Vague 18 après des zooms, images en service | 207 Mo | 109 Mo |

- Images de travail réutilisées (`brouillon`), images abandonnées rendues aussitôt (`rendre`).
- Images découpées au plus juste : table `BOITE` pour les zombies, mesure à la fabrication pour les tours et le décor.
- Ménage deux fois par seconde : les images agrandies du zoom partent après vingt secondes sans servir ; au-delà du budget, les plus anciennes d'abord.
- Deux images témoins sont relues toutes les quatre secondes et au retour au premier plan : si elles reviennent vides, tout est repeint.
- L'image suivante est demandée avant de dessiner, et chaque objet est dessiné à part : une erreur est signalée une fois et n'arrête plus rien.
- Ce qui est hors de l'écran n'est plus dessiné. Si l'appareil peine (moins de 24 images par seconde), les effets lourds s'effacent un cran à la fois, puis reviennent.
- Un appui sur la carte ne déclenche plus un bouton apparu sous le doigt, et un geste interrompu ne bloque plus les suivants.

Le rendu est resté le même : écart moyen inférieur à 1,5 sur 255, scène par scène, dans les trois styles.

### Campagne
- Un commentaire ajouté au milieu d'une ligne (V6.0) avait désactivé la remise à zéro de l'arbre : celui de la première mission jouée restait collé aux suivantes. Réparé.
- Un élément interdit par un défi ne barre plus la route : on demande à sa place ce qu'il demandait lui-même. Avant, « Mortiers seuls » était impossible (le mortier demandait le tireur d'élite, interdit), et jusqu'à sept armes, modules ou pouvoirs permis restaient bloqués dans les autres défis.
- Ce qu'une mission cache dans l'arbre ne s'achète plus par le panneau « Bastion », qui proposait par exemple le bunker dans la mission 1.
- La tour imposée est débloquée dès le départ ; en échange, les hordes de ces défis sont plus dures (x1,5, x1,6 et x1,25).
- Génie, mission 1 : 150 d'argent de plus et hordes moins dures, parce que l'arbalète du départ tire moins que l'ancien pistolet.

| Défi, joueur simulé qui vise les plus dangereux | Victoires |
|---|---|
| Génie, missions 1, 2, 3 | 6 sur 6, 3 sur 3, 3 sur 3 |
| Une seule tour, missions 1, 2, 3 | 6 sur 6, 3 sur 3, 3 sur 3 |

Ces victoires valent une à trois étoiles selon les parties. Missions 1 et 2 sans défi : 6 sur 6 chacune.

### Succès
Les douze objectifs deviennent 58 succès, récompenses d'origine gardées. Bronze, argent, or, platine ; sept familles ; sept cachés ou de clôture. Vignettes tirées des images du jeu.

- Une bulle annonce le succès : en haut sur téléphone, en bas à droite sur grand écran. Elle laisse passer les appuis ; plusieurs succès simultanés sont regroupés.
- Écran « Succès » : progression, filtres « À obtenir » (les plus proches d'abord) et « Obtenus » (les plus récents d'abord), date d'obtention.
- Ceux d'une partie sont rappelés à la fin de celle-ci.
- Les parties passées comptent, en un seul message à l'ouverture.
- Seuils réglés sur des parties simulées. En Normal, sur trois parties de 25 vagues : 25 à 30 zombies pour la plus grosse explosion, 268 à 368 pour l'homme du bastion, 714 à 978 pour les pièges, et 9 à 12 succès obtenus en une première partie.
- Rien à faire chaque jour : les dix défis du jour s'accumulent sans date limite. Le bac à sable ne compte pas.

## 2 octovicies. Changement V6.2 : accueil par modes, classement d'arcade (jeu 2D)

**Demandes de Renan** : « Tu penses que c'est possible de faire un top comme sur une borne d'arcade ? Le joueur met son pseudo et il voit le score de tous les autres joueurs à la fin. » Puis : « Rends l'écran d'accueil plus clair par rapport à tous les modes de jeu. »

### Accueil
L'ancien écran alignait six tuiles de même poids : trois modes de jeu, le Quartier général, les défis et le bestiaire. Rien ne distinguait ce qui lance une partie du reste, et le bac à sable se cachait au fond de Partie libre.

- Un bandeau par mode, et rien d'autre à ce rang : Campagne, Partie libre, Défi du jour, Bac à sable. Chacun a sa couleur, une photo prise dans le jeu et une phrase qui dit ce qu'on y fait.
- L'état se lit sur le mode : « En cours, vague 18 », « 5 étoiles sur 9 », « Record, vague 31 ».
- Un seul bouton doré : « Commencer » (mission 1, avec le guide) pour un nouveau joueur, « Reprendre » s'il y a une partie en cours.
- Ce qui n'est pas un mode passe dessous, sans cadre : Classement, Quartier général, Objectifs, Bestiaire ; puis Aide, Réglages, Prototypes.
- « Défis » devient « Objectifs » : deux choses portaient le même nom, les douze défis et le défi du jour.
- Partie libre et Bac à sable ont chacun leur écran, avec le choix de la carte. Le labo et la version VR sont derrière « Prototypes ».

### Classement
| Point | Choix | Raison |
|---|---|---|
| Score | vague atteinte, puis zombies abattus | se lit sans explication, et l'argent ou les insignes ne comptent pas |
| Tableaux | défi du jour d'abord ; puis partie libre en Facile, Normal, Cauchemar | le défi est la même partie pour tous, sans avantages du Quartier général : c'est la comparaison juste |
| Hors classement | missions et bac à sable | durée fixe d'un côté, tout réglable de l'autre |
| Pseudo | dix caractères, demandé en fin de partie et retenu | trois lettres, comme sur les vraies bornes, se confondent vite |
| Écran de fin | les trois premiers et sa propre ligne | on se situe sans ouvrir le tableau |
| Tableau | dix premiers, puis ses voisins si l'on est plus loin | un 57e voit qui est juste devant lui |

- Sans pseudo, rien n'est envoyé : le score reste sur le téléphone.
- Sans réseau ou si le service ne répond pas, le score attend et part à la connexion suivante. Un score moins bon que le précédent n'est pas envoyé.
- Chaque aube note le score : une partie quittée ou un téléphone éteint ne perd pas la nuit gagnée.
- « Me retirer » efface toutes ses lignes, en deux appuis.
- Un tableau par jour pour le défi ; celui de la veille reste consultable. Pas de série à entretenir, pas de classement qui expire sous les yeux du joueur.

### Service (`serveur/`)
Une fonction Vercel et une base Redis Upstash, dans le compte de Renan, ouvertes le 1er janvier 2027 à l'adresse `dernier-bastion-scores.vercel.app`. Gardés : pseudo, score, numéro tiré au hasard sur l'appareil. L'adresse est dans `index.html` (`SC_URL`) ; vide, le jeu ne montre que les scores du téléphone. Les tests automatiques ne connaissent pas cette adresse : ils ne peuvent pas écrire dans le vrai tableau.

**Triche** : le jeu envoie le même nombre de zombies à tout le monde, donc un score dont la vague et les zombies ne vont pas ensemble est refusé. Cela arrête les valeurs tapées au hasard, pas quelqu'un qui lit le code : le jeu est public et se joue sur le téléphone, le service ne peut pas rejouer la partie. Le gérant efface alors la ligne : cinq appuis sur le titre « Classement », puis la clé.

**Insultes** : le service refuse les pseudos grossiers, y compris avec des chiffres à la place des lettres, et le jeu dit pourquoi. Aucun filtre n'attrape tout ; l'effacement par le gérant complète.

### Caractères à points
Le tableau est dessiné point par point (5 x 7), en SVG, accents compris, sans police à télécharger. Un caractère hors de cette police s'affiche en chasse fixe ordinaire.

## 2 septvicies. Changement V6.1 : une tour, un opérateur (jeu 2D)

**Demande de Renan** : « On débloque une tour, on peut donc l'acheter mais elle n'a pas d'opérateur. Et au fur et à mesure qu'on sauve des gens, on peut les mettre à opérer à une tour. [...] Entre les bonus personnages, les bonus des cartes et les bonus de la fin de l'arbre, on peut aller à la vague 100 sans perdre de PV. »

### La règle
- Une tour sans personne ne tire pas. Elle est grise, avec un siège vide orange au-dessus. Les pièges et les armes du bastion n'ont besoin de personne.
- Deux volontaires au départ. Ensuite, chaque personne sauvée fait tourner une tour de plus.
- Elle prend seule un poste vide, le bon métier d'abord, puis la tour la plus chère. En pleine nuit, la relève prend trois secondes. Toucher la tour permet de changer : si la personne choisie a déjà un poste, les deux échangent.
- Le menu de pose dit combien de personnes restent pour tenir une tour de plus, avant de payer.
- Une personne sans tour seconde la plus chère : cadence +12 %, stress divisé par deux.

### Des spécialités au lieu de bonus généraux
| | Métiers | Effet |
|---|---|---|
| Sur la tour qu'ils tiennent | seize : mécanicien, biathlète, artilleur, soudeuse, physicienne, pilote de drone... | une spécialité, sur ce type de tour seulement |
| À l'un des deux postes du bastion | quinze : maçon, pompier, architecte, épicière... | le bonus d'avant, mais deux au plus en même temps |
| N'importe où | volontaires | tiennent la tour, rien de plus |

Avant, trente personnes sauvées donnaient trente bonus à toute la partie. Il en reste deux, et les autres ne valent que là où elles se trouvent.

### Appels radio
- Un appel toutes les deux nuits ; dès la nuit suivante si l'on a moins de monde que prévu (1,3 personne au départ, 0,43 de plus par vague, 20 au plus). Rater une traversée retarde, mais ne condamne pas la partie.
- Le trajet dangereux ramène **deux personnes** au lieu d'un bonus doublé. Elles courent ensemble, 14 % moins vite.
- Mesuré : 97 à 100 % de réussite sur le trajet sûr, 61 à 82 % à deux.

### Après la vague 25
- Cartes d'élite : trois ou quatre exemplaires au plus de chacune, effets réduits, une carte toutes les trois vagues.
- Doctrines : effets réduits. Un second rang de la même doctrine le même jour coûte le double, le troisième quatre fois : l'argent a toujours un usage, mais il n'achète plus dix rangs d'un coup.

### Alerte sans plafond
Le niveau d'alerte s'arrêtait à 18. Un joueur bien meilleur que l'expert simulé l'atteignait vers la nuit 9, puis plus rien ne montait. Désormais, si la horde meurt très loin du bastion nuit après nuit (moyenne glissante de la part de route parcourue sous 27 %), l'alerte continue de monter, jusqu'à 2,5 niveaux par nuit, et chaque niveau au-delà de 16 pèse double. Dès que le bastion souffre, elle retombe deux fois plus vite. Un joueur ordinaire ne dépasse jamais 16.

### Mesures (parties simulées, Normal)
| Joueur | V6.0 | V6.1 |
|---|---|---|
| Moyen, victoire à la vague 25 | 11 sur 12 | 11 sur 16 |
| Expert, victoire à la vague 25 | 16 sur 16 | 18 sur 20, pertes presque chaque nuit à partir de la 13 |
| Expert, fin du mode infini | entre 33 et 58 | entre 42 et 55 |
| Bien plus fort (2,5 fois les dégâts de l'expert), deux parties | premières pertes à la nuit 39, fin à la nuit 89 pour l'une, encore debout à la 110 pour l'autre | premières pertes à la nuit 22, fin à la nuit 66 pour les deux |

La ligne du bas confirme ce que Renan décrivait : en V6.0, un très bon joueur dépassait la nuit 100. Facile reste sans danger pour un joueur moyen (12 parties sur 12, aucune perte). Cauchemar : l'expert tombe entre les nuits 13 et 23. Missions et défi du jour : sans opérateurs pour les premières, même équipe pour tous au second.

### Anciennes sauvegardes
Une partie commencée avant garde toutes ses tours en marche : des volontaires sont ajoutés pour les tenir.

### Corrigé au passage
- Messages cachés sous les pastilles d'entrée des routes et la rose des vents.
- Menu d'une tour trop large sur les petits téléphones.
- Bonnes nouvelles du matin écrites en rouge au lieu de vert.

## 2 sexvicies. Changement V6.0 : les vivants, l'après 25, l'énergie (jeu 2D)

**Demandes de Renan** : « On va commencer à travailler sur la venue des personnages pour avoir des bonus. Il faut toutes sortes de bonus [...] pour que le joueur puisse pousser les vagues », puis « prévoir l'arbalète pour le héros au centre ».

**Diagnostic mesuré** (deux parties simulées en mode infini, joueur expert) : l'arbre est entièrement acheté entre les vagues 27 et 30, puis l'argent s'empile, plus de 100 000 à la vague 32, entre 600 000 et un million vers la 50. Il manquait des choses à acheter, et des raisons de continuer.

### Les rescapés
- **Le matin**, un appel radio : deux personnes, deux trajets tracés sur la carte, une seule traversée possible. Le trajet le plus exposé rapporte un bonus doublé. Celui qu'on ne choisit pas n'est pas perdu : personne n'est puni de ne pas guider.
- **La nuit**, la personne attend derrière un abri. On touche COURS quand la voie est libre ; sans ordre, elle finit par s'élancer seule au bout de 10 secondes.
- **La horde la voit courir**, à 96 unités dans le noir et à 138 sous une lampe (un zombie marche à 20 par seconde, elle court à 42) : les zombies proches quittent leur route, la poursuivent, rôdent autour de l'abri où ils ont perdu sa trace, puis regagnent leur file. L'éclairage aide donc les tireurs, mais la montre à la horde.
- **Agrippée**, elle perd ses forces ; trois appuis sur TIRE la libèrent toujours, même des griffes d'une Abomination. Le jeu repasse en vitesse normale pendant ce temps-là.
- **Arrivée**, elle donne son bonus pour toute la partie, et prend un poste : les servants des tours ont désormais le visage et les habits des rescapés.
- **Tombée**, elle revient deux nuits plus tard dans la horde, dans ses habits, avec son nom.
- Arrivées aux nuits 2, 5, 8... jusqu'à la victoire, puis une nuit sur deux. Jamais en mission, dont la difficulté reste fixe. En défi du jour, les mêmes personnes pour tout le monde.

### Vingt-huit métiers
Chacun agit sur une règle différente : stress et fatigue, arme de l'homme, gros zombies, rechargements, tirs ratés, chaque sorte de tour, portée, pièges, vitesse de la horde, points de vie, armure, réparation de l'aube, sauvetage d'urgence, lampes, pouvoirs, drone qui marque les cibles, grenades, obus du bombardement, argent, remise, choix des cartes, rescapés suivants. Un métier peut revenir sous un autre nom et son bonus s'ajoute : la réserve ne s'épuise jamais.

### Trajets
Calculés sur une grille au pas de 10, du bord de la carte à la porte, par le terrain libre, en évitant immeubles, dalles et pièges. Les abris sont les derniers points sûrs avant chaque route. Le danger affiché dépend de l'endroit où chaque route est coupée : près de l'entrée des zombies, il en passe bien plus que devant le bastion. Contrôlé sur 80 trajets (20 cartes, 4 vagues).

### Réussite mesurée (parties simulées, Normal, vagues 1 à 30)
| | Trajet abordable | Autre trajet, souvent dangereux |
|---|---|---|
| Joueur qui guide (0,8 s de réaction) | 97 % | 90 % |
| Joueur qui ne touche à rien | 83 % | 68 % |

### L'arbalète
- En main dès le début : un carreau toutes les 1,2 s, 30 de dégâts, et le zombie touché reste cloué 1,1 s. Ni éclair ni détonation.
- Corrigé au passage : sur les armes à un coup (canon sans recul, thermobarique), l'option « Cadence » n'avait presque aucun effet, car le rechargement dominait. Elle le raccourcit désormais.

### L'après 25 : dépenser, et pousser les vagues
**Demande de Renan** : « un achat qui remet les bombardements à zéro », « payer des réparations », « des mercenaires qui sortent du bastion et tirent », « une bombe tactique qui tue les zombies présents mais ne coupe pas la vague », « maxer l'arbre des compétences ».

Tout s'ouvre quand l'arbre est entièrement acheté (un pourcentage s'affiche en haut de l'arbre), ou après la victoire à la vague 25.

**Les prix suivent ce que rapporte une nuit**, et montent à chaque achat de la même nuit ; le compteur repart à l'aube. Un prix fixe serait devenu dérisoire à la vague 40.

| Renfort | Effet | Prix, en part du gain d'une nuit | Hausse |
|---|---|---|---|
| Bombe tactique | tue tous les zombies présents, la vague continue | 95 % | x1,8 |
| Hélicoptère | 25 s autour du bastion, 40 % de la puissance de feu du joueur | 50 % | x1,6 |
| Mercenaires | trois tireurs sortent par la porte et tiennent jusqu'à l'aube ; ils peuvent tomber ; neuf au plus | 40 % | x1,45 |
| Napalm | la route la plus chargée brûle 7 s | 40 % | x1,5 |
| Recharge éclair | bombardement et autres pouvoirs prêts | 20 % | x1,4 |
| Réparation de nuit | 30 % des points de vie | 10 % au moins | x1,5 |
| Coup de fouet | tours : cadence +60 %, ni surchauffe ni stress, 20 s | 25 % | x1,5 |
| Fusées | toute la carte éclairée 45 s | 8 % | x1,3 |

- Le temps ralentit (x0,2) pendant que le plateau est ouvert. Un appui suffit, sauf pour la bombe, qui demande confirmation.
- **Défaut corrigé** : on pouvait réparer sans limite en plein assaut, au prix du jour, depuis la fiche du bastion. Un joueur riche était donc immortel. La nuit, la réparation se fait désormais par 30 %, de plus en plus chère.
- **Doctrines** : cinq améliorations sans fin au bout des branches de l'arbre (tir, appui, génie, siège, logistique), 3 600 au premier rang, 25 % de plus à chaque rang.
- **Cartes d'élite** : onze cartes réservées à l'après-victoire, au moins une par tirage, et un tirage toutes les deux vagues au lieu de trois. Dix cartes ordinaires ne s'épuisent plus.
- **Le mode infini finit toujours par l'emporter** : après la vague 30, les hordes gagnent 2 % de plus par vague, composés.

Mesuré (joueur expert simulé, Normal, 12 parties) : la fin se situe entre les vagues 53 et 64, que l'argent parte surtout en doctrines, surtout en renforts, ou dans un mélange. Aucune des deux voies n'écrase l'autre. L'argent en banque reste sous 45 000, contre un million auparavant.

### L'énergie
**Demande de Renan** : « un système d'énergie sur le bastion pour alimenter des armes à énergie. Panneaux solaires, éoliennes [...], laser, plasma ou bobine de Tesla qui envoie des éclairs. Armes à impulsion brève, et aller jusqu'à l'achat d'un mini réacteur nucléaire ».

Cinquième branche de l'arbre, ouverte par le bastion HESCO. Une barre bleue sous les points de vie montre la réserve.

| Source | Rôle |
|---|---|
| Groupe électrogène | courant régulier la nuit, petite réserve |
| Batteries | réserve : 250, 600 puis 1 400 |
| Panneaux solaires | remplissent la réserve le jour, selon le ciel |
| Éolienne | courant la nuit, multiplié par le vent et l'orage |
| Mini-réacteur | 45, 75 puis 115 par seconde ; il se coupe si le bastion tombe sous 35 % et redémarre à 50 % |

| Arme | Ce qu'elle fait de différent |
|---|---|
| Bobine Tesla | l'éclair saute de zombie en zombie ; double sous la pluie, triple sous l'orage |
| Canon à impulsion | une onde repousse tout ce qui approche ; un zombie déjà repoussé recule à peine pendant trois secondes |
| Laser | rayon continu qui chauffe sur la même cible ; la brume l'affaiblit, le gel le renforce |
| Canon à plasma | boule qui traverse toute la file ; elle part d'elle-même dans l'axe où se trouvent le plus de zombies |

- **Le courant est la vraie limite.** Chaque tour a un condensateur ; quand la production ne suit plus, toutes ralentissent ensemble, à proportion. Sept armes de niveau 3 demandent 179 par seconde, un réacteur complet et le reste en donnent environ 140 : il faut des batteries, des rescapés (cordiste, recycleuse) ou la doctrine du courant.
- Pas d'énergie en mission : leur difficulté reste fixe.

**Dalles de béton.** Le carrefour n'a que dix places de tour, toutes prises vers la vague 18. Six dalles au plus se coulent hors des routes, 3 000 la première, 50 % de plus à chaque fois. Le décor en dessous est déblayé.

### Mode infini : l'alerte suit
En première version, l'énergie menait un joueur expert au-delà de la vague 100, avec trente nuits de suite sans une égratignure : trop fort, et ennuyeux. Trois réglages : armes de niveau 3 plus gourmandes, doctrine du courant ramenée de 10 à 5 % par rang, et alerte qui continue de monter après la vague 26 pour qui domine. Résultat (parties simulées, Normal) : fin vers 72 à 74 avec l'énergie, vers 60 avec les mêmes dalles et des tours classiques. L'énergie reste le meilleur choix, sans tuer le suspense.

### Arbre en fleur
**Demande de Renan** : « Refais l'arbre, qu'il soit beau et qu'il se développe harmonieusement ».
- Le nid de mitrailleuse au centre, cinq branches de couleur autour : Tir en haut, Appui et Génie sur les côtés, Fort et Énergie en bas, en miroir. Liens courbes, épais au tronc, fins au bout.
- Les niveaux II et III sont deux pastilles accrochées à leur tour : vingt-deux cases de moins.
- Ce qui n'est pas encore découvert se voit en bourgeon ; un élément bloqué nomme ce qui lui manque.
- Barre de branches : avancement, et nombre d'achats possibles tout de suite. Un bouton cadre la partie découverte, puis l'arbre entier.
- Un test refuse le moindre chevauchement entre cases, prix et noms, à dix étapes et cinq zooms.

### L'arbalète seule au départ
**Demande de Renan** : « Je ne veux pas avoir accès au pistolet et à l'arbalète au départ ». L'arbalète est la seule arme de la première nuit. Le pistolet s'achète 120 (12 de dégâts, 3 tirs par seconde, au lieu de 10 et 2,5), puis le PM 230 au lieu de 350 : le chemin complet coûte le même prix qu'avant, et la difficulté des missions n'a pas bougé (mesuré sur les trois). Les parties en cours gardent leur pistolet.

### Claymore
**Demande de Renan** : « On ne voit pas assez l'effet des Claymore, leur visibilité et aussi lorsqu'elles explosent ». Avant, quatre boîtiers sombres contre le mur, et vingt-six étincelles pendant un quart de seconde.
- Posées : quatre, six puis huit mines selon le rang, bande d'alerte jaune, voyant rouge quand elles sont armées, orange pendant la recharge. La nuit, deux faisceaux s'arrêtent à leur distance de déclenchement.
- À l'explosion : le coup part de la mine qui regarde la cible. Éclair, gerbe de billes dans l'axe, terre soulevée, zombies secoués, trace en éventail au sol, nombre de fauchés affiché à partir de trois, et un son à elles.
- Les dégâts, la portée et la recharge n'ont pas changé.

### Trajet des rescapés : points lisibles
**Signalé par Renan** : « Les points n'apparaissent pas forcément correctement ». Mesuré sur 17 cartes : 232 trajets sur 784 avaient un point coupé par le bord de l'écran ou caché sous le portrait. Aucun désormais. Et la carte glisse pour montrer le trajet entier au-dessus de l'appel radio, qui en cachait souvent la moitié.

## 2 quinvicies. Changement V5.3 : tout à l'échelle de l'homme (jeu 2D)

**Demandes de Renan** : « C'est amusant car les tours sont énormes par rapport au décor. Les immeubles notamment », puis « Refais les pièges au même niveau et l'ensemble de l'expérience visuelle ».

**Diagnostic** : les tours de la V5.2 étaient à l'échelle de leurs servants. C'est le décor qui était resté en modèle réduit, avec des immeubles plus bas qu'une tour de guet.

### Une seule règle : un homme mesure 18 unités
| Objet | Taille | Objet | Taille |
|---|---|---|---|
| porte | 19 de haut | voiture | 40 sur 17 |
| étage d'immeuble | 27 | lampadaire | 42 |
| immeuble | 1 à 3 étages, sur 2 cases | sapin adulte | 72 |

### Décor
- Trente-sept objets repeints, dont sept nouveaux : ambulance, caravane, chalet, grange, station-service, château d'eau, éolienne. Les immeubles sortent en 9 variantes (brique, crépi, béton, pierre), avec enseignes, fenêtres barricadées, étages éventrés.
- Chaque objet est peint une fois, puis gardé en image, comme les postes de la V5.2 : le coût par image ne bouge pas.
- **Rien ne cache le jeu.** La hauteur permise dépend du nombre de cases libres derrière l'objet : un immeuble collé à une route n'a qu'un rez-de-chaussée éventré, un arbre est plus jeune. Contrôlé au pixel près sur 40 cartes : aucun objet ne cache plus du quart d'une case de route ou d'emplacement.
- Le monde continue au-delà de la grille : façades en haut, toits en bas, arbres sur les côtés.
- Lampadaires et portails refaits à la même échelle.

### Pièges
- **Trois couches**, comme les tours : ce qui est au sol, ce que la horde enjambe, et ce qui passe devant ses jambes. Le barrage se met en travers de la route, qu'elle soit horizontale ou verticale.
- **Barbelés** : deux rouleaux rouillés, puis une pyramide sur piquets, puis du fil rasoir et des chevaux de frise. Ils frémissent quand la horde s'y accroche.
- **Mines** : un petit champ balisé (ruban, pancarte), cinq mines à pression, puis cinq bondissantes à antennes, puis quatre antichars. Après l'explosion, un cratère fumant, et les mines sont reposées pendant le délai.
- **Fossé** : une vraie profondeur, avec étais et paroi éclairée. Les zombies s'y enfoncent et la lèvre avant leur cache les jambes. Ensuite des pieux, puis de l'huile en feu alimentée par un fût. Rien ne change dans les règles : c'est du dessin.
- **Couronne** : de vrais rouleaux autour du fort, le côté sud passe devant les jambes. **Claymores** en volume, tournées vers l'extérieur.

### Bastion
- **Porte à taille d'homme** à tous les stades. Le stade 2 porte enfin son nom : de vrais gabions HESCO de part et d'autre d'une entrée enterrée. Le stade 4 est une forteresse de deux étages : portail blindé, passerelle, meurtrières, plaques rivetées, projecteurs, drapeau.
- **Les dégâts se voient** : à moins des deux tiers des points de vie, impacts, griffures et mains sanglantes ; à moins du tiers, brèche, fers à nu et fumée. Une réparation les efface.
- **Les nuits survécues sont comptées à la craie sur le mur**, par paquets de cinq. Un bâton de plus à chaque aube : c'est une trace de la partie, pas une récompense ni une série à entretenir.
- Peint en deux images (corps, parapet avant qui passe devant l'homme), refaites seulement quand l'état change : 6 ms.

### Sol, feu, explosions
- **Routes** : traces de roues, joints de goudron, dérapages, grilles d'égout, sang séché, papiers, douilles. Emplacements en vraies dalles de béton avec couronne de fixation ; emplacements de pièges en peinture routière usée.
- **Routes encore fermées** : le noir se dissipe en approchant du bastion au lieu de s'arrêter net.
- **Une seule flamme** pour tout le jeu (fûts, épaves, fossés, sol en feu) et **une seule explosion**, en 14 images peintes : éclair, gerbe de terre, boule de feu, fumée. Elle laisse un cratère. Elle dure moins d'une seconde et s'efface d'un bloc, plus vite encore quand les explosions s'enchaînent : une première version cachait la horde après une salve de roquettes.
- **Projectiles** en volume : obus à ailettes, roquettes avec leur flamme et leur lueur, grenades qui tournent, crachats d'acide.
- Images de l'arbre et des menus tirées des vrais dessins : pièges, stades du bastion, modules, pouvoirs.

### Petits écrans
Points de vie, bouton de vague et tuiles de l'accueil ne sont plus coupés, de 320 à 390 px et téléphone couché. Au-delà de 100 000, l'argent s'écrit en milliers (128,4 k).

### Contrôles
Quatre tests ajoutés ou refaits : décors (au pixel près), pièges, bastion, effets et petits écrans. Coût mesuré sans carte graphique : 41 ms par image de jour contre 37, 69 contre 63 pour une nuit chargée.

## 2 quatervicies. Changement V5.2 : tourelles, servants et armes (jeu 2D)

**Demande de Renan** : « Je pense que tu pourrais aussi améliorer la qualité visuelle des tourelles aussi maintenant ».

**Diagnostic** : à côté des zombies de la V5.1, les tours étaient restées des schémas. Canons en bâtons noirs, servant sans bras, sacs de sable en ovales identiques, mortier sans personne, et trois niveaux qui se ressemblaient.

### Trois couches
- **Le poste** : la fortification, peinte une fois par niveau, voie, décor et style, puis gardée en image (sol, arrière, avant). Le détail ne coûte donc rien à chaque image.
- **Le servant** : un squelette projeté dans la vue 3/4. Il se tourne vraiment vers sa cible (face, dos, profil), tient son arme à deux mains, respire, balaie son secteur au repos et tremble quand il est très stressé. Huit visages et tenues, tirés du numéro de la tour. La lampe des servants les rend visibles la nuit sans éclairer la route.
- **L'arme** : une liste de petits volumes orientés, triés du plus loin au plus près. Recul, douilles, canon qui rougit avec la chaleur, vapeur en surchauffe, fumée du mortier et du fusil. Les traçantes partent de la bouche du canon.

### Ce que raconte chaque niveau

| Tour | Niveau 1 | Niveau 2 | Niveau 3 | Les deux voies |
|---|---|---|---|---|
| Nid de mitrailleuse | sacs, 7,62 sur trépied | muret haut, tôle, filet, arme jumelée | gabions, 12,7 sous bouclier | appui-feu : manchon refroidi à l'eau ; perforante : canon long, frein de bouche |
| Tireur d'élite | échafaudage de bois | cabane au toit de tôle | pylône d'acier blindé | tir à la tête : silencieux, encoches ; guetteur : un second homme aux jumelles |
| Mortier | 60 mm, chargeur debout | 81 mm, caisses d'obus | 120 mm sur roues, chargeur sur sa caisse | obus éclairants blancs et jaunes ; fragmentation cerclée d'orange |
| Lance-flammes | servant à la lance, bouteilles au dos | tourelle rouge, deux réservoirs | tourelle blindée à deux buses, manomètre | mur de feu : buse large ; haute pression : lance longue, réservoirs bleus |

Les voies se lisent aussi au fanion de couleur, gardé dans les styles Encre et Thermique : c'est une information. Le niveau s'affiche en chevrons sur une plaque ; la jauge de chaleur ou de réservoir passe dessous.

### Même moteur pour l'homme et le bastion
L'homme (casque, écharpe rouge) tient ses onze vraies armes et baisse la sienne pour recharger. La mitrailleuse, le lance-flammes et le lance-roquettes du bastion utilisent les mêmes volumes. Les trois premiers stades du bastion reprennent les nouveaux sacs et planches.

### Interface
Le menu de construction, l'arbre, le bouton et la liste des armes montrent la vraie tour à son vrai niveau et la vraie arme.

### Coût
Dessin d'une image de nuit chargée : inchangé à la précision de la mesure (63 à 72 ms sans carte graphique, contre 63). Un poste se fabrique une seule fois, en 5 à 8 ms sur ordinateur. « Effets visuels : réduits » retire les reflets.

---

## 2 tervicies. Changement V5.1 : son, musique, zombies, styles visuels, menu (jeu 2D)

**Retours de Renan** : « Je n'ai pas d'effets sonores. Et si tu peux encore augmenter le réalisme ou l'effet post apocalyptique zombies. La beauté des zombies, ou alors aller sur quelque chose de plus créatif et unique dans le style ? », « Il faudrait aussi un bouton pour revenir au menu principal dans toutes les fenêtres », puis « En fond plutôt qu'un fond qui ressemble à du bruit, trouve […] une musique répétitive mais qui colle à la thématique ».

### Son
- **Cause la plus probable du silence** : le jeu respectait le mode silencieux de l'iPhone, souvent actif en permanence. Il sort désormais en « lecture », avec un réglage pour revenir à l'ancien comportement (et laisser jouer sa propre musique).
- Volume relevé d'environ 6 dB (compresseur puis limiteur), harmoniques ajoutées aux sons graves, qu'un haut-parleur de téléphone ne rend presque pas.
- Les voix se comptent d'après leur heure de fin : Safari oublie parfois de signaler la fin d'un son, et le jeu pouvait finir muet.

### Musique : « Les deux soupirs »
Thème original, sans fichier audio : douze instruments synthétisés au démarrage et un séquenceur qui joue en direct.

- **L'idée** : une basse qui descend (ré, do, si bémol, la, sol, fa, mi bémol, la), et sur chaque accord une note qui retombe d'un demi-ton ou d'un ton. C'est le vieux principe du lamento : il boucle sans lasser, parce que la fin ramène au début.
- **Le jour** (66 à la noire) : corde pincée double, archets, piano, lame de scie chantante. Quatre habillages qui se relaient ; chaque journée commence par un autre.
- **La nuit** (92 à la noire) : la même harmonie en boucle serrée. Les pupitres entrent un par un avec le danger, mesuré de 0 à 1 (nombre de zombies, distance au bastion, Abomination, bastion blessé, numéro de vague) : piano, aiguille, basse, archets piqués, chant grave, tambours, bidon de métal, archets aigus, cuivres.
- **Les transitions** : la musique s'efface devant la sirène, l'aube, la victoire et la défaite, puis reprend. En pause, elle baisse de moitié.
- **Les nappes de vent** du jour et de la nuit sont supprimées. Le jour, un corbeau ou un oiseau de temps en temps. Pluie, givre et horde restent, moins fort.
- **Mesures** (réglage par défaut) : jour et nuit calme -21 LUFS, nuit pleine -18 ; une vraie vague 10 avec ses tirs monte à -12,5 : la musique passe 7 à 8 dB sous les effets. Justesse des instruments : moins de 10 centièmes de demi-ton d'écart.

### Zombies
Squelettes articulés, une vingtaine de tenues, membres arrachés, sang, ombres portées par les lampes, liseré de lumière, yeux qui luisent dans le noir. Effets coupés avec « Effets visuels : réduits ».

### Styles visuels
Trois rendus au choix (Réglages, Style visuel), avec les mêmes règles et la même lumière.

| Style | Parti pris | Ce qu'il apporte | Sa limite |
|---|---|---|---|
| Réaliste | couleurs, lampes chaudes, brume | ambiance, détails des tenues | proche d'autres jeux du genre |
| Encre | roman graphique : six valeurs, hachures dans l'ombre, sang et feu seuls en couleur | identité forte, routes très lisibles | types de zombies moins distincts, faute de couleurs |
| Thermique | caméra infrarouge : corps blancs, sol froid, relevés à l'écran | la horde se voit même hors des lampes | la nuit y perd de sa peur |

Le sol, le bastion et les zombies sont retraités point par point une seule fois ; toutes les autres couleurs passent par un filtre au moment du dessin. Coût mesuré : le même que le style réaliste, à 5 % près.

### Menu
Un bouton « maison » dans toutes les fenêtres et dans l'arbre. En plein assaut, il demande un second appui.

---

## 2 duovicies. Changement V5.0 : niveau d'alerte, cartes à code, bac à sable, décors (jeu 2D)

**Retour de Renan** : « Je viens de finir en normal sans difficulté, je n'ai pas perdu de pv. Qu'est-ce qu'on peut améliorer encore ? Visuellement ou autre gameplay ? Génération de map aléatoire en mode bac à sable ? », puis « Fais tous les chantiers stp ».

**Diagnostic** : le joueur automatique qui avait servi au calibrage de la V4.0 était un débutant. Il tirait ses cartes au hasard, n'achetait rien pendant l'assaut, ne ciblait pas et n'avait aucun bonus du Quartier général. Avec ces quatre habitudes d'un joueur aguerri, il finissait le Normal V4.0 presque intact, comme Renan. Un réglage unique ne peut pas convenir aux deux : la difficulté doit suivre le joueur.

### Niveau d'alerte
Partie libre, en Normal et en Cauchemar. Rien en Facile, en mission (étoiles) ni au défi du jour (score comparable).

- **Il monte** quand deux conditions sont réunies : la puissance dépasse le repère, et les zombies meurent loin du bastion (moins de 44 % de la route en moyenne).
- **Il redescend** quand le bastion perd plus de 6 % de ses PV dans la nuit, vite au-delà de 20 %, ou quand la puissance passe sous le repère.
- **Effet en Normal** : par niveau, +10 % de PV pour les hordes et +10 % d'insignes. Niveau 18 au plus.
- **En Cauchemar**, +8,5 % de PV par niveau, il ne redescend jamais et les réparations rendent 0,8 PV par unité d'argent au lieu de 2.
- **Rien de caché** : pastille sur le compteur de vagues, explication au toucher, variation dans le bilan de chaque nuit, alerte la plus haute gardée dans les records. L'ancien directeur, qui augmentait la pression sans le dire, ne peut plus qu'alléger.

Mesure finale sur le Carrefour, 8 parties par ligne (`tests/profils.py`) :

| Difficulté | Joueur | Victoires | Morts aux vagues | PV perdus sur la partie | Alerte |
|---|---|---|---|---|---|
| Normal | moyen (achète une vague sur deux) | 8 sur 8 | aucune | 40 % | 0 |
| Normal | appliqué (achète à chaque vague) | 7 sur 8 | 22 | 71 % | 0 à 2 |
| Normal | aguerri | 8 sur 8 | aucune | 155 %, jusqu'à 35 % à la vague 22 | 6 à 10 |
| Cauchemar | moyen | 0 sur 8 | 10 à 17 | - | 0 à 4 |
| Cauchemar | appliqué | 0 sur 8 | 9 à 17 | - | 2 à 7 |
| Cauchemar | aguerri | 1 sur 8 | 15 à 24 | - | 7 à 15 |

« Aguerri » : choisit ses cartes, achète pendant l'assaut, cible les zombies dangereux et a tous les bonus du Quartier général. En V4.0, il finissait le Normal presque intact 7 fois sur 9 et gagnait le Cauchemar 7 fois sur 7. Mêmes ordres de grandeur sur le Poste, la Raffinerie et deux cartes à code (6 parties par ligne : 48 victoires sur 48, de 46 à 87 % de PV perdus pour le joueur moyen, de 134 à 182 % pour l'aguerri).

### Cartes à code
- **Un code, une carte** : « TANGO-482 » (mot de l'alphabet OTAN et nombre) ou un texte libre. Le tirage est figé : même code, même terrain, sur tous les téléphones. Vérifié sur deux moteurs JavaScript différents (Chrome et QuickJS), et un test compare l'empreinte de quatre cartes à chaque régression. **Ne plus toucher au générateur** (`GEN`) : les sauvegardes et les liens partagés en dépendent.
- **Tracé** : marche au hasard du bastion vers un bord, routes qui ne se touchent jamais, mêmes règles que les cartes dessinées à la main (coins du haut et du bas libres, fort de 3 x 3, pièges espacés). Le générateur garde le meilleur de 30 essais : étendue, virages, longueurs équilibrées. 400 codes contrôlés, aucun échec, environ 30 ms par carte sur ordinateur.
- **Difficulté du terrain** : 28 cartes tirées au hasard, 4 parties chacune, alerte coupée. Aucune défaite ; les zombies meurent entre 21 % et 42 % de la route selon la carte, 29 % sur le Carrefour. L'écart ne s'explique ni par la longueur des routes ni par leur visibilité : pas de correction, et pas d'étiquette de difficulté qui serait inventée.
- **Choix de la partie** : vignettes du Carrefour, du Poste, de la Raffinerie et de la carte tirée, routes numérotées dans l'ordre d'ouverture, trois codes récents, difficulté, menace, puis « Jouer ». Records par carte (les trente derniers codes joués).
- **Partage** : un lien `#carte=TANGO-482` ouvre le jeu sur cette carte. Le résultat partagé contient le lien.
- **Défi du jour** : sa carte est tirée de la date, identique pour tous.

### Bac à sable
Même moteur, sauvegarde à part, aucun effet sur les insignes, les records, le bestiaire ni les défis (vérifié par un test).

- **Zombies** : ajoutés à la prochaine vague, ou lâchés en plein assaut. Ils s'ajoutent au budget de PV de la horde au lieu de le partager.
- **Horde** : numéro de vague de 1 à 60, nombre de x0,5 à x3, résistance de x0,5 à x5, horde normale coupée au besoin.
- **Nuit** : météo (changeable en plein assaut), thème, décor, nombre de routes.
- **Bastion** : argent illimité, invincibilité, arbre débloqué d'un appui, carte de ravitaillement à la demande.
- **Défaite** : reprise à l'aube autant de fois qu'on veut.

### Décors
Cinq décors (`DECORS`) : ville en ruine (Carrefour), forêt (Poste avancé), désert (Raffinerie), neige, friche. Celui d'une carte à code vient de son code. Chacun a son sol, sa route, ses bas-côtés, sa lumière de jour et de nuit, une vingtaine d'objets et ce qui flotte dans l'air la nuit (cendres, flocons, sable, lucioles).

- **Aucune règle ne change**. Seuls des noms et des images suivent le décor : la pluie devient chute de neige dans la neige, le brouillard devient tempête de sable dans le désert.
- **Lisibilité** : un objet haut (sapin, immeuble, palmier) n'est posé que si la case derrière lui n'est ni une route ni un emplacement.
- **Coût** : de 0 à 13 % de temps de dessin en plus que la V4.0 selon le décor, mesuré sans carte graphique.

### Vérifications
`python3 tests/regression.py` : 127 contrôles, dont alerte, cartes, décors et bac à sable. `tests/profils.py` mesure la difficulté pour cinq profils de joueurs, sur n'importe quelle carte (`CARTES=poste,#TANGO-482`).

**Limites** : pas testé sur un vrai iPhone. Le joueur automatique le plus fort reste moins inventif qu'un humain : si Renan domine encore, `AL.normal.max` et `AL.normal.hp` sont les deux réglages à pousser.

## 2 unvicies. Changement V4.0 : audit complet, six chantiers (jeu 2D)

**Demande de Renan** : « Trouve des pistes d'amélioration du jeu en 2D. Et applique les ».

**Méthode** : relecture du code, captures de tous les écrans, et 130 parties jouées par un joueur automatique pour mesurer la tension vague par vague. Six faiblesses en sont sorties :

| Constat (V3.0) | Réponse (V4.0) |
|---|---|
| Difficulté en mur puis en plaine : pertes de 10 à 40 % aux vagues 10 et 11, puis aucune de la 12 à la 24 | Relief recalculé, routes qui s'ouvrent en douceur |
| Les nuits se ressemblent, l'Abomination n'est qu'un sac de PV | Météo, hordes à thème, boss qui réagit, prévisions |
| Neuf bruits, aucune ambiance | Moteur sonore complet, 45 sons, ambiances |
| Impossible de quitter sans recharger, une mission effaçait la partie libre, réglages oubliés | Menu, trois sauvegardes, pause active, réglages gardés |
| Accueil en mur de texte, aucun guide | Scène vivante, aide courte, guide pas à pas |
| Sauvegarde que Safari peut effacer après 7 jours | Jeu installable, hors ligne, code de progression |

### Confort
- **Trois sauvegardes séparées** (partie libre, mission, défi du jour) : lancer l'une n'efface plus les autres. Une vague quittée en cours se rejoue depuis l'aube.
- **Pause active** : pendant l'assaut, le jeu se fige mais la carte reste utilisable. On construit et on améliore en pause.
- **Remboursement intégral** d'une défense posée ou améliorée avant de lancer la vague (« Annuler »), puis 60 %.
- **Vrai jour, vraie nuit** : le jour est plus chaud et plus lisible, les corps disparaissent vite.

### Nuits particulières
Programme connu d'avance, tiré de la graine de la partie (donc identique après rechargement et au défi du jour) et écrit à la main dans les missions. Chaque particularité vaut 25 % de prime en plus.

| Météo | Inconvénient | Avantage |
|---|---|---|
| Pluie | flammes -35 % | surchauffe 40 % plus tard, fossés plus boueux |
| Orage | flammes -35 % | les éclairs illuminent la carte et foudroient des zombies |
| Brouillard | portée des balles -15 %, lampes -25 % | zombies 8 % plus lents |
| Pleine lune | zombies 12 % plus rapides | deux fois moins de tirs ratés dans le noir |
| Gel | rechargements 25 % plus longs | zombies 12 % plus lents |

- **Hordes à thème** : Ruée (Coureurs), Marée rampante, Nuée de Bouffis, Colonne blindée, Cracheurs d'acide, Chœur de Hurleurs. Le total de PV reste celui de la vague : c'est la réponse attendue qui change.
- **Abomination** : à 66 % de ses PV elle hurle (lampes brisées autour d'elle, équipes sonnées, horde enragée 5 s), à 33 % elle recommence et libère des Rampants. Deux repères sur sa barre de vie.
- **Prévisions** : un médaillon à droite de la rose des vents annonce la prochaine nuit. Un appui explique ses effets et montre les six suivantes, avec Abominations, nouvelles routes et cartes. Si du brouillard est annoncé, la portée réduite s'affiche en gris.

### Difficulté
- `SHAPE` multiplie le budget de PV de chaque vague en partie libre ; chaque mission a son propre `relief`. Le relief au-dessus de 1 est appliqué à moitié en Facile et à 62 % en Cauchemar, déjà plus dur par ailleurs.
- **Route qui s'ouvre** : elle reçoit la moitié d'une horde normale la première nuit, les trois quarts la deuxième. C'est ce qui causait les morts soudaines aux vagues 4 et 9.

Mesure finale, 14 parties par ligne (« achats/2 » : le joueur n'achète qu'une vague sur deux) :

| Joueur automatique | Victoires | Morts aux vagues | Vagues à 5 % de pertes et plus |
|---|---|---|---|
| Normal, équilibré, achats/1 | 14 sur 14 | aucune | 2,8 |
| Normal, équilibré, achats/2 | 11 sur 14 | 18 à 25 | 4,9 |
| Normal, équilibré, achats/3 | 0 sur 14 | 9 à 12 | 2,2 |
| Normal, Génie, achats/1 | 6 sur 14 | 23 à 24 | 4,9 |
| Normal, Génie, achats/2 | 0 sur 14 | 10 à 24 | 3,8 |
| Cauchemar, équilibré, achats/1 | 6 sur 14 | 17 à 23 | 4,4 |
| Cauchemar, équilibré, achats/2 | 0 sur 14 | 6 à 18 | 3,7 |
| Facile, équilibré, achats/2 | 14 sur 14 | aucune | 0,0 |
| Mission 1, équilibré, achats/1 | 14 sur 14 | aucune | 1,1 |
| Mission 2, équilibré, achats/1 | 14 sur 14 | aucune | 1,9 |
| Mission 3, équilibré, achats/2 | 14 sur 14 | aucune | 2,7 |

Le joueur automatique ne cible pas, ne place pas ses pouvoirs avec finesse et n'appelle pas de vague en avance : ces chiffres servent à comparer des versions, pas à prédire le résultat d'un humain.

### Son
- Tout est synthétisé au premier appui, sans aucun fichier : armes par calibre, explosions selon le rayon, zombies, bastion, interface, moments (sirène, aube, victoire, défaite).
- **Ambiances en boucle** : jour, nuit, pluie, gel, brouillard, pleine lune, et une horde dont le grondement suit le nombre de zombies et leur distance.
- Bus séparés pour les effets et l'ambiance, compresseur, position gauche-droite, hauteur variée à chaque tir, 36 voix au plus.
- **Haut-parleur de téléphone** : il ne rend presque rien sous 300 Hz. Les explosions, pas et battements de cœur ont donc un corps dans le médium.
- **iPhone** : le son suit le bouton silencieux, sauf si on choisit l'inverse dans les réglages.
- **Limite** : le mixage a été vérifié par mesure (niveaux, spectres, absence de saturation sur trois batailles rendues hors ligne), jamais à l'oreille.

### Accueil, guide, lecture du terrain
- **Accueil** : une vraie nuit jouée par le moteur, sans son, sans sauvegarde ni fin, à 30 images par seconde.
- **Guide** : l'étape est déduite de l'état du jeu, jamais imposée. Un anneau montre où toucher, une bulle dit pourquoi. Il se passe en un appui et ne concerne que les nouveaux joueurs.
- **Vue tactique** (l'œil, avant la nuit) : nombre de tours qui couvrent chaque point de la route, zones qui seront dans le noir, pourcentages par route.
- **Bestiaire** : portraits, faiblesses, compteurs d'éliminations et trois paliers par zombie (2, 4 puis 8 insignes).
- Dans l'arbre, le bouton d'achat reste toujours visible en bas de la fiche.

### Voies et seconde chance
Au niveau 3, chaque tour choisit une voie parmi deux, définitivement. La règle ne change pas : l'arbre débloque, la carte améliore.

| Tour | Voie 1 | Voie 2 |
|---|---|---|
| Nid de mitrailleuse (900) | Appui-feu : ralentit de 30 % | Perforante : traverse 3 zombies, perce mieux |
| Tireur d'élite (1 500) | Tir à la tête : un tir sur cinq à ×4 | Guetteur : marque la cible, +25 % de dégâts, visible dans le noir |
| Mortier (1 800) | Obus éclairants : lumière 6 s, survivants ralentis | Fragmentation : six éclats |
| Lance-flammes (1 800) | Mur de feu : le sol brûle 4 s | Haute pression : portée +45 %, dégâts +20 % |

**Seconde chance** : une fois par partie, reprendre à l'aube de la vague perdue avec l'argent gagné cette nuit-là et au moins 60 % des PV. Jamais en Cauchemar, au défi du jour ou en mode infini ; deux étoiles au plus en mission ; ne débloque pas la Menace.

### Installation et progression
- **Manifeste, icônes et service worker** : réseau d'abord, cache en secours après 4 secondes. Une mise à jour publiée est donc prise dès l'ouverture suivante, et le jeu s'ouvre sans réseau.
- **Code de progression** : tout ce que le jeu garde (insignes, étoiles, défis, bestiaire, parties en cours, réglages), compressé. À la lecture, seules les clés du jeu sont acceptées, et un texte douteux fait refuser l'ensemble.

### Garde-fous
Inchangés : pas de série quotidienne punie, pas de peur de manquer, pas d'énergie, pas de tirage payant. Le bestiaire et les voies n'ont ni limite de temps ni rappel.

**Vérifications** : les tests sont désormais dans le dépôt (`tests/`). 82 vérifications automatiques passent : première partie au doigt, trois sauvegardes, réglages, vagues, nuits, son, guide, voies, installation hors ligne, missions, carte tactile, écrans en 390 et 340 px.

**Limites** :
- Ni le son ni la fluidité n'ont été jugés sur le téléphone de Renan.
- L'ajout à l'écran d'accueil n'a pas pu être essayé sur un vrai iPhone, seulement simulé.

**Sources** :
- Effacement des données par Safari après 7 jours, exemption des jeux de l'écran d'accueil : https://webkit.org/tracking-prevention/ , https://bugs.webkit.org/show_bug.cgi?id=209501 , https://developer.apple.com/forums/thread/710157
- Son et mode silencieux de l'iPhone : https://bugs.webkit.org/show_bug.cgi?id=237322
- Courbe de difficulté, pics et creux : https://gamedeveloper.com/design/doing-difficulty-right-fractal-curves , https://www.gamedeveloper.com/design/trinity-part-7-ramps-part-2
- Ennemis variés aux faiblesses propres : https://gameanalytics.com/?p=15620

## 2 vicies. Changement V3.0 : bastion, pièges et zoom (jeu 2D)

**Demande de Renan** : « tu peux encore améliorer la version 2D ». J'ai retenu la qualité visuelle, dans la suite des deux passes précédentes, et ajouté le zoom proposé à la fin de la V2.9.

**Diagnostic** (captures zoomées de ce que les V2.8 et V2.9 n'avaient pas touché) :
- le bastion au stade 2 ressemblait à une boîte en carton quadrillée, au stade 3 à un bloc gris ;
- le fossé était un rectangle noir, la mine un disque vert, les barbelés des cercles plats.

**Bastion** : le corps est peint une fois par stade, puis réutilisé (l'homme, les modules, le parapet avant et l'antenne restent animés).
- **Stade 2, fortin** : rangs de sacs de sable décalés et ombrés, plancher en bois, parapet de sacs, porte, meurtrières.
- **Stade 3, casemate** : béton coffré (joints, trous de banches), coulures de rouille, angles éclatés avec fers apparents, porte blindée, sacs au pied, trappe et ventilation sur le toit.
- **Stade 4, forteresse** : étages marqués, fenêtres éclairées, sombres ou barricadées, porte blindée à bande de danger, créneaux, projecteur, antenne à feu rouge clignotant.

**Pièges** :
- **Barbelés** : rouleaux de concertina ombrés, avec barbes, tendus entre deux chevaux de frise.
- **Mine** : à moitié enterrée dans une butte de terre, corps strié, antennes, voyant rouge quand elle est prête.
- **Fossé** : terre rejetée sur les bords, paroi du fond, fond boueux ; pieux taillés au niveau 2, nappe de flammes au niveau 3.
- **Lampadaires** : socle, bras courbé, tête et verre éclairé, fil qui pend quand la lampe est cassée.

**Zoom** :
- **Gestes** : pincer à deux doigts (jusqu'à 2,5 fois) ; glisser à un doigt pour se déplacer quand on est zoomé. La molette marche aussi sur ordinateur.
- **Vue entière** : un bouton sous la rose des vents ramène à la carte complète. Il n'apparaît qu'en zoom.
- **Bords** : la carte couvre toujours l'écran, on ne peut pas sortir de la zone de jeu.
- **Appui** : il est pris quand on relève le doigt sans l'avoir déplacé. Un glisser ne pose donc rien par erreur, et l'appui tombe juste à tous les niveaux de zoom.
- **Interface** : les pouvoirs et la rose des vents restent fixes. Le menu d'emplacement et les compteurs des routes suivent la carte.
- **Finesse** : au-delà de 1,35 fois, les personnages et le bastion sont repeints 1,8 fois plus fins (au plus 6 images par trame, sans à-coup). Le sol est regénéré en haute définition une fois le geste fini : même tirage, donc le même décor, sur la zone de jeu et 60 unités de marge (environ 11 Mo).
- Le zoom revient à la vue entière quand on change de carte.

**Vérifications** :
- **Tactile réel** (événements tactiles du navigateur) : le pincer zoome puis dézoome, le glisser déplace sans ouvrir de menu, l'appui sur un emplacement ouvre le bon menu une fois zoomé.
- **Souris** : la molette garde la case visée sous le pointeur.
- **Régression** : les tests t29 à t31 passent et les trois cartes s'affichent sans erreur.
- **Coût** : du même ordre zoomé que non zoomé. Pendant un déplacement, le masque de nuit est recalculé à chaque image (quelques millisecondes).

**Limites** :
- Les taches de sang et les corps restent à leur finesse d'origine : un peu flous en zoom maximal.
- Le rendu n'a pas été vu sur le téléphone de Renan.

## 2 undevicies. Changement V2.9 : personnages et effets (jeu 2D)

**Demande de Renan** : « rends le jeu 2D encore plus beau ».

**Diagnostic** (captures zoomées) :
- Les zombies, personnages principaux, n'étaient que des bulles : une ellipse, un rond et des bâtons.
- Venaient ensuite les soldats et les tours (plats), les flaques (on aurait dit des trous noirs) et la fumée (des disques gris).

**Zombies redessinés** en vrais personnages :
- Jambes et chaussures, torse aux épaules arrondies et ourlet déchiré, bras tendus avec mains.
- Visage : orbite, reflet de l'œil, bouche et dents, oreille, plaie.
- Lumière venant du haut à gauche et contour sombre net, qui les détache du décor.
- **Tenues** (19 en tout) :
  - Rôdeur : chemise et cravate, veste, tee-shirt, blouse d'hôpital.
  - Coureur : débardeur, maillot, sweat à capuche ; penché en avant, il court en balançant les bras.
  - Rampant : traîne ses moignons.
  - Bouffi : ventre veiné et pustules.
  - Blindé : tenue de police à visière, ou tenue militaire.
  - Cracheur : gorge gonflée et bave verte.
  - Hurleuse : robe et cheveux longs, bras levés.
  - Brute : épaules massives, os saillants, salopette ou torse nu.
  - Abomination : pointes d'os, gueule sur la poitrine, quatre yeux rouges.
- **Technique** :
  - Chaque personnage est peint une fois par tenue, sens et pas de marche (6 pas), à l'échelle de l'écran, puis réutilisé : une seule opération de dessin par zombie, quel que soit le détail.
  - Les grosses vagues ne sont donc plus simplifiées.
  - Le cache pèse environ 11 Mo sur un téléphone à écran très fin. Il est peint par petites portions pendant la construction (8 images par trame), pour éviter les à-coups en vague.
- **Touché** : éclair clair sur la silhouette. **Mort** : le zombie bascule en arrière (0,45 s), puis son corps reste couché au sol et s'efface avec le sang.

**Soldats et tours** :
- Soldats : bottes, sac à dos, gilet à poches, ombrage, casque à bord avec reflet.
- Tours :
  - mirador : plancher, échelle, sacs de sable sur la plateforme, tôle ondulée du toit ;
  - nid de mitrailleuse : bande de cartouches et caisse de munitions ;
  - mortier : obus en réserve ;
  - lance-flammes : bande de danger et vanne.
- Éclair de bouche en étoile pour l'homme et toutes les tours.

**Effets** :
- **Fumée** en bouffées douces (dégradé) au lieu de disques.
- **Feu et étincelles** en lumière additive ; les étincelles sont des traînées.
- **Débris** projetés en arc par les explosions ; fumée d'explosion plus longue.
- **Traçantes** dessinées par-dessus la nuit : elles luisent dans le noir.
- **Crépuscule et aube** : le noir tire vers l'orange au début et à la fin de la nuit.
- **Corbeaux** qui tournent au-dessus de la ville, de jour.
- **Flaques** refaites : formes irrégulières, plus claires (reflet du ciel), bord mouillé.

**Coût mesuré** (même scène, 45 à 60 zombies, navigateur sans carte graphique) : 22 à 28 ms par image avant, 22 à 27 ms après. Seules les premières images sont plus coûteuses, le temps de peindre les personnages.

**Vérifications** :
- Les tests t29 à t31 passent et les trois cartes s'affichent sans erreur.
- Le jeu lui-même ne change pas : la chute et les corps sont purement visuels.

**Limites** :
- Les corps s'accumulent sur les routes pendant les grosses vagues ; c'est voulu (ambiance), mais on peut les faire disparaître plus vite si la lecture en souffre.
- Les personnages sont plus petits que leur dessin ne le mérite sur un téléphone : de près ils sont détaillés, de loin on lit surtout la silhouette et la tenue.

## 2 duodevicies. Changement V2.8 : passe graphique de la carte (jeu 2D)

**Demande de Renan** : « améliorer la qualité graphique du jeu », pour les deux versions. La version VR est décrite plus bas (section 2 septdecies). Pour la version 2D, l'interface avait déjà été refaite en V2.4 ; cette passe porte sur la carte elle-même.

**Sol** (dessiné une seule fois au chargement de la carte, donc sans coût pendant le jeu) :
- **Terre** : touffes d'herbe sèche en bouquets, cailloux, fissures, flaques qui reflètent le ciel, papiers.
- **Trottoirs** en dalles jointes le long des routes et autour du bastion.
- **Asphalte** : grain, taches d'huile, rustines, plaques d'égout (jamais sous un emplacement de piège), fissures.
- **Éclairage** : lumière douce vers le bastion et bords assombris.

**Décor** : 20 objets par carte au lieu de 10. Les 10 premiers ne changent pas ; les 10 nouveaux ne sont jamais posés sur une route ni sur un emplacement.
- Murs de brique en ruine, fondations d'immeubles rasés, caisses militaires, épave calcinée, pile de pneus.
- Deux braseros (barils en feu) par carte, avec flammes animées et escarbilles.

**Nuit** :
- Les braseros éclairent (lumière vacillante) et comptent pour la précision des tours, comme les lampes : la lumière vue à l'écran est celle du calcul (au plus 0,55 dans un rayon de 34). Ils ne sont jamais au milieu d'une route, l'effet sur la difficulté est donc marginal.
- **Brume** qui dérive, visible surtout dans les flaques de lumière. Elle est intégrée au masque de nuit, sans passe plein écran.
- **Autres effets** : vignette de nuit, yeux des zombies qui luisent dans le noir (rouges pour l'Abomination, verts pour le Cracheur), cendres qui tombent.

**Combat** :
- Les zombies abattus laissent un **corps au sol**, qui s'efface avec le temps comme le sang.
- Les explosions ont une onde de choc.
- **Zombies** : contour et ombre sur le corps. **Sacs de sable** : reflet sur le dessus.

**Coût mesuré** (navigateur sans carte graphique, 60 zombies, même scène) : 17 à 19 ms par image avant, 18 à 21 ms après. L'écart est dans le bruit de mesure. Une première version (brume et vignette en passes plein écran) coûtait près du double ; elle a été remplacée.

**Vérifications** : les trois cartes s'affichent sans erreur, et les tests de régression t29 à t31 passent. La mission 3 a été rejouée par le joueur automatique, ancien et nouveau code : les résultats sont dans la variance habituelle (1 victoire sur 2 dans les deux cas).

**Limite** : le rendu n'a pas été vu sur le téléphone de Renan. Si la carte paraît trop chargée, on pourra alléger le décor par un réglage.

## 2 septdecies. Version VR (vr.html) : être l'homme au centre

**Demande de Renan** : jouer en VR sur son Meta Quest 2 en incarnant l'homme du bastion, avec le contrôle du personnage et le tir avec les différentes armes. Il a validé une version simple : une première version limitée, avec rechargement par bouton.

**Technique.**
- **Fichiers** : la page est `vr.html`. Le code source est dans `vr/src/main.js` et se compile avec `vr/build.sh` (esbuild) en `vr/jeu-vr.js`, three.js 0.187 inclus et minifié (environ 600 Ko).
- **Fonctionnement** : WebXR dans le navigateur du Quest, sans installation, servi en HTTPS par GitHub Pages. Un mode ordinateur (souris et clavier) sert aux essais.
- **Tests** : la logique et le rendu ont été testés au navigateur, et le chemin VR complet a été vérifié avec un Quest 2 émulé (IWER de Meta) : session, manettes, gâchette, A, B, stick, table au pointeur. Le ressenti dans un vrai casque n'a pas été testé.

**Ce que contient cette première version.**
- **Position** : debout sur le toit du bastion, 3 m au-dessus de la carte du Carrefour. Les routes s'ouvrent ainsi : Nord dès la vague 1, Sud à la 3, Est à la 5. Le joueur ne se déplace pas artificiellement (confort) ; le stick fait pivoter par crans de 45°.
- **Armes** (main droite) : pistolet 9 mm, fusil d'assaut 5,56 mm, fusil à pompe cal. 12 (9 plombs) et lance-grenades 40 mm (trajectoire en cloche).
  - Tir et réglages : la gâchette tire, A recharge, B change d'arme. Le recul est visuel, avec vibration de la manette et flamme de bouche. Le compteur de munitions est affiché sur l'arme.
  - Zones touchées : dégâts ×2,2 à la tête, ×0,7 aux jambes.
- **Lampe torche** (main gauche) : la gâchette gauche l'allume ou l'éteint. La nuit, c'est le moyen principal de voir.
- **Zombies** : Rôdeur, Coureur, Brute (à partir de la vague 4) et Abomination (vague 8), en modèles simples dessinés en série (instanciés), avec une démarche animée et des yeux qui brillent dans le noir. Ils suivent les routes, attaquent le pied du bastion et cassent les lampadaires qu'ils frôlent. Les lampadaires sont réparés à l'aube.
- **Table de commandement** (de jour) : un pupitre devant le joueur, utilisé au pointeur. On y trouve la carte miniature et ses 8 emplacements, l'achat des armes, des tours (mitrailleuse 7,62, mortier) et des lampes renforcées, la réparation du bastion et le lancement de la nuit.
- **Tours** : elles tirent seules. La nuit, elles ratent davantage ce qui est mal éclairé. La mitrailleuse change de bande tous les 100 tirs.
- **Stress et fatigue** : le stress monte avec la menace proche et les coups reçus. Il fait trembler l'arme (jamais la caméra), rétrécit la vision par une vignette et fait battre la manette gauche comme un cœur. La fatigue augmente le tremblement et allonge le rechargement.
- **Affichage au poignet gauche** : vague, zombies restants, barre du bastion, argent.
- **Sons synthétisés** : coups de feu, explosions, grognements spatialisés, coups contre le bastion.

**Calibrage.** Deux joueurs automatiques « humains » ont été utilisés. Chacun ne voit que dans son champ de vision ou à moins de 9 m, pivote à 170° par seconde au maximum et vise avec une erreur aléatoire.

| Joueur | Erreur de visée | Réaction | Vue de nuit | Résultat |
|---|---|---|---|---|
| Bon | 2° | 0,6 s | 18 m (30 m éclairé) | victoire, 45 % des PV perdus |
| Moyen | 3° | 0,8 s | 15 m (27 m éclairé) | mort à la vague 7 |

Les premiers réglages étaient beaucoup trop faciles : victoire sans aucun dégât. Les hordes sont passées à 14 + 7w + 0,9w² zombies, avec une résistance multipliée par 1 + 0,18(w−1) + 0,02(w−1)². Les Brutes arrivent dès la vague 4, et la résistance de l'Abomination est fixée à part.

**Retour de Renan après le premier essai sur Quest 2, et corrections.**
- **Arme mal tenue, canon vers le ciel** : l'arme et la lampe étaient fixées sur l'espace de préhension de la manette. Elles suivent maintenant le rayon de visée, celui du laser qui fonctionnait bien sur la table. Un réglage « Angle de l'arme » (plus bas, plus haut, par pas de 5°) sur la table permet de corriger finement ; il est mémorisé.
- **Se déplacer sur le toit** : le stick gauche fait marcher dans la direction du regard (1,6 m/s) ; le stick droit garde le pivot par crans. À l'ordinateur, on marche avec ZQSD ou WASD. La tête ne peut pas dépasser le parapet, même en marchant réellement dans la pièce. Vérifié sur Quest 2 émulé : arrêt à 3,05 m du centre dans chaque direction.

**Deuxième retour de Renan (« pas très beau mais fun ») et ajouts.**
- **Lampe montée sur l'arme** : chaque arme porte une lampe sous le canon, qui éclaire là où l'on vise. La gâchette gauche l'allume ou l'éteint. La main gauche est libre.
- **Rechargement par gestes** : c'est le mode par défaut, avec une bascule « gestes réels / bouton A » sur la table. Le pistolet et le fusil d'assaut ont un chargeur plus une cartouche chambrée.
  - Un chargeur est pris à la ceinture : main gauche serrée à plus de 50 cm sous les yeux, à plus de 20 cm de l'arme.
  - Il se met en place à moins de 10 cm du puits.
  - **Armer** :
    - A lâche le chargeur, qui tombe au sol.
    - Si la chambre est vide, il faut saisir la culasse (ou le levier d'armement) et la tirer de 5 cm vers soi. La culasse reste bloquée en arrière quand l'arme est vide.
    - Si on change de chargeur avec une cartouche encore chambrée, pas besoin de réarmer.
  - **Fusil à pompe** : un tube de 6 cartouches plus une chambrée ; on charge cartouche par cartouche par la fenêtre, puis un coup de pompe chambre. Entre deux tirs, la pompe se manœuvre seule.
  - **Lance-grenades** : un barillet de 6, chargé grenade par grenade.
  - **Repères lumineux** : ils clignotent sur l'arme là où amener la main ; une consigne apparaît au poignet. Le compteur affiche « ARMER » ou « CHARGEUR ».
  - **Test** : cycle complet vérifié sur Quest 2 émulé (18 tirs, chargeur lâché, pris, inséré, culasse tirée, tir ; fusil à pompe : 3 cartouches puis pompe).
- **Escalade** : quand la masse au pied d'une face atteint 4 (poids : Rôdeur 1, Brute 3), les zombies suivants grimpent au lieu de frapper.
  - Ils montent collés au mur à 0,75 m/s, enjambent les sacs de sable et marchent sur le toit vers le joueur. Leurs coups valent 80 % de leurs dégâts, une fois par seconde.
  - Les Brutes et l'Abomination restent en bas. Les tours ne tirent ni sur les grimpeurs ni sur le toit.
  - Le joueur a 100 PV, affichés au poignet. Ils remontent après 3 s sans coup, et entièrement à l'aube. À 0, « Vous êtes tombé ».
  - Un bandeau prévient la première fois par face : « Ils escaladent ! ».
- **Lance-grenades** : la grenade s'arme après 8 m, comme une vraie grenade de 40 mm (sinon elle ne fait que rebondir). Son souffle blesse aussi le joueur.
- **Calibrage avec l'escalade** : le bon joueur automatique gagne avec 14 % des PV du bastion ; le moyen tombe à la vague 7. Ces deux joueurs rechargent au bouton : les gestes réels seront plus lents.

**Limites.**
- **Visée** : l'alignement sur le rayon de visée reste à confirmer en main ; le réglage d'angle couvre l'écart.
- **Gestes** : les tolérances (10 cm, 5 cm de traction, ceinture à 50 cm sous les yeux) sont théoriques et seront à ajuster après essai.
- **Performance** : elle n'a pas été mesurée sur Quest 2. L'environnement compte 6 lumières sans ombres, les zombies sont dessinés en série et le décor est fusionné en quelques maillages.
- **Calibrage** : un bot n'a pas les difficultés d'un humain en VR (chercher dans le noir, se retourner). Le réglage final dépendra des essais de Renan.
- **Pas encore faits** : autres armes, autres cartes, sauvegarde.

**Troisième demande de Renan : « améliorer la qualité graphique » (passe VR).** Le style reste en volumes simples (lisible et léger pour le Quest 2), mais tout est maintenant texturé et éclairé. Le code graphique est séparé dans `vr/src/art.js`.
- **Textures** : toutes sont dessinées par le programme au chargement, sans fichier image.
  - Sol de terre et gravier, asphalte avec marquage et fissures.
  - Façades avec fenêtres, dont certaines s'allument la nuit.
  - Béton du bastion avec coulures et le pochoir « BASTION », toit en dalles.
  - Toile de jute des sacs, bois des caisses, sang, fumée, flammes.
- **Décor** :
  - Une ville en ruine de 46 immeubles avec toits cassés, épaves de voitures, gravats et barils.
  - Une lune et des étoiles, une lueur d'incendie à l'horizon nord-est et une brume au sol la nuit.
  - Des feux qui vacillent et fument, avec une lumière dynamique.
- **Bastion** : vrais sacs de sable (forme de coussin, teintes variées), caisses de munitions, jerricans, radio et ampoule.
- **Zombies** : 7 tenues au lieu d'une couleur unique.
  - Rôdeur : chemise et cravate, sweat à capuche, blouse d'hôpital. Coureur : maillot, débardeur. Brute : salopette. Abomination : pointes dorsales.
  - Peau maladive, bouche ouverte avec dents. Chaque zombie a une teinte légèrement différente.
- **Armes** : matériaux brillants (polymère, acier, bois, laiton) et détails.
  - Pistolet : stries de culasse et organes de visée. Fusil d'assaut : rails, frein de bouche, viseur point rouge.
  - Fusil à pompe : bois et pompe striée. Lance-grenades : barillet à 6 chambres.
  - La flamme de bouche est en étoile (3 plans).
- **Tours** : un tireur casqué derrière la mitrailleuse sur trépied, un servant derrière le mortier, les deux dans un cercle de sacs.
- **Effets** :
  - douilles en laiton éjectées à droite, qui rebondissent sur le toit ;
  - fumée de bouche et fumée d'explosion ;
  - flaques de sang au sol à la mort (anneau de 120, les plus anciennes disparaissent) ;
  - cônes de lumière sous les lampadaires.
- **Coût de rendu mesuré** (même scène, avant puis après) :
  - appels de dessin : de 41 à 83 ;
  - triangles : de 6 300 à 33 000 ;
  - lumières : 7 (la lumière des feux s'ajoute aux 6 existantes) ;
  - pas d'ombres portées.
  Le budget visé pour le Quest 2 était de 120 appels de dessin au plus ; le nombre de triangles reste très en dessous de ce que le casque supporte.
- **Vérifications** : tous les tests VR émulés repassés (parcours, table au laser, angle de l'arme, gestes de rechargement, escalade). Le bon joueur automatique gagne toujours (calibrage inchangé).
- **Limite** : la fluidité réelle (72 images par seconde) sur le Quest 2 n'est pas mesurée. Si l'image saccade, les premiers leviers sont la brume (transparence plein écran) et la lumière des feux.

## 2 sedecies. Prototype « Laboratoire » : la horde qui pousse (labo.html)

**Origine** : Renan a joué à un tower defense où l'on contient de l'eau. Le fluide ronge la berge sur laquelle reposent les tourelles, et une défaite garde l'argent. Sa question : si les zombies se comportent comme une horde qui s'accumule et pousse, le jeu devient-il plus inédit ? Il a validé trois points : un prototype séparé, une reprise à la dernière vague de contrôle avec l'argent gardé, et un arbre qui sert à acheter des tours à poser.

**Positionnement** : les ennemis-fluides existent déjà (Creeper World), de même que les hordes qui enfoncent les murs (They Are Billions). Le Laboratoire cherche ce qui reste rare : la pression de la horde, un placement qui la canalise, et des équipes qui craquent sous cette pression. En un mot : on ne tue pas la horde, on la canalise et on tient la ligne.

**1. Carte et déplacement.** Une carte, « Le verrou » : 9 × 13 cases, avec des routes, du terrain libre et des obstacles infranchissables (bâtiments, bus, conteneurs). Le bastion est en bas. Les entrées s'ouvrent ainsi : Nord dès la vague 1, Ouest à la 6, Est à la 11.
- Les zombies suivent un champ de flux, recalculé à chaque pose et toutes les 0,5 s pendant la vague.
- Le coût de passage d'une case vaut :
  - route 1, terrain 1,3 (on y marche à 82 % de la vitesse) ;
  - barbelés +1,6 ;
  - mur : +3 + PV/80 ;
  - tour : +6 + PV/45.
- Une route n'est donc jamais vraiment fermée : la horde attaque le point le moins coûteux, et un mur affaibli attire la suite.
- De jour, le trajet prévu depuis chaque entrée s'affiche en pointillés, avec un cercle sur la première défense qui sera attaquée.

**2. Pression.** Une défense qui bloque est attaquée par les zombies au contact. Ses dégâts par seconde valent la somme des dégâts des attaquants × (1 + 0,05 × masse en attente dans un rayon de 1,8 case, plafonnée à 30). Le poids d'un zombie dans la masse vaut 1 pour un Rôdeur, 3 pour une Brute et 6 pour l'Abomination. Le bastion subit la même règle, avec un coefficient réduit : 0,03 par unité de masse, plafonnée à 20. Les cases denses rougissent au sol, et une défense sous pression est cerclée de rouge.

**3. Débordement.** Un zombie entouré d'une foule dense (poids voisin ≥ 4 à moins de 22) frappe la tour la plus proche à portée de bras, même si elle n'est pas sur son chemin. C'est l'équivalent de la berge rongée : une tour posée contre le flot s'use.

**4. Escalade.** Si la masse accumulée devant un mur reste au-dessus de 12 pendant 2,5 s, le mur devient franchissable. Les zombies passent par-dessus, plus lentement et dessinés en hauteur. Dès que la masse dépasse 8, les zombies s'empilent visiblement contre le mur.

**5. Défenses, arbre et réserve.**
- **Types** :
  - barricade (40, 300 PV) ;
  - mur de béton (110, 950 PV) ;
  - barbelés (60, se traversent, ralentissent de 45 %, 5 dégâts/s, s'usent) ;
  - mitrailleuse, tireur d'élite, mortier, lance-flammes.
  Chaque défense a des points de vie et des fissures visibles.
- **L'arbre** (22 nœuds) : il débloque les types et porte des améliorations globales par type (dégâts, cadence, blindage, rayon), ainsi que la branche « Bastion et équipes ». Il s'ouvre de jour seulement.
- **La réserve**, en bas de la carte : on y achète les unités, puis on les pose sur n'importe quelle case libre, y compris pendant la vague (sauf sur une case occupée par un zombie).
- **Prix des unités** : il monte avec le nombre d'unités possédées, de 15 % par tour et de 5 % par mur.
- **De jour** : déplacement gratuit, revente à 50 %. Réparation à 50 % du prix au prorata des dégâts, majorée de 50 % pendant la vague.
- **Perte d'une défense** : une tour détruite laisse une ruine qui ralentit (dégagée à l'aube) et rend 25 % de son prix. Les défenses gardent leurs dégâts d'une vague à l'autre.

**6. Nuit et équipes.** Les vagues se jouent de nuit. Les zones éclairées sont le bastion, les abords des tours, les explosions et les zombies en feu.
- **Stress** : il monte avec la masse à moins de 70 et quand la tour est attaquée. Il est majoré dans le noir.
- **Probabilité de raté** : 3 % + 22 % × obscurité + 25 % × stress, avec un plafond à 60 %.
- **Où la voir** : la fiche d'une tour donne stress et précision ; une pastille orange ou rouge signale une équipe en panique.

**7. Défaite et reprise.** Les vagues 1, 6 et 11 sont des vagues de contrôle : la disposition de la carte est mémorisée à leur lancement. Après une défaite, on reprend à la dernière vague de contrôle.
- On garde l'argent, l'arbre et toutes les unités.
- La carte revient telle qu'au lancement, défenses réparées.
- Ce qui a été revendu depuis ne revient pas, ce qui empêche de revendre puis de récupérer.
- Les vagues rejouées rapportent autant : c'est le principe demandé par Renan, revenir plus fort.

**8. Calibrage.** Le joueur automatique (labbot.py) fait les choses suivantes :
- il achète l'arbre dans un ordre fixe ;
- il pose les murs sur le trajet prévu, 2 ou 3 cases avant le bastion ;
- il place les tours là où elles couvrent le mieux le trajet, en évitant le contact direct ;
- il répare sous 70 %.

| Réglage | Résultat (3 parties) |
|---|---|
| Hordes : 16 + 6w + 0,4w² zombies ; résistance (1 + 0,055(w−1) + 0,011(w−1)²) × (1 + 0,1 × max(0, w−11)) | première défaite à la vague 8 ou 9 |
| Bastion 1 200 PV, primes de 3 (Rôdeur) à 250 (Abomination), prime de fin de vague 30 + 8w | victoire en 4, 5 et 7 essais |
| Escalade et débordement | absents avant la vague 8 ; puis 5 à 50 débordements et jusqu'à 289 escalades par vague. L'escalade précède presque toutes les défaites |

**Essai d'une prime réduite de moitié sur les vagues rejouées** : le joueur automatique restait bloqué à la vague 11 (9 essais). La règle a été retirée.

**9. Limites et critiques.**
- **Courbe en marche d'escalier** : les vagues 1 à 6 ne coûtent aucun PV. Les vagues 8 à 12 tuent. Une fois l'arbre complet (vers la vague 11), les vagues 13 et 14 redeviennent faciles et seule l'Abomination de la vague 15 coûte des PV. L'arbre est fini, l'argent ne l'est pas.
- **Défaite encore brutale** : le signal d'alarme passe par les défenses perdues et la pression visible, pas par les PV du bastion. Une fois un mur escaladé, le bastion tombe vite.
- **Joueur automatique** : il ne vise pas, ne déplace rien, ne réagit pas pendant la vague. Un humain qui canalise bien trouvera le jeu plus facile ; un humain qui pose ses tours contre le flot les perdra.
- **Ce qui reste à décider** : faut-il un plafond aux reprises, un score selon le nombre d'essais, une deuxième carte, et faut-il porter la mécanique dans le jeu principal ?

## 2 quindecies. Changement V2.7 : la nuit, les équipes et des noms génériques

**Demande de Renan** : les zombies attaquent de nuit et le jour revient à la fin de chaque vague. Il veut un éclairage améliorable, des lumières que les zombies peuvent casser et une usure des tireurs (stress et fatigue) qui fait partir des tirs à côté. Les armes doivent aussi porter le nom de leur catégorie plutôt que celui d'un fabricant.

**1. Le jour et la nuit.** On construit de jour et on se bat de nuit. Au lancement d'une vague, l'écran s'assombrit en une seconde environ et un bandeau annonce « La nuit tombe ». À la fin de la vague, un autre bandeau annonce « Le jour se lève » avec la prime. Un appel anticipé enchaîne deux nuits ; le bandeau prévient alors : « Pas de repos pour les équipes ». Le bouton de vague affiche « Vague N · nuit ».

**2. L'éclairage.** Les lampes de la carte éclairent dans un rayon de 56 et le bastion dans un rayon de 72. Tout le reste est dans le noir. Trois améliorations s'achètent dans la fiche du bastion (section « Éclairage de nuit ») :

| Niveau | Nom | Coût | Effet |
|---|---|---|---|
| 1 | Lampes renforcées | 250 | lampes 30 % plus puissantes et trois fois plus solides (90 PV au lieu de 30) |
| 2 | Projecteurs | 700 | le bastion éclaire à 4 cases ; chaque tour éclaire ses abords |
| 3 | Fusées éclairantes | 1 600 | toutes les 15 s, une fusée éclaire pendant 8 s la horde la plus proche du bastion |

**3. Lampes cassables.** Un zombie à moins de 30 d'une lampe l'abîme à la moitié de ses dégâts par seconde ; les Brutes et l'Abomination l'abîment à 80 par seconde. Une lampe cassée lâche des étincelles et n'éclaire plus. Toutes les lampes sont réparées à l'aube. Une route sans lumière devient donc plus dure au fil de la nuit, et les lampes renforcées tiennent plus longtemps.

**4. Stress et fatigue.** Deux sortes d'équipes s'usent : celle du bastion (l'homme et les armes du bastion) et celle de chaque tour.
- **Stress** : il dépend de la menace dans un rayon d'environ une case et demie (Abomination 4, Brute 2, autres zombies 1, plafond à 12). Il est majoré dans le noir (facteur de 0,6 en pleine lumière à 1 dans le noir complet). Il monte vite et redescend lentement. Chaque coup reçu par le bastion ajoute 3 % au stress de son équipe.
- **Fatigue** : elle augmente de 0,6 % par seconde quand l'équipe tire et de 0,15 % sinon. Elle ne retombe pas pendant la nuit.
- **Aube** : le stress revient à zéro et la fatigue est réduite de 65 %. Enchaîner les vagues par appels anticipés coûte donc de la précision.

**5. Tirs à côté.** À chaque tir, la probabilité de rater vaut :
3 % de base (2 % pour le tireur d'élite)
+ 22 % × obscurité sur la cible
+ 12 % × stress + 15 % × fatigue,
avec un plafond à 65 %.

Le raté est simulé physiquement, sans tirage caché :
- une balle part avec un angle qui la fait passer juste à côté du zombie visé, et peut toucher un autre zombie ;
- la gerbe du fusil à pompe est déviée ;
- l'obus, la grenade ou la roquette tombe à côté du point visé ;
- les lance-flammes ne ratent pas ;
- un zombie en feu se voit dans le noir et compte comme éclairé.

**6. Ce que voit le joueur.**
- Le sélecteur d'arme indique « précision X % » dès qu'elle passe sous 92 %.
- L'en-tête du menu d'une tour donne sa précision pendant la vague.
- La fiche d'une défense a une ligne « Équipe » : stress, fatigue, précision.
- Une pastille d'alerte apparaît sur la carte quand une équipe passe sous 82 % de précision ; elle devient rouge sous 65 %.
- Le bilan de vague affiche « Tirs partis à côté cette nuit ».
- Les lampes ont trois états : ampoule éteinte le jour, halo la nuit, ampoule brisée.

**7. Trois cartes de ravitaillement.**
- Jumelles de vision nocturne : la pénalité d'obscurité est divisée par deux (1 exemplaire au plus).
- Discipline de feu : le stress baisse de 40 % par carte (2 au plus).
- Café et rations : la fatigue monte deux fois moins vite (1 au plus).

**8. Noms génériques.** Plus aucun nom de fabricant ni de modèle dans le jeu.

| Avant | Maintenant (nom court) |
|---|---|
| arme de départ | Pistolet 9 mm (Pistolet) |
| PM | Pistolet-mitrailleur 9 mm (PM 9 mm) |
| fusil à pompe | Fusil de combat calibre 12 (Fusil à pompe) |
| fusil d'assaut | Fusil d'assaut 5,56 mm |
| fusil de précision de l'homme | Fusil de précision 7,62 mm (Fusil 7,62) |
| mitrailleuse légère | Mitrailleuse légère 5,56 mm |
| lance-grenades | Lance-grenades 40 mm |
| fusil lourd | Fusil anti-matériel 12,7 mm (Anti-matériel) |
| lance-flammes de l'homme | Lance-flammes dorsal |
| arme antichar | Canon sans recul 84 mm (Sans recul) |
| arme finale | Lance-roquettes thermobarique (Thermobarique) |
| nid de mitrailleuse, niv. 1 à 3 | Mitrailleuse 7,62, Mitrailleuse jumelée, Mitrailleuse lourde 12,7 |
| tireur d'élite, niv. 1 à 3 | Fusil de précision, Fusil de précision semi-auto, Fusil anti-matériel |

**9. Calibrage.** Le jeu reste joué par des joueurs automatiques qui achètent à chaque vague. Le joueur « équilibré » achète l'éclairage aux vagues 2, 5 et 8.
- **Taux de ratés mesurés** : 23 à 30 % sans éclairage, 13 à 18 % avec les trois niveaux.
- **Compensation** : sans elle, la nuit retirait 20 à 30 % de puissance de feu réelle. Le budget des hordes est donc multiplié par `NIGHT_K = 0,76` : à puissance égale, les hordes sont 24 % moins résistantes. Avec 0,85 puis 0,8, la partie Normal tombait aux vagues 13 à 26. Avec 0,76, elle tient jusqu'à 28 avec de lourdes pertes après la vague 20, comme en V2.6.
- **Arrivée des Brutes** : la première Brute arrive désormais seule. Auparavant, trois Brutes arrivaient d'un coup, plus une quatrième toutes les 3 vagues. En Cauchemar, une partie sur deux mourait à la vague 9, sans aucun dégât avant. Ce défaut existait déjà en V2.6 (mesuré : 9 et 18). Depuis la correction, le Cauchemar tombe aux vagues 17 et 20, avec de premières pertes à la vague 9.
- **Mission 1** : la résistance des hordes passe de 1,25 à 1,1. Le joueur automatique qui achète à chaque vague mourait une fois sur trois à la vague 11, d'un coup. Sur 8 parties, il gagne désormais 7 fois.

| Cas | V2.6 | V2.7 |
|---|---|---|
| Normal, joueur équilibré | tient jusqu'à 28 | tient jusqu'à 28 (2 parties sur 2), pertes fréquentes après la vague 20, jusqu'à 98 % en une vague |
| Cauchemar | morts aux vagues 9 et 18 | morts aux vagues 17 et 20 |
| Mission 1 | 2 morts à la vague 9 (achats à chaque vague) | 7 victoires sur 8, défis Génie et mitrailleuses gagnés 2 sur 2 |
| Mission 2 | 2 victoires sur 2 | 2 victoires sur 2 (1 étoile, 65 et 78 % de PV perdus) |
| Mission 3 | 1 victoire sur 2 | 2 victoires sur 2 (1 et 2 étoiles, 56 à 69 % de PV perdus) ; défi Génie 2 sur 2 |

**10. Limites connues.**
- **Joueur humain** : le joueur automatique ne vise pas lui-même, il ne place pas ses lampes et ne fait pas de choix tactiques de nuit. Un humain qui éclaire les bonnes routes ratera moins ; un humain qui enchaîne les appels anticipés ratera plus. Le réglage de `NIGHT_K` reste à vérifier sur les retours de Renan.
- **Spirale de stress** : quand une horde atteint le bastion, le stress monte, la précision baisse et la horde avance encore. Le joueur peut perdre beaucoup de PV en une seule vague. La pastille d'alerte et les fusées éclairantes donnent un signal d'alarme et un moyen d'agir, mais l'effet reste brutal.
- **Mission 1** : quand elle tourne mal, la défaite tombe encore en une seule vague (la 11), sans dégâts avant.

## 2 quattuordecies. Changement V2.6 : moteur de cartes et campagne « Apocalypse »

**Décision de Renan** : rendre d'abord les cartes interchangeables, puis faire 3 missions d'essai de 12 à 15 vagues, avec des défis par mission. Le monde Far West viendra plus tard sur le même moteur, une fois les missions validées.

**1. Moteur de cartes.** La carte n'est plus écrite en dur : `MAPS` décrit pour chaque carte le bastion, les routes (avec leur vague d'ouverture), les emplacements de tours, les emplacements de pièges et les graines du décor et du sol. `loadMap(id, ouvertures)` reconstruit routes, emplacements, décor, sol et lumières. La partie libre et le défi du jour restent sur « Le carrefour », identique à la V2.5.

**Règles de dessin d'une carte** (rappelées dans le code) :
- grille de 9 x 13 cases, routes en lignes droites qui finissent au bastion ;
- coins du haut libres : une entrée par le haut seulement dans les colonnes 2 à 4, et une entrée par le bas à partir de la colonne 3 (le sélecteur d'arme occupe le coin bas gauche) ;
- un fort de 3 x 3 cases autour du bastion ;
- des pièges espacés d'au moins une case, aucun juste au-dessus du bastion ;
- des tours au bord des routes, en privilégiant les cases qui couvrent deux routes.

**2. Les trois missions**

| Mission | Carte | Vagues | Routes | Nouveautés | Abominations |
|---|---|---|---|---|---|
| 1. Le poste avancé | bastion bas, longue route du nord en lacets, route de l'est à la vague 6 | 12 | 2 | arbre réduit : nid, tireur d'élite, barbelés, mines ; Coureurs, Rampants, Bouffis | 1 à la vague 12 |
| 2. La raffinerie | bastion haut, routes ouest et est dès le départ, sud à la vague 7 | 14 | 3 | mortier, fossé, bunker à étage ; Blindés, Cracheurs | 1 à la vague 7, 2 à la vague 14 |
| 3. Le carrefour | la carte de la partie libre, est à la vague 7 | 15 | 3 | tout l'arsenal ; Hurleurs, Brutes | 1 à la vague 8, 2 à la 12, 3 à la 15 |

Chaque mission a sa propre échelle de difficulté :
- `eff0` (point de départ) et `pace` (progression par vague), sur la même échelle que la partie libre ;
- son argent de départ : 400, 700 et 1 000 ;
- la résistance des hordes : 1,25, 1,0 et 0,64 ;
- les nœuds de l'arbre absents, ainsi que tout ce qui en dépend.

En mission, l'Abomination compte pour 55 % de son poids habituel dans le budget de la vague. Sans cela, les vagues ordinaires étaient triviales et toute la mission se jouait sur le boss final.

**3. Étoiles.** Elles se calculent sur les PV perdus par le bastion sur toute la mission, rapportés à ses PV maximum en fin de mission :
- 3 étoiles sous 20 % ;
- 2 étoiles sous 60 % ;
- 1 étoile au-delà.

Chaque nouvelle étoile rapporte 5 insignes, en plus des insignes gagnés par vague. Une mission s'ouvre quand la précédente est gagnée.

**4. Défis**, ouverts après une première victoire sur la mission (15 insignes la première fois) :
- **Génie** : aucune tour. Pièges, bastion (couronne, Claymore) et l'homme. La racine de l'arbre est offerte. Les hordes y sont 15 % moins résistantes.
- **Arsenal unique** : une seule sorte de tour (mitrailleuses en mission 1, mortiers en mission 2, tireurs d'élite en mission 3). Pièges et bastion permis.

**5. Écrans.**
- Titre : « Campagne » et « Partie libre ».
- Campagne : une fiche par mission, avec son numéro, ses étoiles, les boutons Jouer ou Rejouer, les défis et l'état réussi.
- Briefing : le contexte, « Au programme », la règle des étoiles ou celle du défi.
- Fin de mission : grandes étoiles, ce qu'il faut pour l'étoile suivante, les récompenses, puis « Mission suivante », « Campagne », « Rejouer » et « Partager ».
- En cas de défaite en mission : « Rejouer la mission » et « Campagne ».
- Une mission en cours se sauvegarde et se reprend comme une partie libre.

**Calibrage** (joueurs automatiques, 2 parties par cas) :
- **Mission 1** (achats toutes les 2 vagues) : profil équilibré, 3 puis 2 étoiles. Défi Génie gagné 2 fois sur 2 (1 étoile). Mitrailleuses seules : 2 sur 2.
- **Mission 2** (achats à chaque vague) : profil équilibré, 1 puis 2 étoiles. Défi Génie gagné 1 fois sur 2. Mortiers seuls : 2 sur 2, de justesse.
- **Mission 3** (achats à chaque vague) : profil équilibré, 1 victoire (1 étoile) sur 2. Avec des achats toutes les 2 vagues, défaite aux vagues 8 à 10. Défi Génie gagné 1 fois sur 2. Tireurs d'élite seuls : 2 sur 2 (2 étoiles).
- **Limite** : les vagues du début restent faciles pour un joueur qui construit vite. Les retours de Renan régleront la mission 1, qui sert d'apprentissage.

## 2 terdecies. Changement V2.5 : lisibilité autour du bastion

**Retours de Renan** :
- un texte restait sous les compteurs de zombies des routes ;
- une rose des vents aiderait à s'orienter ;
- les deux emplacements de pièges collés au bastion (routes Nord et Sud) et les trois nids autour du bastion se mélangeaient visuellement avec la couronne de barbelés.

**Corrections.**
- **Compteurs des routes** : seulement le crâne et le nombre. Le nom de la route reste lu par les lecteurs d'écran et apparaît dans la bulle quand on touche le compteur.
- **Rose des vents** dans le coin haut gauche (N, S, E, O ; le Nord en doré), en face des pouvoirs en haut à droite. Elle ne capte pas les appuis.
  - *Règle pour les cartes futures* : garder libre le coin haut gauche (colonnes 0 et 1, au-dessus de la rangée 0) comme le coin haut droit.
- **Couronne de barbelés redessinée.** Ce n'est plus un cercle de 1,5 case qui traversait les nids et les pièges. C'est un carré aux coins arrondis qui suit le bord extérieur du « fort » : le bastion et ses 8 cases voisines.
  - Les trois nids d'angle et le piège collé au Sud sont à l'intérieur ; la couronne passe derrière les sacs de sable.
  - Elle croise les routes à 60 unités du centre, là où commence son effet (rayon de ralentissement de 60 à 68).
  - Une seule bande, posée sur la limite des cases, avec des piquets hors des routes : elle ne déborde plus sur les emplacements voisins. Le niveau se lit à la densité des spires (1 à 3 brins).
- **Emplacement de piège Nord déplacé** de la case collée au bastion (4,5), cachée par le bâtiment dès qu'il grandit, au virage de la route Nord (4,4). Une partie sauvegardée avec un piège en (4,5) le retrouve en (4,4).
- **Pièges de la route Nord espacés** (retour de Renan : deux cases collées après le déplacement). Ils passent en (5,1), (7,2), (6,4) et (4,4), toujours séparés d'au moins une case. Les pièges des parties sauvegardées suivent.
- **Barre du haut** : la vie du bastion affiche le nombre seul (la barre montre la proportion) pour ne plus être coupée au-delà de 1 000 PV.

## 2 duodecies. Changement V2.4 : refonte visuelle

**Demande de Renan** : une barre du haut aussi belle que celle du bas, des menus d'évolution et un bilan plus beaux, et un travail visuel d'ensemble, sur le modèle des meilleurs jeux.

**Principes retenus** (pratiques reconnues du jeu mobile) :
- les ressources s'affichent en icône plus chiffre, ancrées dans les coins (Bloons TD 6, Kingdom Rush) ;
- peu d'informations à l'écran pendant l'action ;
- des chiffres gros et gras ;
- un style unique partout (Clash Royale) : panneaux sombres à liseré, boutons épais à biseau, une seule couleur d'action (kaki doré) ;
- vert pour ce qui va bien, orange pour l'alerte, rouge pour le danger.

**Barre du haut.**
- Trois blocs : Vague (crâne), Argent (pièce, chiffre doré), Bastion (bouclier, PV en gros et barre de vie dessous, qui clignote sous 35 % pendant une vague).
- À droite, la vitesse et un bouton Pause à icône. La pause ouvre un menu (Reprendre, Son activé ou coupé) : le bouton Son quitte la barre pour laisser de la place à la vie du bastion.
- Sur un écran étroit (moins de 370 px), les petits libellés disparaissent.

**Arbre d'évolution.**
- En-tête : titre, argent dans une pastille, fermeture par une croix ronde. Zoom par boutons ronds à icône.
- Nœuds arrondis. Un nœud acquis est doré et lumineux. Un nœud achetable avec l'argent disponible pulse en doré et son prix devient une pastille dorée. Un nœud verrouillé est estompé, et le nœud sélectionné est cerclé de blanc chaud.
- Fiche du nœud : grande vignette, statut en pastille (Acquis, Disponible, Verrouillé), niveaux en cartes, et un grand bouton doré « Débloquer · prix ».

**Bilan.**
- Le bandeau de fin de vague porte une icône (coche verte si le bastion est intact, sinon alerte rouge), le résultat et la prime. Il a un bouton « Bilan » doré et une croix. Il se cache quand un menu de la carte est ouvert.
- La fiche du bilan ouvre sur trois tuiles (abattus, état du bastion, primes). Suit « Qui a tenu la ligne » : un classement numéroté, le premier en or, avec une barre de part des dégâts.
- La prochaine vague s'affiche en pastilles de couleur par type de zombie. Une jauge de puissance de feu porte un repère (vert au-dessus, orange un peu sous, rouge nettement sous).

**Ensemble.**
- Fiches : en-tête plus marqué, fermeture par croix ronde (les doubles « Fermer » ont été retirés), titres de section soulignés d'un filet.
- Cartes et menus de la carte : arrondis, liseré, prix en pastille dorée.
- Écrans (titre, difficulté, ravitaillement, Quartier général, défaite, victoire, pause) : présentés dans un cadre.
- Les cartes de ravitaillement gagnent un relief et une catégorie en pastille. Le bandeau de vague passe en majuscules.
- Toutes les animations respectent le réglage « réduire les animations » de l'appareil.

## 2 undecies. Changement V2.3 : rythme des achats, réalisme étendu, nouvelle barre de commande

**Retours de Renan** (victoire en Normal en V2.2, avec quelques dégâts rattrapés par les réparations) :
- l'arbre ne doit s'ouvrir qu'entre deux vagues, mais ce qui est déjà débloqué doit rester achetable pendant l'assaut ;
- les tireurs d'élite doivent recharger, et les armes du bastion suivre les mêmes règles que les tours ;
- le texte de l'option du lance-flammes débordait du bouton ;
- les pouvoirs doivent aller en haut à droite, et cet endroit doit rester libre sur les cartes futures ;
- la fin de partie doit punir un mauvais placement en Normal, et le Cauchemar doit éliminer, dur dès la vague 15 ;
- la fiche du bas recouvrait à moitié les trois boutons ;
- l'arme de l'homme doit se choisir dans un menu déroulant, et la barre du bas doit être plus belle, sur le modèle des bons jeux mobiles.

**1. L'arbre seulement entre deux vagues.** Pendant une vague, l'onglet Arbre affiche un cadenas et refuse de s'ouvrir avec un message. Tout achat de nœud est refusé : étage du bastion, installation d'un module, déblocage d'un bonus ou d'une arme. Reste achetable pendant l'assaut tout ce qui est déjà débloqué :
- construire une défense débloquée ;
- monter une défense jusqu'au niveau débloqué ;
- les options par tour (canon, réservoir, chargeur) ;
- les améliorations de l'arme de l'homme ;
- les niveaux des modules et les rangs des bonus ;
- la réparation.

Un niveau non débloqué affiche « arbre après la vague ». La règle « l'arbre débloque, la carte améliore » devient aussi une règle de rythme.

**2. Tireurs d'élite : chargeurs.**
- Fusil de précision : 10 coups, rechargement en 3 s. Semi-auto : 20 coups, 2,8 s. Anti-matériel : 7 coups, 3,5 s.
- Rechargement tactique quand la tour n'a plus de cible depuis 1 s et que son chargeur est entamé de 30 %.
- Option « Grand chargeur » (350) : chargeur +50 %, rechargement 35 % plus rapide.
- Sur la carte, une barre de munitions sous la tour, puis un cercle doré pendant le rechargement.

**3. Armes du bastion : mêmes règles que les tours.**
- La 12,7 du bastion se comporte comme la mitrailleuse lourde du nid : 70 tirs, puis canon changé en 5 s.
- Le lance-flammes fixe se comporte comme la tour lance-flammes du même niveau.
- Les options « Canon de rechange » (300) et « Grand réservoir » (450) s'achètent dans la fiche Bastion.
- Mêmes jauges que les tours.

**4. Menus.** Les options par tour ont des libellés courts (« Canon de rechange », « Réservoir +50 % », « Chargeur +50 % »). Les boutons du menu d'une défense se partagent la largeur et le menu reste dans l'écran.

**5. Pouvoirs en haut à droite**, sous la barre du haut, au-dessus de la carte. Leur taille s'adapte (34 à 46 px).
- **Règle pour les cartes futures** : garder libre le coin haut droit, c'est-à-dire la bande au-dessus de la rangée 0, colonnes 5 à 8. Aucune entrée de route ni aucun emplacement à cet endroit.

**6. Fin de partie** : PV des hordes multipliés en fin de partie (`lateMult`).

| Difficulté | Base | Montée en fin de partie | Effet |
|---|---|---|---|
| Normal | 0,72 | +3,5 % par vague après la vague 19 | x1,21 à la vague 25, x1,32 à la vague 28 |
| Cauchemar | 0,79 | +5 % par vague après la vague 12 | x1,15 à la vague 15, x1,40 à la vague 20, x1,65 à la vague 25 |
| Facile | 0,35 | aucune | |

Calibrage (joueurs automatiques) :
- **Normal**, achats à chaque vague : 2 parties sur 2 tenues jusqu'à la vague 28. Chacune a 6 vagues à plus de 20 % de pertes à partir de la vague 18, avec des pics à 41 et 48 %.
- **Normal**, achats toutes les 2 vagues : balayé aux vagues 11 et 12.
- Un essai à 0,74 avec la montée dès la vague 18 faisait tomber le joueur automatique fort aux vagues 22 et 25. C'était plus qu'une hausse légère, donc ce réglage n'a pas été retenu.
- **Cauchemar**, achats à chaque vague : éliminé aux vagues 17 et 19.
- **Facile**, achats toutes les 2 vagues : victoire, sans perte ou presque.

**7. Fiche du bas.** Fermée, la fiche glissait sous la carte et recouvrait la barre du bas. C'est corrigé : la scène découpe ce qui dépasse, et la fiche est masquée une fois fermée. On peut aussi la fermer en glissant son en-tête vers le bas.

**8. Barre de commande** (inspirée de Kingdom Rush, de Bloons TD 6 et des barres de navigation de Clash Royale) :
- **Deux onglets à icône** à gauche, l'Arbre (nœuds reliés) et le Bastion (tour crénelée). L'onglet actif est souligné et coloré en kaki. L'Arbre porte une pastille (nombre de déblocages abordables) ou un cadenas pendant la vague.
- **Un grand bouton d'action** à droite, sous le pouce, avec le crâne des entrées de route. Il a quatre états :
  - « Lancer la vague / Vague 7 », kaki, avec un léger battement (supprimé si l'appareil demande moins d'animations) ;
  - « Dernière vague » avant la victoire ;
  - pendant la vague, « Vague 7 en cours / 95 zombies restants », sombre, avec le remplissage de la progression ;
  - « Appeler maintenant / Vague 8 · +prime », orange.
- **Sélecteur d'arme de l'homme** : un bouton en bas à gauche (icône, nom, munitions en direct ou « rechargement... »). Il déroule vers le haut la liste des armes possédées avec leurs caractéristiques, l'arme équipée en kaki. Un appui sur la carte referme la liste.

## 2 decies. Changement V2.2 : réalisme des armes et difficulté relevée

**Retour de Renan** : victoire en Normal sans qu'un seul zombie atteigne le bastion, avec 72 508 d'argent non dépensé à la vague 28. Les trois pouvoirs, en bas à droite, cachaient l'arrivée des routes Sud et Est, et leurs libellés n'apportaient rien. La réparation d'urgence pouvait être déclenchée à pleins PV, ce qui gaspillait son temps de recharge.

**Diagnostic** (partie simulée) : le joueur automatique avait tout acheté vers la vague 24 ; au-delà, l'argent ne servait plus à rien. Les tours tiraient sans interruption. Le calibrage V2.1 supposait un humain moins fort que les joueurs automatiques : c'était faux pour un bon joueur.

**Choix de Renan** : les trois mécaniques réalistes, une « victoire exigeante » en Normal (un bon joueur gagne, mais perd des PV sur les vagues de boss et peut échouer une partie sur trois), et pour l'économie, des revenus plus bas ainsi que de nouvelles dépenses.

**1. Chargeurs de l'homme.** Capacités réelles et temps de rechargement :

| Arme | Chargeur | Rechargement |
|---|---|---|
| Pistolet 9 mm | 17 | 1,6 s |
| PM 9 mm | 30 | 2,2 s |
| Fusil à pompe | 7 | 3,5 s |
| Fusil d'assaut | 30 | 2,4 s |
| Fusil 7,62 | 20 | 2,8 s |
| Mitrailleuse légère | bande de 200 | 6 s |
| Lance-grenades | 6 | 4 s |
| Anti-matériel | 7 | 3,5 s |
| Lance-flammes dorsal | réservoir de 8 s | 6 s |
| Sans recul, thermobarique | 1 | 2,4 s, 3 s |

- Pendant une accalmie (aucune cible depuis 0,8 s), l'homme recharge de lui-même si son chargeur est entamé de plus de 30 %.
- Une quatrième amélioration par arme, « Chargeur » (« Réservoir » pour le M2) : chargeur +50 % et rechargement 35 % plus rapide.
- Sur la carte, une barre au-dessus de l'homme montre les munitions, et un cercle doré la progression du rechargement.

**2. Surchauffe des mitrailleuses.**
- Les nids de mitrailleuse surchauffent après 60 tirs pour la mitrailleuse 7,62, 100 pour la jumelée et 70 pour la lourde 12,7. Le canon est alors changé en 4 s, ou 5 s pour la 12,7.
- Le canon refroidit dès que la tour cesse de tirer.
- Achat par tour, dans son menu : « Canon de rechange » (300). La surchauffe survient 40 % plus tard et le canon est changé deux fois plus vite.
- La mitrailleuse 12,7 du bastion suit la même règle : 80 tirs, puis 5 s d'arrêt.
- Sur la carte, une barre de chaleur s'affiche sous la tour, puis un cercle rouge pendant le changement de canon.

**3. Réservoirs des lance-flammes.**
- Les tours lance-flammes tirent 7, 8 ou 9 s selon le niveau, puis remplissent leur réservoir en 5 à 5,5 s. Elles se rechargent à moitié vitesse quand elles ne tirent pas.
- Achat par tour : « Réservoir supplémentaire » (450), réservoir +50 % et remplissage 35 % plus rapide.
- Le lance-flammes fixe du bastion tire 9 s, puis s'arrête 5 s.
- Entre deux vagues, tout est rechargé, refroidi et rempli.

Ces trois règles réduisent la puissance de feu réelle de 20 à 50 % selon l'arme (le lance-grenades est le plus touché). Elles créent surtout des trous dans le tir pendant les grosses hordes : alterner les types de tours et les placer pour qu'elles se relaient devient utile. La puissance de feu affichée en tient compte, et le repère conseillé a été abaissé en conséquence (x0,8).

**4. Économie.** Les revenus sont réduits de 8 % au début, puis de 28 % dès la vague 19 (`eco(w)`). Cela vaut pour les primes par zombie, la prime de fin de vague, l'appel anticipé et la carte Ravitaillement. Le début de partie reste abordable, et la fin n'est plus saturée. En simulation, le joueur automatique dépense désormais tout son argent jusqu'à la vague 24.

**5. Difficulté** (PV des hordes) :

| Difficulté | Avant | Après |
|---|---|---|
| Facile | 0,38 | 0,35 |
| Normal | 0,63 | 0,72 |
| Cauchemar | 0,76 | 0,79 |

**Calibrage V2.2** (joueurs automatiques, jusqu'à la vague 26) :
- **Normal**, achats à chaque vague, profils équilibré et Génie : 4 victoires sur 4. Chaque partie a des pertes sur 8 à 12 vagues, dont 2 à 5 vagues à plus de 20 %, avec un pic de 78 %.
- **Normal**, achats toutes les 2 vagues : 1 victoire sur 2 (avec 7 vagues à plus de 20 %). L'autre partie a été balayée en une vague, à la vague 11.
- **Cauchemar**, achats à chaque vague : 1 victoire sur 2. L'autre partie a été balayée à la vague 13.
- **Facile**, achats toutes les 2 vagues, mesuré à 0,38 avant la baisse à 0,35 : victoire sans perte pour le profil équilibré. Le profil Génie tombe à la vague 24.
- Le directeur de vagues amortit encore : il baisse jusqu'à 15 % les PV des vagues suivantes quand le bastion souffre. Un très bon joueur ne profite pas de cet amortissement.

**6. Interface.**
- Les pouvoirs forment une colonne à gauche, entre les routes Nord et Sud : cette zone n'a ni chemin ni emplacement. Ils n'ont plus de libellé, seul le nom reste lu par les lecteurs d'écran.
- La réparation d'urgence est grisée et refuse de partir quand le bastion est à pleins PV.

## 2 nonies. Changement V2.1 : donner envie de rejouer

**Demande de Renan** : rendre le jeu plus « addictif », avec des leviers appuyés sur des études. Les cinq leviers proposés ont été ajoutés.

**Garde-fous retenus.** Aucune série quotidienne punie si on la rate, aucun compte à rebours pour créer la peur de manquer, aucune jauge d'énergie, aucun tirage payant. Les messages de « presque gagné » n'affichent que des faits réels de la partie. Le but est l'envie de rejouer, pas la compulsion.

**1. Une partie plus courte : victoire à la vague 25.** Une victoire à 40 vagues demandait une longue session ; une partie courte se relance plus facilement.
- Chaque vague vaut 1,6 vague de l'ancienne échelle (`eff(w) = 1 + 1,6 (w - 1)`). La difficulté, la taille des hordes, les dégâts et les revenus suivent cette échelle : la vague 25 correspond à l'ancienne vague 39.
- Routes : Sud à la vague 4, Est à la vague 9. Abomination toutes les 6 vagues (une de plus toutes les 6). Brutes toutes les 3 vagues à partir de la vague 9. Carte de ravitaillement toutes les 3 vagues.
- Nouveaux records (les anciens étaient comptés sur 40 vagues).

**2. Un écran de défaite qui apprend quelque chose et relance.**
- Ce qui a percé : la route qui a fait le plus de dégâts au bastion (en %) et les deux types de zombies en cause, avec une piste concrète selon le type.
- Les « presque » réels : nouveau record, écart avec le record s'il est de 3 vagues ou moins, vagues restantes avant la victoire s'il en reste 5 ou moins, PV restants de l'Abomination s'il lui en restait moins de 35 %.
- Le prochain avantage du Quartier général et le nombre d'insignes qui manquent (effet de gradient vers le but).
- « Rejouer » en un appui avec les mêmes réglages ; « Difficulté », « Quartier général » et « Partager » à côté.

**3. Niveaux de menace (sur le modèle de l'Ascension de Slay the Spire et de la Chaleur de Hades).** Cinq contraintes cumulées, débloquées une à une en gagnant au niveau précédent (Normal ou Cauchemar) :

| Niveau | Contrainte |
|---|---|
| 1 | zombies 10 % plus rapides |
| 2 | PV du bastion -15 % |
| 3 | argent -10 % |
| 4 | PV des hordes +12 % |
| 5 | une Abomination de plus à chaque vague de boss |

Insignes : +25 % par niveau. Le niveau se choisit sur l'écran de difficulté ; les records gardent le plus haut niveau gagné.

**4. Dix défis secondaires**, récompensés une seule fois en insignes (5 à 20) : gagner en Normal, en Cauchemar, sans tireur d'élite, sans réparer le bastion, en Menace 3 ; achever une Abomination au lance-flammes ; appeler 10 vagues en avance ; tenir 8 vagues de suite sans perdre un PV ; atteindre la vague 8 avec le seul pistolet ; terminer un défi du jour. Ils donnent des buts variés et poussent à essayer d'autres façons de jouer (théorie de l'autodétermination : sentiment de compétence et d'autonomie).

**5. Défi du jour.** La même partie pour tout le monde le même jour : composition des vagues tirée d'une graine liée à la date, une contrainte du jour parmi cinq (zombies rapides, bastion fragile, disette, grande meute, nuit des Abominations), difficulté Normal, sans les avantages du Quartier général. Le meilleur résultat du jour est conservé ; le bouton « Partager » envoie le résultat (partage du téléphone, sinon copie). Rater un jour ne fait rien perdre.

**Calibrage V2.1** (joueurs automatiques, 2 parties par cas, jusqu'à la vague 30) :
- Normal, achats à chaque vague ou toutes les 2-3 vagues, profils équilibré et Génie : 6 victoires sur 7. En mode infini, morts aux vagues 36 et 40, ou survie jusqu'à la fin du test (40 ou 45). C'est proche de la V2.0 (morts entre 59 et 70 sur l'ancienne échelle, soit 37 à 44 sur la nouvelle).
- Effondrements possibles avant la victoire, comme avant : Génie avec achats toutes les 3 vagues (vague 18), Armes d'abord (vague 16).
- Cauchemar, achats toutes les 2 vagues : 4 victoires sur 4, avec 2 à 5 vagues à plus de 20 % de pertes.
- Menace 5 en Normal, achats toutes les 2 vagues : profil équilibré 2 victoires sur 2 (jusqu'à 43 % de pertes sur une vague) ; profil Génie mort 2 fois à la vague 12, la vague à 3 Abominations.
- Limite : les joueurs automatiques dépensent mieux qu'un humain. Les retours de partie restent nécessaires pour régler la menace et le Cauchemar.

## 2 octies. Changement V2.0 : transitions de phase et ergonomie

**Retour de Renan** : l'évolution était éparpillée entre la carte, le panneau et l'arbre. La carte rétrécissait puis grandissait à chaque ouverture du panneau. Le menu n'était pas pratique.

**Références consultées** :
- les deux phases nettes du genre (préparation, puis vague) ;
- les vagues lancées par le joueur et le choix d'un bonus parmi 3 (Orcs Must Die Deathtrap) ;
- le démarrage automatique optionnel (Bloons TD 6) ;
- l'icône de vague à l'entrée de la route, qui montre la composition et permet l'appel anticipé (Kingdom Rush) ;
- l'information à la demande, avec les détails dans des menus contextuels (Defender's Quest, Lars Doucet) ;
- des transitions courtes et marquées.

**Règle retenue : l'arbre débloque, la carte améliore.**

- **Carte stable.** Le panneau devient une feuille qui glisse par-dessus la carte : l'échelle du plan ne change plus jamais. La barre d'armes passe aussi en surimpression. Un appui sur la carte referme la feuille.
- **Fin de vague.** Une bannière centrale (« Vague 12 repoussée », prime, état du bastion) s'affiche pendant 1,9 s. Un bilan compact reste en haut : abattus, PV perdus, alerte si la puissance de feu est sous le repère. Le bouton « Bilan » ouvre le détail ; le panneau ne s'ouvre plus tout seul.
- **Préparation.**
  - Un marqueur à tête de mort se place à l'entrée de chaque route attaquée par la prochaine vague, avec le nombre de zombies. Le toucher affiche la composition de cette route et un bouton « Lancer la vague ».
  - Un badge sur l'onglet Arbre compte les déblocages à portée de bourse.
- **Bastion.** L'onglet Construire devient Bastion. Le toucher, ou toucher le bastion sur la carte, ouvre une fiche qui regroupe :
  - les PV et la réparation ;
  - l'étage suivant, achetable directement s'il est disponible ;
  - l'arme de l'homme et ses trois améliorations ;
  - les modules et bonus à installer ou améliorer ;
  - les cartes de la partie.

  Les achats faits ici sont les mêmes que dans l'arbre.
- **Lancement.** Une bannière rouge (« Vague 13 », nombre de zombies, routes, ouverture d'une route, Abomination), puis 2 s d'approche avant les premiers zombies.
- **Pendant la vague.** Une barre de progression en haut de la carte. Dès que tous les zombies sont sortis, les marqueurs passent à l'orange avec la prime d'appel anticipé : les toucher permet d'appeler la vague suivante.

## 2 septies. Changement V1.9 : portées revues

Constat de Renan : avec l'aperçu de portée, le mortier couvrait presque toute la carte, et le tireur d'élite aussi. Le placement ne comptait plus. Une échelle réaliste au mètre près est impossible : la carte ne représente que quelques centaines de mètres, et un mortier de 120 mm porte à plus de 7 km. Les portées sont donc fixées par paliers, dans le bon ordre, pour que chaque emplacement couvre une partie seulement des routes. Une case vaut 40 unités ; la carte fait 9 × 13 cases et le bastion est au centre.

| Palier | Portée | Défenses |
|---|---|---|
| Contact | 1,5 à 2 cases | lance-flammes (tour, module, M2), couronne de barbelés, Claymore |
| Courte | 2,5 à 3 cases | nid de mitrailleuse, pistolets, PM 9 mm, fusil à pompe |
| Moyenne | 3,5 à 4,5 cases | mortier (avec zone morte de 1,4 à 1,6 case), mitrailleuse 12,7 du bastion, fusil d'assaut, mitrailleuse légère, lance-grenades |
| Longue | 4 à 5,5 cases | tireur d'élite, fusil 7,62, sans recul, thermobarique, lance-roquettes du bastion, anti-matériel (la plus longue : 5,5 cases) |

| Élément | Avant (unités) | Après (unités) |
|---|---|---|
| Tireur d'élite niv. 1 à 3 | 210 / 250 / 330 | 160 / 180 / 200 |
| Mortier niv. 1 à 3 | 230 / 260 / 300, zone morte 45 à 50 | 150 / 165 / 180, zone morte 55 / 60 / 65 |
| Nid de mitrailleuse niv. 1 à 3 | 105 / 115 / 135 | 100 / 110 / 120 |
| Tour lance-flammes niv. 1 à 3 | 62 / 72 / 82 | 60 / 68 / 76 |
| Lance-roquettes du bastion | 260 / 280 / 300 | 170 / 185 / 200 |
| Mitrailleuse 12,7 du bastion | 160 / 170 / 185 | 140 / 150 / 160 |
| Claymore | 95 / 100 / 110 | 80 / 85 / 90 |
| Anti-matériel (homme) | 420 | 220 |
| Fusil 7,62, sans recul, thermobarique (homme) | 260, 270, 290 | 190, 190, 200 |
| Lance-grenades, mitrailleuse légère, fusil d'assaut (homme) | 210, 180, 175 | 170, 165, 160 |

Le fusil à pompe garde 110 : il doit atteindre le Cracheur, qui crache à 100 du bastion.

**Recalibrage.** Les tours engagent moins longtemps, donc défendent moins. En simulation, le joueur automatique « achats toutes les 3 vagues » tombait 3 fois sur 6 avant la vague 40 (vagues 21, 21 et 30). Les PV des hordes ont donc été baissés de 16 % dans les trois difficultés. Résultat en Normal, sur 4 parties : fin entre les vagues 59 et 70, avec des pertes dans 7 à 11 vagues sur 40, comme en V1.6.

## 2 sexies. Changement V1.8 : confirmation avec portée, menu des défenses posées

- **Construire en deux appuis** (Kingdom Rush) : le premier appui sur une défense du menu affiche sa portée sur la carte, le second construit. Le mortier montre aussi sa portée minimale (cercle rouge), la mine son rayon d'explosion.
- **Menu d'une défense posée**, sur la carte, au-dessus de sa silhouette :
  - **Améliorer** : en deux appuis. Le premier montre la portée du niveau suivant en vert. Si l'option n'est pas débloquée, le bouton mène au nœud de l'arbre ;
  - **Cible** : chaque appui passe à la priorité suivante (Premier, Plus fort, Plus proche, Blindé) ;
  - **Vendre** : en deux appuis, pour 60 % de ce qui a été investi ;
  - **Détails** : ouvre la fiche complète dans le panneau (statistiques, bilan).
- Toucher la même défense referme le menu. Le panneau du bas ne s'ouvre plus tout seul quand on touche une défense.

## 2 quinquies. Changement V1.7 : construction directe sur la carte

Retour de Renan : le réflexe est de toucher la case où l'on veut construire, pas d'aller dans le menu Construire. Comme dans Kingdom Rush, un appui sur un emplacement libre ouvre maintenant un menu au-dessus de la case :
- seulement les défenses compatibles (tours sur les dalles, pièges sur les marquages de la route), avec leur icône et leur prix ;
- un bouton grisé si l'argent manque, qui se réactive dès que l'argent arrive ;
- un raccourci vers l'arbre s'il reste des défenses de ce type à débloquer ;
- la case est surlignée tant que le menu est ouvert. Un appui ailleurs le ferme.

La construction directe fonctionne aussi pendant une vague. Le mode « Poser une défense » du panneau reste disponible pour enchaîner plusieurs poses du même type.

## 2 quater. Changements V1.6 : rogue-lite hybride

Choix validé par Renan : l'arbre reste dans la partie, avec son principe « débloquer ou améliorer ». Deux couches s'y ajoutent.

**Cartes de ravitaillement** (inspiration : Thronefall, Rogue Tower). Après les vagues 5, 10, 15, et ainsi de suite, on choisit une carte parmi 3, tirées au hasard. Elle vaut pour toute la partie. Une carte n'est proposée que si elle sert : pas de carte « Mines » sans mines débloquées. Un appel anticipé qui saute un multiple de 5 n'en fait pas perdre : les tirages dus s'enchaînent.

| Carte | Famille | Effet par exemplaire | Maximum |
|---|---|---|---|
| Munitions perforantes | Tir | balles de l'homme : +1 cible traversée | 2 |
| Main sûre | Tir | arme de l'homme : +20 % de cadence | 3 |
| Charge creuse | Tir | arme de l'homme : +25 % de dégâts | 3 |
| Bandes de cartouches | Appui | nids de mitrailleuse : +25 % de cadence | 2 |
| Lunettes de précision | Appui | tireurs d'élite : +30 % de dégâts, +15 % de portée | 2 |
| Obus à fragmentation | Appui | mortiers : rayon +25 % | 2 |
| Napalm | Appui | tous les lance-flammes : brûlure +50 % | 2 |
| Barbelé électrifié | Génie | barbelés, pièges et couronne : +100 % de dégâts | 2 |
| Charges renforcées | Génie | mines : +40 % de dégâts, réarmement -20 % | 2 |
| Fossés profonds | Génie | fossés : ralentissement +15 points | 1 |
| Sacs supplémentaires | Fortification | bastion : +20 % de PV max | 3 |
| Plaques de blindage | Fortification | bastion : armure +2 | 2 |
| Maçons | Fortification | réparations à moitié prix | 1 |
| Prime de chasse | Économie | +15 % d'argent par zombie | 3 |
| Ravitaillement | Économie | argent immédiat : 150 + 40 × la vague | sans limite |
| Intendance | Économie | défenses à poser : -15 % de prix | 2 |
| Opérateur radio | Bonus | recharge des bonus -25 % | 2 |

**Insignes et Quartier général.** Chaque vague tenue rapporte des insignes, conservés entre les parties : 0,5 en Facile, 1 en Normal, 1,5 en Cauchemar, plus 10 vagues de prime à la victoire. Ils sont gagnés vague par vague : abandonner une partie ne les fait pas perdre. Le Quartier général, sur l'écran titre, les échange contre des avantages permanents volontairement modestes, pour ne pas fausser la courbe de difficulté.

| Avantage | Rang 1 | Rang 2 | Rang 3 | Coût en insignes |
|---|---|---|---|---|
| Trésor de guerre | +100 d'argent au départ | +200 | +300 | 4, 8, 14 |
| Sacs de réserve | +10 % de PV du bastion | +20 % | +30 % | 5, 10, 18 |
| Récupération | +5 % d'argent par zombie | +10 % | +15 % | 6, 12, 20 |
| Relance | 1 relance de tirage par partie | 2 | 3 | 5, 10, 16 |
| Choix élargi | 4 cartes proposées au lieu de 3 | | | 20 |
| Briefing | une carte au choix dès le début | | | 15 |

Tout débloquer coûte 163 insignes, soit environ 4 à 6 parties en Normal.

**Calibrage V1.6** (cartes choisies au hasard par les joueurs automatiques, Normal à × 0,7) : les cartes renforcent nettement le joueur. Le joueur « achats toutes les 3 vagues » passe de 13 à 6 vagues avec pertes sur 40, et tombe aux vagues 60 à 70 au lieu de 56 à 60. Normal a donc été relevé à × 0,75 et Cauchemar à × 0,9. Ce réglage reste provisoire : il doit être confirmé par des parties humaines.

## 2 ter. Changements V1.5 (gameplay : un but, de l'information, des décisions)

**Pourquoi.** Le directeur de vagues V1.4 réglait la horde sur la puissance de feu du joueur : chaque amélioration était aussitôt compensée, et un bon placement n'était pas récompensé. Les références du genre (Kingdom Rush, Bloons TD 6) font l'inverse : des vagues fixes, identiques à chaque partie, qu'on bat en optimisant.

**Courbe fixe.** Le total de PV d'une vague ne dépend plus du joueur :

`budget(w) = 14 × Pref(w)^0,9 × (1 + 0,05 (w − 1)) × (1 + 0,2 × max(0, w − 10)) × difficulté × correction`

- `Pref(w) = 85 + 5,5 w²` : puissance de feu d'un joueur automatique appliqué à la vague w, mesurée par simulation (85 à la vague 1, 9 000 environ à la vague 40).
- Le terme en `0,2 × (w − 10)` reproduit la pression que les joueurs automatiques encaissaient sous le directeur V1.4.
- **Correction** : il reste un léger rattrapage, borné entre 0,85 et 1,15 (-7 % après une vague à plus de 30 % de pertes, +3 % après une vague sans dégâts).

**Trois difficultés**, choisies au lancement :

| Difficulté | PV des hordes | Dégâts des zombies | Argent |
|---|---|---|---|
| Facile | × 0,38 (× 0,45 avant la V1.9) | × 0,85 | × 1,1 |
| Normal | × 0,63 (× 0,7 en V1.5, × 0,75 en V1.6) | × 1 | × 1 |
| Cauchemar | × 0,76 (× 0,85 en V1.5, × 0,9 en V1.6) | × 1,2 | × 0,95 |

**Victoire à la vague 25** depuis la V2.1 (40 auparavant), puis mode infini au choix. Records conservés par difficulté, avec la mention de victoire et le niveau de menace. Le compteur affiche « 12/25 ».

**Aperçu de la prochaine vague** (onglet Construire) : composition par type, routes, nouveaux types. La puissance de feu du joueur y est comparée à un repère pour la difficulté choisie ; un avertissement apparaît en dessous de 80 % du repère.

**Appel anticipé** (Kingdom Rush) : dès que tous les zombies d'une vague sont sortis, le bouton du bas permet d'appeler la suivante. Prime immédiate : la moitié de la prime de fin de la vague appelée. Les primes de fin de vague restent toutes versées.

**Statistiques et bilan** (Bloons TD 6) : chaque tour, piège, module et l'homme comptent leurs dégâts et éliminations. Après chaque vague, un bilan classe les sources par part des dégâts ; toucher une ligne sélectionne la défense. La fiche d'une défense affiche ses chiffres depuis le début et sur la dernière vague.

**Priorité de tir par tour** : Premier (le plus avancé), Plus fort (le plus de PV), Plus proche, Blindé. Le tireur d'élite démarre sur « Plus fort », les autres sur « Premier ».

**Calibrage V1.5** (joueurs automatiques parfaits, sans appel anticipé ni priorités de tir) :

| Profil | Normal | Cauchemar (× 0,9) |
|---|---|---|
| Équilibré | vague 57, pertes rares | vague 31 |
| Génie d'abord | vague 58 | vague 50, pertes fréquentes |
| Armes d'abord | vague 21 : mur brutal, bastion resté faible | vague 19 |
| Équilibré, achats toutes les 3 vagues (proche d'un humain) | vague 60, pertes dans 13 vagues sur 40 | non testé |
| Génie, achats toutes les 3 vagues | vague 56, pertes dans 12 vagues sur 40 | non testé |

Cauchemar a ensuite été adouci à × 0,85. **Limite connue** : un joueur qui délaisse tours, pièges et bastion tombe d'un coup vers la vague 20, sans pertes préalables. Les hordes rendent la défaite binaire. L'avertissement de l'aperçu est la parade actuelle.

## 3. L'arbre d'évolution unique (V1.2)

**Principe.** Au départ, un seul achat possible : le **nid de mitrailleuse**. L'homme a seulement son pistolet 9 mm et des sacs de sable. Chaque nœud acheté ouvre ses enfants, et le joueur part dans la direction de son choix. À chaque étape, deux options :
- **Ouvrir** un nouvel élément : arme, tour, piège, niveau de bunker ou module.
- **Améliorer** un élément déjà acquis, à l'intérieur de son nœud : cadence, puissance et zone pour une arme ; niveaux 2 et 3 pour une défense ou un module.

**Quatre directions** partent du nid de mitrailleuse :

| Direction | Contenu | Enchaînement |
|---|---|---|
| Tir | Les 11 armes de l'homme | pistolet → PM 9 mm → fusil à pompe (puis lance-grenades, lance-flammes dorsal) ou fusil d'assaut (puis fusil 7,62, mitrailleuse légère) → sans recul, anti-matériel, thermobarique |
| Appui | Tours | Tireur d'élite → Mortier ; Tour lance-flammes |
| Génie | Pièges | Barbelés → Mine, Fossé |
| Fortification | Bunker et modules | Double muret → HESCO → Casemate → Blindé, avec un module greffé à chaque palier |

**Croisements entre directions.** Les nœuds avancés exigent une autre direction : c'est ce qui crée des parcours différents d'une partie à l'autre.

| Nœud | Exige aussi |
|---|---|
| Lance-grenades | Mine |
| Canon sans recul | Mortier |
| Lance-roquettes thermobarique | Lance-flammes dorsal |
| Lance-flammes dorsal | Tour lance-flammes |
| Fusil anti-matériel | Tireur d'élite |
| Mitrailleuse légère | Nid de mitrailleuse niveau 2 |
| Mortier | Mine |
| Tour lance-flammes | Fossé |
| Couronne de barbelés | Barbelés |
| Claymore | Mine |
| Mitrailleuse 12,7 du bunker | Nid de mitrailleuse niveau 3 |
| Lance-flammes fixe | Tour lance-flammes |

**Règles retenues (validées par Renan) :**
- **Un seul arbre** pour tout.
- **Monnaie : l'argent des zombies**, la même que pour poser les défenses.
- **Améliorations globales** : faire passer la mitrailleuse au niveau 2 améliore tous les nids posés et à venir. Poser une défense coûte plus cher à mesure que son niveau monte (+50 % par niveau).

**Limite assumée.** Avec l'argent comme seule monnaie, une très longue partie finit par tout débloquer. Les choix pèsent surtout en début et en milieu de partie. Si c'est gênant, la parade est d'ajouter des embranchements exclusifs, où choisir une branche ferme l'autre.

**Affichage (V1.3).** L'écran « Améliorations » est un graphe que l'on fait glisser et que l'on pince pour zoomer. Il part d'un point central, et chaque élément y est représenté par une icône dessinée dans le jeu.
- **Au départ**, seul le point central est visible : le nid de mitrailleuse.
- **Révélation progressive** : seuls les éléments suivants apparaissent, en grisé avec leur prix. Tout le reste reste caché jusqu'à ce que son parent soit acquis, et les nouveaux éléments apparaissent avec une courte animation.
- **États** : un élément acquis est en couleur avec un cadre kaki. Un élément bloqué par un croisement porte un cadenas.
- **Fiche détail** : toucher un élément l'ouvre en bas de l'écran. On y débloque l'élément ou on l'améliore.

Ouvrir l'arbre pendant une vague met le jeu en pause. L'onglet « Construire » sert à poser les défenses débloquées, à changer d'arme et à réparer le bunker.

## 3 bis. Rendu (V1.3) : vue 3/4 de nuit, en portrait

- **Vue** : le sol est légèrement écrasé verticalement pour donner l'inclinaison de caméra. Tours, lampadaires, épaves et zombies sont dessinés debout et triés en profondeur. La carte remplit l'écran, et les routes se prolongent au-delà des bords.
- **Nuit** : un voile sombre, percé par les lampadaires le long des routes et par la lueur autour du bastion. Les tirs, explosions et flammes éclairent la scène en temps réel.
- **Routes** : asphalte avec bordures et ligne médiane, virages conservés. Un portail grillagé à chaque entrée : fermé avec un feu rouge tant que la route n'est pas ouverte, ouvert ensuite.
- **Tour centrale**, qui évolue avec la branche Fortification :

| Stade | Aspect | Position de l'homme |
|---|---|---|
| 1 | Anneau de sacs de sable | Il est debout derrière |
| 2 | Double muret | Il est debout dessus |
| 3 | Bastion HESCO | Il est sur les gabions |
| 4 | Casemate béton à meurtrière | Il est sur le toit |
| 5 | Bastion blindé sur plusieurs étages, avec fenêtres éclairées ou barricadées | Il est sur le toit |

  Les modules sont visibles sur la tour : mitrailleuse 12,7 et lance-roquettes sur le toit, lance-flammes en façade, Claymore au pied, couronne de barbelés au sol.
- **Lisibilité** :
  - les zombies cachés derrière la tour apparaissent en silhouette translucide ;
  - les barres de vie ne s'affichent que pour les gros zombies, sauf quand la horde est clairsemée ;
  - au-delà de 130 zombies, leur dessin est simplifié.
- **Performance mesurée** : environ 40 images/s avec 180 zombies dans un navigateur sans accélération graphique. Sur un téléphone, avec le processeur graphique, le rendu devrait être plus fluide.

## 4. L'homme et ses armes (12 armes avec l'arbalète, toutes portables par un fantassin)

L'ordre suit la puissance. Chaque arme se débloque après la précédente. L'homme ne porte qu'une arme active à la fois et en change d'un appui. Le choix compte : fusil à pompe contre les foules proches, anti-matériel contre les blindés, etc.

| # | Arme | Référence réelle | Rôle dans le jeu |
|---|---|---|---|
| 1 | Pistolet 9 mm | Arme de poing réglementaire | Arme de départ |
| 2 | Pistolet-mitrailleur 9 mm | Pistolet-mitrailleur 9 mm des unités d'intervention | Cadence élevée, courte portée |
| 3 | Fusil de combat calibre 12 | Fusil à pompe semi-automatique | 6 plombs en éventail, dévastateur de près |
| 4 | Fusil d'assaut 5,56 mm | Fusil d'assaut réglementaire | Polyvalent |
| 5 | Fusil de précision 7,62 mm | Fusil de précision semi-automatique 7,62 mm | Perforant (traverse 2 cibles) |
| 6 | Mitrailleuse légère 5,56 mm | Mitrailleuse légère 5,56 mm | Arrosage continu |
| 7 | Lance-grenades 40 mm | Revolver 40 mm à 6 coups | Dégâts de zone |
| 8 | Fusil anti-matériel 12,7 mm | Fusil de très longue portée | Ignore l'essentiel de l'armure, traverse 4 cibles |
| 9 | Lance-flammes dorsal | Lance-flammes dorsal (portée efficace d'environ 20 m) | Cône de feu, brûlure, très courte portée |
| 10 | Canon sans recul 84 mm | Arme multirôle | Gros dégâts de zone |
| 11 | Lance-roquettes thermobarique | Lance-roquettes thermobarique portable | Arme finale, souffle énorme et brûlure |

### Améliorations d'une arme (dans son nœud)

Chaque arme possédée a **3 branches de 5 niveaux**, comme demandé :
- **Cadence** : +18 % de tirs par seconde par niveau.
- **Puissance** : +25 % de dégâts par niveau.
- **Zone** : son effet dépend du type d'arme :
  - balles : +1 cible traversée ;
  - fusil à pompe : +1 plomb ;
  - explosifs : +15 % de rayon ;
  - lance-flammes : cône plus large et portée plus longue.

## 5. Le bunker (branche Fortification)

**Tronc : 5 niveaux de structure**, du plus léger au plus solide.

| Niv. | Structure | Effet |
|---|---|---|
| 1 | Sacs de sable | PV de base |
| 2 | Double muret de sacs | PV ×2 |
| 3 | Bastion HESCO (gabions remplis de terre) | PV ×4, armure 2 |
| 4 | Casemate béton | PV ×8, armure 4 |
| 5 | Bunker blindé | PV ×16, armure 7 |

L'armure réduit chaque coup reçu d'une valeur fixe.

**Branches** : modules montés sur le bunker, chacun avec 3 niveaux, débloqués selon le niveau de structure.

| Module | Requiert | Effet |
|---|---|---|
| Barbelé concertina en couronne | niv. 2 | Anneau qui ralentit et blesse au contact du bunker |
| Ceinture de Claymore | niv. 3 | Mine directionnelle (éventail de billes) qui se déclenche puis se réarme |
| Mitrailleuse lourde 12,7 | niv. 3 | Tourelle automatique |
| Lance-flammes fixe | niv. 4 | Cône de feu autour du bunker |
| Lance-roquettes automatique | niv. 5 | Salves de roquettes sur les groupes |

Le bunker peut aussi être réparé contre de l'argent pendant la préparation.

## 6. Défenses (branches Appui et Génie, 3 niveaux chacune)

**Pièges, posés sur le chemin :**

| Défense | Niv. 1 | Niv. 2 | Niv. 3 |
|---|---|---|---|
| Barbelés | Concertina (ralentit, blesse) | Double rangée | Barbelé rasoir |
| Mine | Mine antipersonnel | Mine bondissante | Mine antichar (gros rayon) |
| Fossé | Fossé (ralentit fort) | Fossé à pieux (blesse) | Fossé incendiaire (brûle) |

Les mines se réarment après un délai.

**Tours, posées à côté du chemin :**

| Tour | Niv. 1 | Niv. 2 | Niv. 3 |
|---|---|---|---|
| Nid de mitrailleuse | Mitrailleuse 7,62 | Mitrailleuse jumelée | Mitrailleuse lourde 12,7 |
| Tireur d'élite | Fusil de précision | Fusil de précision semi-auto | Fusil anti-matériel (perce l'armure) |
| Mortier | 60 mm | 81 mm | 120 mm |
| Lance-flammes | Léger | Lourd | Napalm |

Une défense revendue rembourse 60 % de ce qu'elle a coûté.

## 7. Bestiaire

Les types s'inspirent des grandes références du genre : les infectés spéciaux de Left 4 Dead, Dying Light et 7 Days to Die. Chacun a un rôle qui oblige à adapter la défense.

| Zombie | Apparition | Particularité | Contre efficace |
|---|---|---|---|
| Rôdeur | vague 1 | Lent, en nombre | Tout |
| Coureur | vague 3 | Rapide, fragile | Barbelés, fossés |
| Rampant | vague 5 | Passe sous les barbelés | Mines, lance-flammes |
| Bouffi | vague 7 | Explose : blesse les zombies voisins s'il est tué, inflige un gros coup s'il atteint le bunker | À abattre tôt, au milieu des foules |
| Blindé (ex-forces de l'ordre) | vague 8 | Armure élevée | Anti-matériel, tireur d'élite, explosifs |
| Cracheur | vague 9 | S'arrête à distance et crache de l'acide sur le bunker | Portée longue, mortier |
| Hurleur | vague 11 | Accélère les zombies autour de lui | Priorité de tir (appui sur lui) |
| Brute | vague 12, puis toutes les 4 vagues | Énorme, encaisse beaucoup | Puissance concentrée |
| Abomination | boss toutes les 10 vagues | Boss, armure lourde | Toute la défense |

## 8. Vagues et économie : des hordes

Le principe retenu est la masse plutôt que la résistance individuelle.
- **Nombre de zombies** : 17 à la vague 1, environ 80 à la vague 10, environ 170 à la vague 20, environ 270 à la vague 30.
- **Arrivée en hordes** : des paquets serrés de 5 à plus de 25 zombies sur un même chemin, séparés par de courtes accalmies qui raccourcissent au fil des vagues. Les chemins sont attaqués à tour de rôle, donc simultanément dès qu'ils sont plusieurs.
- **Points de vie** : multipliés par 1,07 par vague jusqu'à la vague 15, puis la pente se durcit (+6 % supplémentaires par vague). La fin de partie ne devient donc pas une promenade.
- **Conséquence voulue** : les armes et défenses de zone (mines, mortier, lance-grenades, lance-flammes, barbelés) prennent le dessus sur le tir unique.
- Chaque nouveau type de zombie est annoncé à son arrivée, avec la parade conseillée.
- Armure du boss progressive : 4 à la vague 10, 6 à la vague 20, 8 à partir de la vague 30.
- Intervalle d'apparition : de plus en plus court. Les zombies se répartissent entre les chemins ouverts.
- Récompense par zombie : augmente avec la vague. La prime de fin de vague est garantie.
- Vitesse de jeu ×1, ×2 ou ×3, et pause.

## 9. Écarts assumés entre réalisme et jeu

- **Lance-flammes M2** : retiré du service américain en 1978. Gardé parce qu'il est emblématique et que le jeu se passe après l'effondrement.
- **Mines antipersonnel** : interdites par la convention d'Ottawa. Dans la fiction, c'est l'apocalypse.
- **Minigun** : exclu, parce qu'il n'est pas portable à la main par un soldat. La demande était « toutes les armes qu'un soldat peut porter ».
- **Lance-roquettes thermobarique en arme finale** : c'est l'arme portable non guidée au souffle le plus puissant de la liste. Un missile guidé aurait moins de sens contre des zombies.

## 10. Calibrage (simulations automatiques)

Version 1.2 (arbre unique) : trois profils de joueurs automatiques, qui suivent chacun un ordre de déblocage différent.

| Profil | Vagues atteintes |
|---|---|
| Génie d'abord (pièges, puis tours) | 39 à 40 |
| Équilibré | 8 à 40, selon la composition des hordes |
| Armes d'abord | 12 à 30 : les morts à la vague 12 surviennent avec un bunker resté en sacs de sable face à une Brute |

Ajustements faits pour l'arbre :
- Coûts de déblocage des défenses réduits.
- Améliorations globales à 2 fois le coût unitaire du niveau.
- Récompenses relevées de 25 %.

Toutes les directions sont viables. La direction Génie est actuellement la plus forte face aux hordes, ce qui est cohérent avec le thème.


Version 1.1 (hordes et emplacements) : un joueur automatique qui répartit ses achats atteint la **vague 20 à 30**. Un joueur qui garde son argent sans construire tombe entre les **vagues 9 et 12**. Les murs voulus sont les boss des vagues 10, 20 et 30.

Ajustements faits pour les hordes :
- Récompense par zombie réduite, puisqu'ils sont plus nombreux.
- Argent de départ porté à 400.
- Armure du Blindé ramenée de 6 à 4 : le PM 9 mm ne lui faisait plus qu'un point de dégât par balle.
- La pente des points de vie se durcit après la vague 15 : en simulation, le jeu devenait trop facile en fin de partie, avec 180 000 d'argent en banque à la vague 60.

Version 1 :

Ajustements faits après simulation :
- Bouffi moins destructeur au contact.
- Cracheur à portée de toutes les armes sauf le lance-flammes : le fusil à pompe ne pouvait plus l'atteindre.
- Premier boss allégé : il était quasi invulnérable aux armes disponibles à la vague 10.
- Brute un peu moins résistante.

## 11. Pistes V2

- Rogue-lite hybride : fait en V1.6.
- Leviers de rejouabilité (partie courte, défaite utile, menace, défis, défi du jour) : faits en V2.1.
- Munitions et rechargement : faits en V2.2 (chargeurs de l'homme, surchauffe, réservoirs).

- Défenses qui s'usent : barbelés arrachés par les brutes, à réparer.
- Autres cartes : trois depuis la V2.6 ; sons refaits en V4.0.
- Missions 4 à 6, puis un deuxième monde (Far West).
- Classement des meilleurs scores : fait en V6.2.

---

## Sources (modèles réels ayant servi de référence ; le jeu n'utilise que des noms génériques depuis la V2.7)

- HK416F et FELIN : https://blog.roninsgrips.com/french-military-small-arms-modernization-overview/
- Glock 17 Gen 5 FR, SCAR-H PR : https://www.janes.com/defence-news/french-army-details-vehicle-deliveries-and-upgrade-plans
- PGM Hécate II : https://wikiwand.com/en/articles/PGM_Hecate_II
- Benelli M4 / M1014 : https://wikiwand.com/en/articles/M1014
- M32 MGL : https://en.wikipedia.org/wiki/Milkor_MGL
- Lance-flammes M2 : https://wikiwand.com/EN/M2-2
- Carl Gustaf M4 et AT4 : https://www.saab.com/markets/eu-nato-affairs/decisive-firepower-for-dismounted-forces
- RPO-A Shmel : https://en.wikipedia.org/wiki/RPO-A_Shmel
- Sacs de sable, gabions, HESCO : https://thinkdefence.co.uk/2024/12/sandbags-and-gabions
- Mine Claymore M18A1 : https://www.wikiwand.com/en/articles/Claymore_mine
- Infectés spéciaux de Left 4 Dead : https://gamedeveloper.com/game-platforms/analysis-interplay-in-i-left-4-dead-i-
- Bonnes pratiques tower defense : https://gamedeveloper.com/design/optimizing-tower-defense-for-focus-and-thinking---defender-s-quest
- Boucle de jeu et spirale de défaite : https://skills.sh/thedivergentai/gd-agentic-skills/genre-tower-defense
