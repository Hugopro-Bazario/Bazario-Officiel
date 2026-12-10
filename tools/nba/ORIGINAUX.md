# Vidéos originales NBA de Hugo (@cosmozoom.tv)

Depuis le 10/12/2026 (choix de Hugo du 09/12 : **7 vidéos par jour qui couvrent toutes les niches NBA**) : 1 vidéo de plus d'une minute à 8h30 (avec le joueur de la nuit), 2 vidéos courtes à 12h30 et 21h00, et **2 niches NBA** à 16h00 et 18h30 (format `special`, tâche « Sujets NBA TikTok » à 11h20, grille plus bas). Les 2 clips de vraies images (10h30, 22h30) sont dans README.md.
Style de Hugo sur toutes : fond bleu nuit, jaune, titres Anton, signature « 🏀 @cosmozoom.tv » en bas (et en grand à la fin), ajoutée automatiquement par `recap.js`.
**Depuis le 10/12/2026 : voix off naturelle + sous-titres mot par mot sur toutes les vidéos originales** (section « Voix off » ; la signature ne reste alors que pendant l'accroche, les sous-titres prennent sa place).
Jamais d'étiquette IA : ce ne sont pas des images IA (texte, chiffres et formes dessinés par notre code), et la voix est une voix de synthèse générique qui n'imite personne.

## « La nuit NBA en 1 minute » (chaque jour à 8h30)

Vidéo **originale de plus d'une minute**, 100 % fabriquée par code, pour viser le Programme de récompenses TikTok
(quand le compte aura 10 000 abonnés et 100 000 vues sur 30 jours, avec un compte personnel).
Jamais d'images de match, jamais « Publicité » ni `#ad`, jamais de mention Prime Video (vaut pour toutes les vidéos).

## Règles
- Aucune image de match, aucun logo (NBA, équipes), aucune photo de joueur : seulement du texte, des chiffres et des formes dessinées par `recap.js`.
- Noms avec č, ć, š, ž, Ş… (Dončić, Jokić, Şengün) : les écrire normalement dans data.json ; nos polices ne les ont pas, donc build_recap.py, les sous-titres de voix.py et carrousel.py les affichent sans accent (Doncic), comme la presse française (`tools/lettres.py`, depuis le 09/12/2026). Dans `voix`, garder le vrai nom.
- Seulement des faits sûrs (scores, stats) tirés des données du jour ; dans le doute, ne pas l'écrire. Pas de paris, pas de cotes : `fav` vient de la probabilité de victoire des données, écrite « Favori : Équipe NN % ».
- Durée **toujours plus de 60 s** (`build_recap.py` refuse sinon). Musique originale (`audio_recap.py`) et voix off naturelle (section « Voix off »).
- Publication avec **Buffer** (pas de limite par mois, 10 posts en attente au plus) ; Metricool seulement si Buffer refuse (20 publications par mois civil).

## Accroche v3 (depuis le 09/12/2026, choix de Hugo) — toutes les vidéos originales
Pourquoi : chiffres Buffer du 09/12, nos vidéos originales étaient regardées **2 à 5 s** en moyenne (13 à 124 vues), contre 28 s pour la meilleure vidéo du compte (63 057 vues). On voyait d'abord le nom de la rubrique en grand (« LA NUIT NBA », « LE DÉBAT »), le nom du joueur en petit, puis un grand balayage jaune à 3 s.
Maintenant, **tout se lit dès la 1re image** (`recap.js`, `drawIntro`) : `"hook": {"title", "big", "small", "twist"}`.
1. `title` = **le nom du joueur** (« Wembanyama ») **ou la phrase choc** (« Plus fort que Memphis »), le plus gros texte de la vidéo : 1 à 4 mots, majuscules automatiques, `\n` pour choisir la coupure. Jamais le nom de la rubrique (« LA NUIT NBA », « LE DÉBAT ») ni un texte vague (« N°1 VS N°2 »).
2. `big` = le chiffre fou, en jaune (`"count": false` : le vrai chiffre dès la 1re image).
3. `small` = le contexte en quelques mots, avec l'émotion.
4. `twist` (facultatif, conseillé) = la relance qui claque vers 1,3 s sous la carte : une histoire ou un choc **sans tout dire** (« …et pourtant 😤 », « dont 20 au 1er quart-temps 🤯 », « Regarde la fin 👀 »). Seulement si c'est vrai.
- La rubrique reste en petit dans l'en-tête (`header` ; vidéo de 8h30 : « LA NUIT NBA EN 1 MINUTE ⏱️ » tout seul, fait avec `title1` + `title2`). `title1` / `title2` ne s'affichent en grand que si `title` manque : `build_recap.py` écrit alors « ⚠️ accroche sans hook.title » → l'ajouter.
- Titre automatique s'il manque : `francais` = le meilleur Français, `joueur` = le joueur, `cesoir` = le 1er match (« Spurs 🆚 Celtics »). **`nuit` et `special` : toujours écrire `title`.**
- Entre les scènes : coupe sur le temps avec fondu croisé court, petit flash et zoom (plus de balayage jaune).
- Exemples : 8h30 `{"title": "Wembanyama", "big": "35 PTS", "count": false, "small": "Les Spurs filent en finale de la NBA Cup 🏆", "twist": "dont 20 au 1er quart-temps 🤯"}` ; débat `{"title": "Cooper Flagg", "big": "38 PTS", "count": false, "small": "face au n°2 de la draft, Dylan Harper", "twist": "…et pourtant 😤"}`.
- Contrôle : l'aperçu à **0 s** montre déjà le nom (ou la phrase choc), le chiffre et le contexte, lisibles ; le `twist` est là à 1,5 s. La couverture TikTok (2,5 s) montre donc le nom en grand.

## Données
1. `mcp__widgets__fetch_sports_data` (league `nba`, data_type `scores`) : garder les matchs `closed` dont `local_start` est entre hier 18h00 et aujourd'hui 9h00 (heure de Paris). Un match encore en cours n'est pas mis.
2. Pour chacun, `data_type game_stats` avec son `id` : la star = le joueur qui a marqué le plus (ligne « pts · rbds · pds », et en `extra` un détail fort : tirs réussis, paniers à 3 points).
3. `top` = les 3 meilleurs marqueurs de la nuit. `french` = les joueurs français qui ont joué (liste plus bas), avec leur ligne de stats.
4. `tonight` = les matchs de ce soir et de cette nuit (heure de Paris, `local_start`), avec `fav` si `win_probability` existe. Mettre un titre si c'est un événement (ex. « Demi-finales de la NBA Cup »).
5. Si l'outil n'existe pas : WebSearch puis WebFetch d'une page de scores (ex. ESPN « NBA scoreboard » du jour), et ne garder que ce qui est clairement écrit. Liste complète des matchs : `cbssports.com/nba/schedule/AAAAMMJJ/` (heures ET), recoupée avec Legz (sport-flash n'a que les matchs télévisés) ; feuilles de match : CBS « gametracker » (10/12/2026). Sans probabilité de victoire : pas de « Favori » (la case `fav` peut porter un fait vrai passé, ex. « Curry : 47 pts lundi 🔥 »). Sans rapport de blessures : ne jamais dire qu'un joueur joue ce soir (« les Mavs de Cooper Flagg », pas « Flagg contre Portland »).

