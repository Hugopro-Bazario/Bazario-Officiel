# Vidéos originales NBA de Hugo (@cosmozoom.tv)

Depuis le 08/12/2026 midi, **tout** le compte est en vidéos originales : 1 vidéo de plus d'une minute à 8h30 + 3 vidéos courtes à 12h30, 18h30 et 21h00. Depuis le 09/12/2026 (10 vidéos par jour, choix de Hugo) : + 3 « sujets NBA » à 14h30, 17h15 et 19h45 (format `special`, tâche « Sujets NBA TikTok » à 11h20).
Style de Hugo sur toutes : fond bleu nuit, jaune, titres Anton, signature « 🏀 @cosmozoom.tv » en bas (et en grand à la fin), ajoutée automatiquement par `recap.js`.
Jamais d'étiquette IA : ce ne sont pas des images IA (texte, chiffres et formes dessinés par notre code).

## « La nuit NBA en 1 minute » (chaque jour à 8h30)

Vidéo **originale de plus d'une minute**, 100 % fabriquée par code, pour viser le Programme de récompenses TikTok
(quand le compte aura 10 000 abonnés et 100 000 vues sur 30 jours, avec un compte personnel).
Jamais d'images de match, jamais « Publicité » ni `#ad`, jamais de mention Prime Video (vaut pour toutes les vidéos).

## Règles
- Aucune image de match, aucun logo (NBA, équipes), aucune photo de joueur : seulement du texte, des chiffres et des formes dessinées par `recap.js`.
- Seulement des faits sûrs (scores, stats) tirés des données du jour ; dans le doute, ne pas l'écrire. Pas de paris, pas de cotes : `fav` vient de la probabilité de victoire des données, écrite « Favori : Équipe NN % ».
- Durée **toujours plus de 60 s** (`build_recap.py` refuse sinon). Musique originale (`audio_recap.py`), pas de voix.
- Publication avec **Buffer** (pas de limite par mois, 10 posts en attente au plus) ; Metricool seulement si Buffer refuse (20 publications par mois civil).

## Données
1. `mcp__widgets__fetch_sports_data` (league `nba`, data_type `scores`) : garder les matchs `closed` dont `local_start` est entre hier 18h00 et aujourd'hui 9h00 (heure de Paris). Un match encore en cours n'est pas mis.
2. Pour chacun, `data_type game_stats` avec son `id` : la star = le joueur qui a marqué le plus (ligne « pts · rbds · pds », et en `extra` un détail fort : tirs réussis, paniers à 3 points).
3. `top` = les 3 meilleurs marqueurs de la nuit. `french` = les joueurs français qui ont joué (liste plus bas), avec leur ligne de stats.
4. `tonight` = les matchs de ce soir et de cette nuit (heure de Paris, `local_start`), avec `fav` si `win_probability` existe. Mettre un titre si c'est un événement (ex. « Demi-finales de la NBA Cup »).
5. Si l'outil n'existe pas : WebSearch puis WebFetch d'une page de scores (ex. ESPN « NBA scoreboard » du jour), et ne garder que ce qui est clairement écrit.

Joueurs français à chercher (noms sans accents dans les données) : Wembanyama, Risacher, Sarr, Coulibaly, Gobert, Salaun/Salaün, Diabate/Diabaté, Essengue, Hayes, Batum, Yabusele, Cissoko, Dieng, Beringer, Traore/Traoré, Diawara, Raynaud, Rupert, Maledon, Fournier, Dadiet, Ajinca, Batcho, Ntilikina, Doumbouya, Fofana.

## Remplir `data.json` (voir l'en-tête de `tools/build_recap.py`)
- `date_label` : « Nuit du 7 au 8 déc. ».
- `hook` : la stat la plus folle (ex. `"big": "54 PTS"`, `"small": "Scottie Barnes a mis le feu 🤯"`). La petite phrase porte **une émotion** (voir STRATEGIE.md, section « Émotions ») : fierté, admiration, suspense, débat.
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

## Formats courts (6 par jour : 3 + 3 sujets NBA) — `build_recap.py data.json page.html <format>`
Même `data.json` que la vidéo du matin (`tools/originaux/AAAA-MM-JJ.json`), mis à jour pour « ce soir ».

