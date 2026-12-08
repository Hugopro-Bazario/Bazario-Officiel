# Vidéo originale « La nuit NBA en 1 minute » (chaque jour à 8h30)

Vidéo **originale de plus d'une minute**, 100 % fabriquée par code, pour viser le Programme de récompenses TikTok
(quand le compte aura 10 000 abonnés et 100 000 vues sur 30 jours, avec un compte personnel).
Ce n'est **pas** un clip de la campagne NBA France : jamais d'images de match, jamais `#ad`, jamais de mention Prime Video.

## Règles
- Aucune image de match, aucun logo (NBA, équipes), aucune photo de joueur : seulement du texte, des chiffres et des formes dessinées par `recap.js`.
- Seulement des faits sûrs (scores, stats) tirés des données du jour ; dans le doute, ne pas l'écrire. Pas de paris, pas de cotes : `fav` vient de la probabilité de victoire des données, écrite « Favori : Équipe NN % ».
- Durée **toujours plus de 60 s** (`build_recap.py` refuse sinon). Musique originale (`audio_recap.py`), pas de voix.
- Publication avec **Buffer** (pas Metricool : on garde Metricool pour les clips de la campagne).

## Données
1. `mcp__widgets__fetch_sports_data` (league `nba`, data_type `scores`) : garder les matchs `closed` dont `local_start` est entre hier 18h00 et aujourd'hui 9h00 (heure de Paris). Un match encore en cours n'est pas mis.
2. Pour chacun, `data_type game_stats` avec son `id` : la star = le joueur qui a marqué le plus (ligne « pts · rbds · pds », et en `extra` un détail fort : tirs réussis, paniers à 3 points).
3. `top` = les 3 meilleurs marqueurs de la nuit. `french` = les joueurs français qui ont joué (liste plus bas), avec leur ligne de stats.
4. `tonight` = les matchs de ce soir et de cette nuit (heure de Paris, `local_start`), avec `fav` si `win_probability` existe. Mettre un titre si c'est un événement (ex. « Demi-finales de la NBA Cup »).
5. Si l'outil n'existe pas : WebSearch puis WebFetch d'une page de scores (ex. ESPN « NBA scoreboard » du jour), et ne garder que ce qui est clairement écrit.

Joueurs français à chercher (noms sans accents dans les données) : Wembanyama, Risacher, Sarr, Coulibaly, Gobert, Salaun/Salaün, Diabate/Diabaté, Essengue, Hayes, Batum, Yabusele, Cissoko, Dieng, Beringer, Traore/Traoré, Diawara, Raynaud, Rupert, Maledon, Fournier, Dadiet, Ajinca, Batcho, Ntilikina, Doumbouya, Fofana.

## Remplir `data.json` (voir l'en-tête de `tools/build_recap.py`)
- `date_label` : « Nuit du 7 au 8 déc. ».
- `hook` : la stat la plus folle (ex. `"big": "54 PTS"`, `"small": "Scottie Barnes a mis le feu 🤯"`).
- `games` : au plus 8, dans l'ordre du plus spectaculaire au moins spectaculaire. `note` : écart de 3 points ou moins → « Victoire d'1 point 😱 » (ou « de N points ») ; écart de 25 ou plus → « Les X gagnent de N points ». `tag` : « NBA Cup » si c'est un match de la NBA Cup.
- `outro` : « La nuit NBA chaque matin à 8h30 ».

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
La nuit NBA en 1 minute ⏱️🏀
<les 2 faits les plus forts de la nuit>
<ce soir ou une question> 👇
#NBA #basket #basketball <#NBACup si besoin>
```