Joueurs français à chercher (noms sans accents dans les données) : Wembanyama, Risacher, Sarr, Coulibaly, Gobert, Salaun/Salaün, Diabate/Diabaté, Essengue, Hayes, Batum, Yabusele, Cissoko, Dieng, Beringer, Traore/Traoré, Diawara, Raynaud, Rupert, Maledon, Fournier, Dadiet, Ajinca, Batcho, Ntilikina, Doumbouya, Fofana.

## Remplir `data.json` (voir l'en-tête de `tools/build_recap.py`)
- `date_label` : « Nuit du 7 au 8 déc. ».
- `hook` : section « Accroche v3 » plus haut (`title` = le joueur ou la phrase choc, `big` = la stat la plus folle, `small` = le contexte, `twist` = la relance). Ex. `{"title": "Scottie Barnes", "big": "54 PTS", "count": false, "small": "46 % des points des Raptors 🤯", "twist": "à lui tout seul 😳"}`. La petite phrase porte **une émotion** (voir STRATEGIE.md, section « Émotions ») : fierté, admiration, suspense, débat.
- `games` : au plus 8, dans l'ordre du plus spectaculaire au moins spectaculaire. `note` : écart de 3 points ou moins → « Victoire d'1 point 😱 » (ou « de N points ») ; écart de 25 ou plus → « Les X gagnent de N points ». `tag` : « NBA Cup » si c'est un match de la NBA Cup.
- `outro` : « On se retrouve demain à 8h30 ☕🏀 » (le rituel du matin).
- Petite nuit (3 matchs ou moins, depuis le 09/12/2026) : chaque star a aussi sa scène en grand après son match (`"emotion"` dans sa `star` = sa phrase en jaune), et des faits forts en grand, ~4 s chacun :
  `"facts": [{"label": "🤯 LE CHIFFRE FOU", "big": "20 > 19", "count": false, "small": "…", "small2": "…", "after": "star" | n° du match | "french"}]`.