| Heure | Format | Contenu | Si impossible |
|---|---|---|---|
| 12h30 | `francais` | Les Français de la nuit (5 au plus, le meilleur en accroche), ~12-14 s | aucun Français n'a joué → `joueur` avec le 2e meilleur joueur |
| 18h30 | `joueur` | Le joueur de la nuit : son match, puis **lui en grand** (ses chiffres un par un + l'émotion), puis le top 3 des marqueurs, ~21 s | — |
| 21h00 | `cesoir` | Les matchs de ce soir et de cette nuit, heure de Paris, favoris, ~12-14 s | aucun match ce soir → **le prochain grand match** (voir « Soir ou nuit sans match ») ; rien d'important à venir → pas de vidéo, le dire |
| 14h30 | `special` | Sujet NBA : **record ou histoire** (`fact`, source sûre du jour), 12-45 s | pas de source sûre → un classement à la place |
| 17h15 | `special` | Sujet NBA : **débat 🆚** (`duel` : 2 joueurs, même match ou même période), 12-45 s | — |
| 19h45 | `special` | Sujet NBA : **classement** (`top`, 3 ou 4 lignes), 12-45 s | — |

- `joueur` prend le 1er de `top` (pour un autre joueur : le mettre en premier dans `top`, son match doit être dans `games` avec sa `star`).
- Depuis le 09/12/2026 : `shorts.<format>` peut aussi remplacer `tonight`, `french_note`, `french_note2` et `top_note` pour ce format seulement (les clés normales restent celles de la vidéo de 8h30). `french_note2` = 2e phrase sous les Français, à 4 s (du nouveau à l'écran quand il n'y a qu'1 ou 2 Français). `"count": false` dans une accroche : le vrai chiffre dès la 1re image (sinon « 19 PTS » s'affiche avant « 20 PTS »).
- Accroche : clé facultative `"shorts": {"cesoir": {"hook": {"big": "DEMI-FINALES", "small": "Wemby et les Spurs à 3h30 🔥"}}}` (aussi `title1`, `title2`, `header`, `outro`, `date_label`). Mettre en avant Wembanyama et les Français quand ils jouent.
- Vidéo de 8h30 : juste après l'accroche, **le joueur de la nuit en grand** (1er de `top`, son match doit être dans `games`). Clé facultative `"emotion"` (au premier niveau de data.json) : un fait vrai qui fait réagir, affiché sous ses chiffres.
- `joueur` : mettre aussi `"shorts": {"joueur": {"emotion": "…"}}`, **un fait vrai qui fait réagir**, calculé avec les vrais chiffres (ex. « 46 % des points des Raptors à lui seul 🤯 » pour 54 points sur 117). Affiché en jaune sous ses chiffres.
- Depuis le 08/12/2026 (18h) : l'accroche (le gros chiffre) arrive **dès la 1re seconde**, chaque scène avance doucement (rien n'est figé), et la fin « Abonne-toi » est **courte** (2,5 s ; 3 s pour la vidéo de 8h30, qui reste au-dessus de 60 s).
- Fabrication et contrôles : comme plus haut (`render.py preview` → regarder, `render.py full`, `audio_recap.py`, ffmpeg). Durée 12 à 45 s, 1080x1920, son, signature visible.
- Fichier : `videos/originaux/<format>-AAAA-MM-JJ.mp4`.