- Du nouveau pendant les scènes longues : `note2` dans un match (remplace `note` à 4,4 s), `top_note`, `french_note` (petites phrases qui arrivent après 2-3 s).
- Clé `"nuit"` : réglages pour la vidéo de 8h30 seulement (ex. `"tonight"` = la finale de vendredi, avec `"label": "🏆 LA FINALE"` et `"notes"` ; `"durations"`). Le `"tonight"` normal reste les vrais matchs de ce soir (liste vide s'il n'y en a pas) : les formats courts s'en servent.

## Fabrication (dossier `tools/`, polices dans `tools/node_modules`)
```bash
python3 tools/build_recap.py jour/data.json jour/recap.html
python3 tools/render.py preview jour/recap.html jour/prev 2.5 7 14 34 46 53 60 65   # regarder ces images
python3 tools/render.py full jour/recap.html jour/render 2
python3 tools/audio_recap.py jour/recap.html.timeline.json jour/music.wav
ffmpeg -i jour/render/video_muette.mp4 -i jour/music.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart videos/originaux/nuit-nba-AAAA-MM-JJ.mp4
```
Contrôles : durée > 60 s, 1080x1920, son présent, images lisibles (rien ne sort du cadre, emoji bien affichés).
Ranger aussi `data.json` dans `tools/originaux/AAAA-MM-JJ.json`. Commit + push sur `tiktok-media`.
**Avec la voix (normal depuis le 10/12/2026)** : après l'aperçu, `tools/voix.py` remplace `render.py full` + `audio_recap.py` + ffmpeg (section « Voix off »).