## Sujets NBA en plus : format `special` (choix de Hugo, 09/12/2026)
Pour toucher plus de monde **sans quitter la NBA** : records, histoire, classements, débats. Format court (12 à 45 s), scènes au choix :
`python3 tools/build_recap.py data.json page.html special`, avec dans data.json :
```
"shorts": {"special": {"title1": "LA FINALE", "title2": "LE DUEL 🔥", "header": "🏆 FINALE NBA CUP",
  "hook": {"big": "FINALE", "small": "Wemby 🆚 Tatum : qui gagne ? 🔥"}, "date_label": "Avant la finale",
  "scenes": [
    {"type": "fact", "label": "🏆 LE RECORD", "big": "54", "small": "…", "small2": "…"},
    {"type": "duel", "label": "🔥 EN DEMI-FINALE", "a": {"name": "Wembanyama", "abbr": "SAS"}, "b": {"name": "Tatum", "abbr": "BOS"},
     "rows": [["POINTS", "35", "33"], ["REBONDS", "14", "10"], ["PANIERS À 3 PTS", "4", "7"]], "question": "Team Wemby ou team Tatum ? 👇"},
    {"type": "top", "title": "🏆 LE TOP DE LA SEMAINE", "unit": "pts", "list": [{"name": "…", "abbr": "SAS", "pts": 40}]}]}}
```
- **Débat** (`duel`) : 2 joueurs, 3 ou 4 lignes de stats du **même** match ou de la **même** période (le dire dans `label`) ; le meilleur chiffre de chaque ligne passe en jaune tout seul (`"low": [false, true…]` si le plus petit est le meilleur) ; finir par la question.
- **Record / histoire** (`fact`) : `label` « 🏆 LE RECORD » ou « 📜 L'HISTOIRE », avec la date ; seulement avec une source sûre (NBA.com, ESPN, AP, Basketball-Reference) vérifiée ce jour-là.
- **Classement** (`top`) : 3 ou 4 joueurs, `title` et `unit` au choix (pts, rebonds, contres…), période claire (« de la semaine », « de la NBA Cup »). Avant : lire les feuilles de match de **tous** les matchs de la période (pas seulement ceux qu'on a en tête). Un même joueur peut revenir 2 fois (« les plus gros matchs ») : mettre le match dans `team` (ex. « Spurs · quart contre Dallas »). 4 lignes : la mise en page se resserre toute seule (regarder l'aperçu quand même).
- Chaque jour (depuis le 09/12/2026) : **14h30** record ou histoire, **17h15** débat, **19h45** classement — tâche « Sujets NBA TikTok » (11h20) ; données `tools/originaux/AAAA-MM-JJ-sujet-HHMM.json`, vidéo `videos/originaux/sujet-AAAA-MM-JJ-HHMM.mp4` ; varier les joueurs (pas que Wemby) et ne pas refaire le sujet de 21h00.
- Aussi : à **21h00** quand le soir est pauvre (aucun match, ou rien d'important) ; à **12h30** quand aucun Français n'a joué ; ou quand c'est clairement plus fort que le format normal. Légende : 1re ligne = les noms des joueurs + le sujet (« Wembanyama 🆚 Tatum : le duel avant la finale »), question pour commenter.

## Soir ou nuit sans match (ex. 9 → 10 déc. 2026 : pause avant la finale de la NBA Cup)
On ne laisse pas un créneau vide si on peut faire une vraie vidéo, **toujours vraie** : dire clairement « cette semaine », « vendredi »… et ne **jamais** faire passer un ancien match pour un match de la nuit.
- **21h00 `cesoir`, aucun match ce soir** → le prochain grand match (ex. la finale) dans `shorts.cesoir.tonight` (le `tonight` normal reste la liste vide) : `games` = ce match (`time` = heure de Paris, ex. « 2h00 », et le jour dans `title`), `label` « 🏆 LA FINALE », `title` « NBA Cup · nuit de vendredi à samedi », `notes` = 2 faits vrais qui donnent envie (ex. « Wemby : 40 pts en quart, 35 en demie 🇫🇷 ») ; `shorts.cesoir` : `title1` « LA FINALE », `title2` « WEMBY 🆚 TATUM », `hook` (ex. big « SAMEDI 2H00 », small « Dans la nuit de vendredi à samedi ⏰ » : 20h00 ET le vendredi = **samedi 2h00** à Paris, jamais « vendredi 2h00 »), `header` « ⏰ À NE PAS RATER », `date_label` (jamais « Ce soir »), `outro` « Team Wemby ou team Tatum ? 👇 ». Émotion : suspense + rivalité (« Enregistre pour ne rien rater ⏰ » en légende).
- **8h30, aucun match terminé cette nuit** → « La NBA en 1 minute » spéciale, plus de 60 s comme d'habitude : `title1` « LA NBA », `title2` « EN 1 MINUTE ⏱️ », `date_label` honnête (ex. « Avant la finale »), accroche = l'événement qui arrive ; `games` = les derniers grands matchs (ex. les 2 demi-finales) avec un `tag` qui dit quand (« Mardi · demi-finale ») ; `facts` = 2 ou 3 chiffres fous des derniers jours (avec le jour) ; `top` = meilleurs marqueurs des derniers jours ; `tonight` = le prochain grand match. Légende : « La NBA en 1 minute ⏱️🏀 » puis l'événement qui arrive.
- **12h30 `francais` / 18h30 `joueur`, aucun match la nuit d'avant** → mêmes formats sur **les derniers jours** : `date_label` « Cette semaine », `header` « 🇫🇷 LES FRANÇAIS CETTE SEMAINE » / « 🔥 LE JOUEUR DE LA SEMAINE » (le plus gros match des derniers jours, avec son jour).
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