## Voix off (depuis le 10/12/2026, choix de Hugo : voix naturelle gratuite) — toutes les vidéos originales
Sur les vidéos de 8h30 (`nuit`), 12h30 (`francais` ou `joueur`), 16h00 et 18h30 (`special`), 21h00 (`cesoir`). **Jamais sur les clips** (campagne : pas de voix IA).
- **Voix** : Kyutai Pocket TTS (labo français), voix « estelle », gratuite, usage commercial OK (poids CC BY 4.0, voix CC0). TikTok : `isAiGenerated: false` reste (voix de synthèse générique, n'imite personne).
- **Installation** (session neuve, ~3 min, ~1 Go avec les modèles) :
  `pip install --break-system-packages pocket-tts faster-whisper num2words piper-tts==1.9.0 --extra-index-url https://download.pytorch.org/whl/cpu`
  (piper-tts sert seulement au contrôle : les sons du français)
- **Texte** : clé `voix`, une ou deux phrases courtes **par scène**. Vidéo de 8h30 : `"nuit": {"voix": {...}}` ; formats courts : `"shorts": {"<format>": {"voix": {...}}}`.
  Clés = les scènes (type + numéro, comme dans `page.html.timeline.json`) : `intro`, `star` (1re scène « joueur en grand »), `star1`…, `game0`, `game1`…, `fact0`…, `top`, `french`, `tonight`, `duel0`…, `outro`. Une scène sans texte reste sans voix.
  ```json
  "voix": {"intro": "Cooper Flagg. 38 points face au n°2 de la draft… et pourtant !",
           "duel0": "En quart de NBA Cup, Flagg domine le duel : 38 points, 8 passes, 7 rebonds. Mais qui a gagné ?",
           "outro": "Team Flagg ou team Harper ? Dis-le en commentaire !"}
  ```
- **Écrire la voix** : comme un commentateur qui raconte, phrases courtes, une info par phrase ; dire ce qu'on voit à l'écran (mêmes chiffres), seulement des faits vrais. `intro` = l'accroche dite (nom + chiffre + relance), `outro` = l'appel à l'action (« Abonne-toi… » ou une question).
  Texte normal : chiffres en chiffres, noms anglais tels quels. L'outil dit 38 « trente-huit », n°2 « numéro deux », 129-122 « cent vingt-neuf à cent vingt-deux », 46% « quarante-six pour cent », 52,6 « cinquante-deux virgule six » (contrôle OK depuis le 10/12), 1er « premier », 2h00 « deux heures », NBA « N B A » ; les emojis sont ignorés. Si un nom sort mal : `"_prononcer": {"Giannis": "Yannis"}` dans `voix`. **Knicks** : toujours `"_prononcer": {"Knicks": "Nix"}` (sinon la voix dit le K, testé le 10/12).
  Longueur : ~2,5 mots par seconde de scène. La scène s'allonge si la voix est plus longue (format court : 45 s au plus au total, sinon refus → raccourcir).
- **Fabrication** (après `build_recap.py` + `render.py preview` pour vérifier l'image) :
  `python3 tools/voix.py data.json videos/originaux/<format>-AAAA-MM-JJ.mp4 <format> --work jour/voix-<format>`
  Il fait tout : voix, contrôle, durées des scènes, image (`render.py full`), musique, mixage (la musique baisse quand la voix parle), sous-titres, volume TikTok. ~3 à 6 min.
- **Contrôle automatique** : chaque scène est réécoutée par reconnaissance vocale (faster-whisper) et comparée **sur les sons** (« quart-temps » entendu « carton » = OK) ; un nombre pas entendu exactement ou un mot pas compris → la scène est régénérée (4 essais, le meilleur est gardé). Rapport JSON sur la dernière ligne :
  `voix_ok: true` → publier. `false` → relancer `voix.py` une fois ; encore `false`, ou installation / `voix.py` en échec → **publier la version sans voix** (fabrication normale) et l'écrire dans le journal. Jamais de vidéo avec un chiffre faux dans la voix.
  `douteux` (mots mal compris à la réécoute, par scène) : si un mot important y est, le remplacer par un mot plus simple (ex. « les Spurs filent en finale » → « les Spurs vont en finale ») et relancer une fois ; garder la meilleure version.
- **Sous-titres** : mot par mot (3 mots au plus, le mot dit en jaune), à la place de la signature. Pas sur l'accroche (déjà écrite en grand), ni sur une scène trop remplie en bas (`sans_sous_titres` dans le rapport : la voix reste).
- **Regarder** 2 images de la vidéo finale (`ffmpeg -ss <t> -i video.mp4 -frames:v 1 img.jpg`) : sous-titres lisibles, rien ne se chevauche.

## Publication (Buffer)
`create_post` : chaîne TikTok `6b17de255ead0a865d57137b`, `schedulingType "automatic"`, `mode "customScheduled"`, `dueAt "AAAA-MM-JJT08:30:00+01:00"` (+02:00 l'été),
`assets [{"video": {"url": URL raw, "metadata": {"thumbnailOffset": 2500}}}]`, `metadata {"tiktok": {"title": "La nuit NBA en 1 minute ⏱️", "isAiGenerated": false}}`.
Légende type :
```
Résumé NBA de la nuit en 1 minute ⏱️🏀
<les 2 faits les plus forts de la nuit, noms complets>
<ce soir ou une question> 👇
#NBA #basket #basketball <#NBACup si besoin>
```

## Formats courts (4 par jour : 2 + 2 niches NBA) — `build_recap.py data.json page.html <format>`
Même `data.json` que la vidéo du matin (`tools/originaux/AAAA-MM-JJ.json`), mis à jour pour « ce soir ».

| Heure | Format | Contenu | Si impossible |
|---|---|---|---|
| 12h30 | `francais` | Les Français de la nuit (5 au plus, le meilleur en accroche), ~12-14 s | aucun Français n'a joué → `joueur` (le joueur de la nuit : son match, puis **lui en grand**, puis le top 3 des marqueurs, ~21 s ; le 2e meilleur si le 1er est déjà en accroche à 8h30) |
| 21h00 | `cesoir` | Les matchs de ce soir et de cette nuit, heure de Paris, favoris, ~12-14 s | aucun match ce soir → **le prochain grand match** (voir « Soir ou nuit sans match ») ; rien d'important à venir → pas de vidéo, le dire |
| 16h00 | `special` | **Niche du jour n°1** (grille « Toutes les niches NBA »), 12-45 s | pas de source sûre → une autre niche de la grille |
| 18h30 | `special` | **Niche du jour n°2** (grille « Toutes les niches NBA »), 12-45 s | pas de source sûre → une autre niche de la grille |

- `joueur` prend le 1er de `top` (pour un autre joueur : le mettre en premier dans `top`, son match doit être dans `games` avec sa `star`).
- Depuis le 09/12/2026 : `shorts.<format>` peut aussi remplacer `tonight`, `french` (depuis le 10/12), `french_note`, `french_note2` et `top_note` pour ce format seulement (les clés normales restent celles de la vidéo de 8h30). `french_note2` = 2e phrase sous les Français, à 4 s (du nouveau à l'écran quand il n'y a qu'1 ou 2 Français). `"count": false` dans une accroche : le vrai chiffre dès la 1re image (sinon « 19 PTS » s'affiche avant « 20 PTS »).
- **Place en bas** (sous-titres, 10/12/2026) : `francais` = 3 Français + 2 phrases au plus (4 Français ou plus : 1 phrase au plus, sinon la 2e tombe dans la légende TikTok) ; `cesoir` = 3 matchs sans phrase, ou 2 matchs + 2 phrases (3 matchs + 1 phrase, ou 4 matchs : pas de sous-titres sur la scène).
- Accroche : clé facultative `"shorts": {"cesoir": {"hook": {"title": "Wembanyama", "big": "DEMI-FINALE", "count": false, "small": "Spurs 🆚 Grizzlies à 3h30 🔥"}}}` (aussi `header`, `outro`, `date_label`). Règles de la section « Accroche v3 ». Mettre en avant Wembanyama et les Français quand ils jouent.
- Vidéo de 8h30 : juste après l'accroche, **le joueur de la nuit en grand** (1er de `top`, son match doit être dans `games`). Clé facultative `"emotion"` (au premier niveau de data.json) : un fait vrai qui fait réagir, affiché sous ses chiffres.
- `joueur` : mettre aussi `"shorts": {"joueur": {"emotion": "…"}}`, **un fait vrai qui fait réagir**, calculé avec les vrais chiffres (ex. « 46 % des points des Raptors à lui seul 🤯 » pour 54 points sur 117). Affiché en jaune sous ses chiffres.
- Depuis le 08/12/2026 (18h) : l'accroche arrive **dès la 1re image** (depuis le 09/12 : « Accroche v3 », le nom ou la phrase choc en énorme), chaque scène avance doucement (rien n'est figé), et la fin « Abonne-toi » est **courte** (2,5 s ; 3 s pour la vidéo de 8h30, qui reste au-dessus de 60 s).
- Fabrication et contrôles : comme plus haut (`render.py preview` → regarder, puis `voix.py` avec la clé `shorts.<format>.voix` ; sans voix : `render.py full`, `audio_recap.py`, ffmpeg). Durée 12 à 45 s, 1080x1920, son, sous-titres lisibles (signature visible pendant l'accroche).
- Fichier : `videos/originaux/<format>-AAAA-MM-JJ.mp4`.

## Toutes les niches NBA : format `special` (choix de Hugo, 09/12/2026)
Pour toucher plus de monde **sans quitter la NBA**, on couvre **toutes les niches NBA**. Format court (12 à 45 s), scènes au choix :
`python3 tools/build_recap.py data.json page.html special`, avec dans data.json :
```
"shorts": {"special": {"header": "🏆 FINALE NBA CUP",
  "hook": {"title": "Wemby 🆚 Tatum", "big": "SAMEDI 2H00", "count": false, "small": "La finale de la NBA Cup 🏆", "twist": "qui gagne ? 🔥"}, "date_label": "Avant la finale",
  "scenes": [
    {"type": "fact", "label": "🏆 LE RECORD", "big": "54", "small": "…", "small2": "…"},
    {"type": "duel", "label": "🔥 EN DEMI-FINALE", "a": {"name": "Wembanyama", "abbr": "SAS"}, "b": {"name": "Tatum", "abbr": "BOS"},
     "rows": [["POINTS", "35", "33"], ["REBONDS", "14", "10"], ["PANIERS À 3 PTS", "4", "7"]], "question": "Team Wemby ou team Tatum ? 👇"},
    {"type": "top", "title": "🏆 LE TOP DE LA SEMAINE", "unit": "pts", "list": [{"name": "…", "abbr": "SAS", "pts": 40}]}]}}
```
- **Débat** (`duel`) : 2 joueurs, 3 ou 4 lignes de stats du **même** match ou de la **même** période (le dire dans `label`) ; le meilleur chiffre de chaque ligne passe en jaune tout seul (`"low": [false, true…]` si le plus petit est le meilleur) ; finir par la question.
- **Record / histoire** (`fact`) : `label` « 🏆 LE RECORD » ou « 📜 L'HISTOIRE », avec la date ; seulement avec une source sûre (NBA.com, ESPN, AP, Basketball-Reference) vérifiée ce jour-là.
- **Classement** (`top`) : 3 ou 4 joueurs, `title` et `unit` au choix (pts, rebonds, contres…), période claire (« de la semaine », « de la NBA Cup »). Avant : lire les feuilles de match de **tous** les matchs de la période (pas seulement ceux qu'on a en tête). Un même joueur peut revenir 2 fois (« les plus gros matchs ») : mettre le match dans `team` (ex. « Spurs · quart contre Dallas »). 4 lignes : la mise en page se resserre toute seule (regarder l'aperçu quand même).
- **Grille « Toutes les niches NBA »** (16h00 = niche n°1, 18h30 = niche n°2 ; le bilan du lundi peut changer l'ordre, mais chaque niche passe au moins 1 fois par semaine) :

| Jour | 16h00 | 18h30 |
|---|---|---|
| Lundi | 🏆 Record | 🆚 Débat |
| Mardi | 🌟 Rookies et draft | ❓ Quiz « Devine le joueur » |
| Mercredi | 📊 Classement (joueurs) | 📖 Histoire d'un joueur |
| Jeudi | 💰 Salaires et contrats | 🔁 Transferts |
| Vendredi | 🏅 Course au MVP et aux trophées | 🆚 Débat |
| Samedi | 🐐 Légendes (Jordan, Kobe, Shaq, Parker…) | ❓ Quiz « Devine le joueur » |
| Dimanche | 📈 Classement des équipes — **carrousel photo** (test, section « Carrousel du dimanche ») | 💡 Le saviez-vous ? |

- Scènes par niche : record, légendes, histoire d'un joueur, salaires, transferts, le saviez-vous → 2 ou 3 `fact` (avec la date) ; débat → `duel` ; rookies → `duel` (2 rookies) ou `top` ; classement, course au MVP → `top` ; classement des équipes → `top` avec `unit` « victoires » et le bilan dans `team` (ex. « 15 victoires, 8 défaites ») ; quiz → 3 `fact` « ❓ INDICE 1 », « ❓ INDICE 2 », « ❓ INDICE 3 » (du plus dur au plus facile), puis un `fact` « ✅ C'ÉTAIT… » avec le nom en grand (accroche : `title` « Devine le joueur 🧠 », `big` « 3 INDICES », `count` false, `small` « du plus dur au plus facile » ; fin « Tu l'avais trouvé ? 👇 »).
- Sources sûres : matchs avec `fetch_sports_data` (scores puis game_stats) ; records, histoire, légendes, trophées avec NBA.com, ESPN, AP ou Basketball-Reference ; salaires avec Spotrac ou ESPN ; transferts : seulement l'officiel, ou une annonce d'une source sûre en le disant (« selon ESPN »), jamais une rumeur de réseau social.
- **Salaires** (10/12/2026) : seulement des montants **déjà fixés** (salaire de la saison en cours, contrat signé). Une prolongation qui n'a pas commencé dépend du futur plafond : ses montants changent d'une source à l'autre (Gilgeous-Alexander : 285 M$ en juillet 2025, 276 M$ pour Bleacher Report en octobre 2026, 67,9 M$ par an pour SI en juin 2026 ; montant final en juin 2027) → jamais en chiffre exact ni en « record », au mieux « environ … selon ESPN ».
- **Transferts** (10/12/2026) : échanges officiels = « offseason trade tracker » / « trade tracker » de NBA.com (seulement l'officiel) + communiqués des équipes sur NBA.com ; date limite = NBA.com « key dates ». Toujours lire la date de la page : les articles « 15 décembre » d'ESPN et CBS de l'an dernier sortent en premier.
- Jour de grand événement (finale, date limite des transferts, All-Star, playoffs, draft, matchs de Noël) : une des 2 niches peut le traiter. Varier les joueurs (pas que Wemby) ; ne pas refaire le sujet d'une autre vidéo du jour.
- Données `tools/originaux/AAAA-MM-JJ-sujet-HHMM.json` (avec `"niche"`), vidéo `videos/originaux/sujet-AAAA-MM-JJ-HHMM.mp4`, tâche « Sujets NBA TikTok » (11h20). Le dimanche à 16h00 : carrousel (section « Carrousel du dimanche », images dans `videos/carrousels/`).
- Aussi : à **21h00** quand le soir est pauvre (aucun match, ou rien d'important), avec une niche qui n'est pas dans les 2 du jour. Légende : 1re ligne = les noms des joueurs + le sujet (« Wembanyama 🆚 Tatum : le duel avant la finale »), question pour commenter.

## Carrousel du dimanche 16h00 (test choisi par Hugo le 09/12/2026)
Idée reprise du fichier « CLAUDE v3 » : des **photos qu'on fait glisser**, parfaites pour un classement. Chaque dimanche, la niche de 16h00 « 📈 Classement des équipes » est un **carrousel photo au lieu d'une vidéo** (1er le 13/12/2026). Le bilan du lundi le compare aux vidéos niches (vues, engagement) et propose à Hugo de le garder, de l'étendre ou d'arrêter : on ne change pas le nombre de carrousels sans lui.
- **Images** (5 à 7, une idée par image, textes courts) — exemple complet : `tools/nba/exemple-carrousel.json`, rendu dans `videos/carrousels/exemple-2026-12-09/` :
  1. `cover` = l'accroche (règles de « Accroche v3 ») : `title` = l'équipe ou la phrase choc (« Les Spurs n°1 »), `big` = le bilan (« 20-5 »), `small` = le contexte avec l'émotion, `twist` = « Glisse pour tout voir 👉 ».
  2. `table` « 🏆 Conférence Ouest », puis `table` « 🏆 Conférence Est » : le top 8, `sub` « Le top 8 · victoires - défaites », `value` = « V-D ». Spurs : `"hl": true` et `"sub": "Wembanyama 🇫🇷"`. Autre Français dans une `sub` seulement si son équipe est vérifiée le jour même.
  3. 1 ou 2 `fact` tirés **du classement du jour** : la course à la 1re place (écart en matchs = ((V1 − V) + (D − D1)) / 2, écrit « 1,5 match »), le pire bilan, une équipe qui monte… Une série, un record ou « mieux que l'an dernier » : seulement avec une source sûre vérifiée le jour même (NBA.com, ESPN).
  4. `end` = la question qui fait commenter (« Qui finit n°1 de l'Ouest ? 👇 ») + `outro` « Le classement NBA chaque dimanche 📈 » (le rituel).
- **Données** : `mcp__widgets__fetch_sports_data` (league `nba`, data_type `standings`) le jour même ; rang = `rank.conference`. `header` « 📈 CLASSEMENT NBA », `date_label` « Au 13 déc. » (la date des chiffres).
- **Fichier** : `tools/originaux/AAAA-MM-JJ-sujet-1600.json` avec `"niche": "Classement des équipes"`, `"format": "carrousel"`, `header`, `date_label`, `slides`.
- **Fabrication** : `python3 tools/carrousel.py tools/originaux/AAAA-MM-JJ-sujet-1600.json videos/carrousels/AAAA-MM-JJ-1600` (2 s). Rapport sur la dernière ligne : `"ok": true` obligatoire ; sinon raccourcir le texte cité dans `alertes` et relancer. **Regarder `planche.jpg` puis chaque image** : tout lisible, rien sous les boutons TikTok (à droite) ni tout en bas. Les lettres hors du français (č, ć, š…) sont écrites sans accent (Doncic, Jokic), les polices ne les ont pas. Images JPEG 1080x1920 : TikTok refuse le PNG.
- **Publication** (commit + push des images, puis vérifier que l'adresse raw de chaque image répond 200) :
  - **Metricool s'il reste une place ce mois-ci** (TikTok peut y ajouter une musique : `autoAddMusic`) : `createScheduledPost` avec `media` = les adresses raw des images **dans l'ordre**, `providers [{"network": "tiktok"}]`, `tiktokData` {`title` (90 caractères au plus), `privacyOption` « PUBLIC_TO_EVERYONE », `autoAddMusic` true, `photoCoverIndex` 0, `disableComment` false, `commercialContentThirdParty` false, `isAigc` false}.
  - **Sinon Buffer** (testé le 09/12/2026 : Buffer accepte un post TikTok à plusieurs images ; pas de choix de musique) : `upload_asset` de chaque image (adresse raw, `name` « slide-NN.jpg »), puis `create_post` (chaîne `6b17de255ead0a865d57137b`, `schedulingType` « automatic », `mode` « customScheduled », `dueAt` 16h00, `assets` = les images dans l'ordre `[{"image": {"id": …, "metadata": {"altText": …}}}]`, `metadata.tiktok` {`title`, `isAiGenerated` false}). Vérifier que le post revient « scheduled ».
  - Légende : 1re ligne « Classement NBA : <l'histoire du jour> 📈 » (ex. « Classement NBA : les Spurs de Wemby n°1 de l'Ouest 📈 »), puis « Glisse pour voir tout le classement 👉 », une question, 3 à 5 hashtags (#NBA #classementNBA #basket #<Équipe>).
  - **Si le carrousel ne peut pas partir** (alerte impossible à corriger, ou Buffer et Metricool refusent les photos) : faire à 16h00 la vidéo `special` habituelle (scène `top` « Classement des équipes ») et le dire dans le rapport.
- **Stats** : un carrousel n'a pas de durée regardée ; on le juge avec les vues et l'**engagement** (partages + commentaires) / vues (STRATEGIE.md, « Tester et garder ce qui marche »).

## Soir ou nuit sans match (ex. 9 → 10 déc. 2026 : pause avant la finale de la NBA Cup)
On ne laisse pas un créneau vide si on peut faire une vraie vidéo, **toujours vraie** : dire clairement « cette semaine », « vendredi »… et ne **jamais** faire passer un ancien match pour un match de la nuit.
- **21h00 `cesoir`, aucun match ce soir** → le prochain grand match (ex. la finale) dans `shorts.cesoir.tonight` (le `tonight` normal reste la liste vide) : `games` = ce match (`time` = heure de Paris, ex. « 2h00 », et le jour dans `title`), `label` « 🏆 LA FINALE », `title` « NBA Cup · nuit de vendredi à samedi », `notes` = 2 faits vrais qui donnent envie (ex. « Wemby : 40 pts en quart, 35 en demie 🇫🇷 ») ; `shorts.cesoir` : `hook` (ex. title « Wemby 🆚 Tatum », big « SAMEDI 2H00 », small « Dans la nuit de vendredi à samedi ⏰ » : 20h00 ET le vendredi = **samedi 2h00** à Paris, jamais « vendredi 2h00 »), `header` « ⏰ À NE PAS RATER », `date_label` (jamais « Ce soir »), `outro` « Team Wemby ou team Tatum ? 👇 ». Émotion : suspense + rivalité (« Enregistre pour ne rien rater ⏰ » en légende).
- **8h30, aucun match terminé cette nuit** → « La NBA en 1 minute » spéciale, plus de 60 s comme d'habitude : `title1` « LA NBA », `title2` « EN 1 MINUTE ⏱️ » (vont dans l'en-tête), `date_label` honnête (ex. « Avant la finale »), accroche = l'événement qui arrive (`hook.title` = les joueurs ou l'événement, ex. « Wemby 🆚 Tatum ») ; `games` = les derniers grands matchs (ex. les 2 demi-finales) avec un `tag` qui dit quand (« Mardi · demi-finale ») ; `facts` = 2 ou 3 chiffres fous des derniers jours (avec le jour) ; `top` = meilleurs marqueurs des derniers jours ; `tonight` = le prochain grand match. Légende : « La NBA en 1 minute ⏱️🏀 » puis l'événement qui arrive.
- **12h30 `francais` / 18h30 `joueur`, aucun match la nuit d'avant** → mêmes formats sur **les derniers jours** : `date_label` « Cette semaine », `header` « 🇫🇷 LES FRANÇAIS CETTE SEMAINE » / « 🔥 LE JOUEUR DE LA SEMAINE » (le plus gros match des derniers jours, avec son jour). Liste dans `shorts.francais.french` (le jour dans `team`, ex. « Spurs · mardi ») : la liste normale reste celle de la nuit (vide). Exemple : `tools/originaux/2026-12-10.json`.
- S'il n'y a vraiment rien de neuf et de vrai à dire : pas de vidéo, et le dire dans le rapport.

Légendes types (vérifier chaque chiffre ; référencement et émotions dans STRATEGIE.md : 1re ligne = mot-clé cherché, puis l'émotion du jour, tutoiement, une question qui demande l'avis ; 3 à 5 hashtags) :
```
Les Français en NBA cette nuit 🇫🇷🏀
<le meilleur Français et sa ligne de stats>, <un 2e Français si besoin>.
Lequel t'a le plus impressionné ? 👇
#NBA #basket #<Joueur> #basketball
```
```
Meilleur joueur NBA de la nuit 🔥 <Nom complet du joueur>
<ligne de stats>. <Équipe> bat <Équipe> <score>.
Qui fait mieux cette saison ? 👇
#NBA #<Joueur> #<Équipe> #basket #basketball
```
```
NBA ce soir ⏰🏀 les matchs à suivre (heure française)
<les matchs, heure de Paris> (<événement si besoin>).
<question sur le match le plus attendu> 👇
#NBA #<NBACup si besoin> #<Joueur> #basket
```
Buffer `metadata.tiktok` : `title` = « Les Français cette nuit 🇫🇷 », « Le joueur de la nuit 🔥 » ou « Ce soir en NBA ⏰ », `isAiGenerated false`, `thumbnailOffset 2500`.
