# Fabrique des vidéos TikTok « CosmoZoom »

Notice pour l'agent qui fabrique une vidéo. Tout est fait par du code : pas de banque d'images, pas de musique du commerce.

## 1. Installation (session neuve)

```bash
cd tools && npm ci                      # polices Anton + Space Grotesk (intégrées dans la page)
python3 -c "import playwright, numpy, scipy" || pip install --break-system-packages playwright numpy scipy
which ffmpeg                            # obligatoire
```

Le navigateur vient avec la machine (`/opt/pw-browsers` ou `/usr/bin/google-chrome`) : `render.py` le trouve tout seul.
Ne télécharge rien d'autre.

## 2. Une vidéo = 2 fichiers dans `tools/episodes/`

- `<nom>.js` : l'animation. Elle doit définir `window.renderAt(t)`, `window.frameJPEG(t)` et
  `window.META = { W:1080, H:1920, DUR, FPS:30, scenes:[[nom, début, fin], …] }` (scènes de 3 s environ).
  Rendu **déterministe** : tout dépend de `t`, jamais de l'horloge ni de `Math.random()`.
- `audio_<nom>.py` : le son, en synthèse (numpy/scipy), calé sur les mêmes temps que l'animation.

Modèles à copier :

| Format | Animation | Son |
| --- | --- | --- |
| Histoire sans paroles (Pluton et les planètes) | `episodes/pluto1.js` | `episodes/audio_pluto1.py` |
| Faits en français (chiffres) | `episodes/faits1.js` | `episodes/audio_faits1.py` |

Dans `pluto1.js`, **garde** les fonctions de dessin (`body`, `face`, `ringOf`, `drawPlanet`, décor, `mark`, `burst`, `puff`…)
et **réécris** l'histoire : `T` (les temps), `plutoPose`, `plutoFace`, `planetState`, `CAM` (caméra), les accessoires, la fin.
Le flou des ombres ne suit pas le zoom : multiplie-le par `ZS`.

## 3. Commandes

```bash
P=/tmp/ep && mkdir -p $P
python3 build_html.py $P/anim.html episodes/<nom>.js
python3 render.py preview $P/anim.html $P/prev 0 1.5 3 …     # images pleine taille : REGARDE-LES avant le rendu
python3 render.py full $P/anim.html $P/scenes 4               # un .mp4 par scène, puis scenes/video_muette.mp4
python3 episodes/audio_<nom>.py $P/audio.wav
ffmpeg -y -i $P/scenes/video_muette.mp4 -i $P/audio.wav -map 0:v -map 1:a -c:v copy -af volume=-0.3dB \
  -c:a aac -b:a 256k -shortest -movflags +faststart $P/master.mp4
```

## 4. Contrôles obligatoires avant de publier

- Regarde au moins 12 images réparties sur la vidéo, dont la 1re et la dernière (texte lisible, rien de coupé, rien qui se chevauche).
- `ffmpeg -i master.mp4 -vf "blackdetect=d=0.1:pix_th=0.08,freezedetect=n=-55dB:d=0.4" -af ebur128=peak=true -f null -` :
  aucune image noire, aucun plan figé de plus de 0,4 s, son entre **-15 et -13,5 LUFS**, crête réelle **sous -1 dBFS**.
- 1080×1920, 30 images/s, 20 à 26 s.
- Si un contrôle échoue et que tu ne peux pas corriger : **ne publie pas**, explique dans le rapport.

## 5. Règles de fabrication (ce qui fait regarder et s'abonner)

- **1re image** : un gros personnage ou une grosse question, et les mots-clés de recherche écrits à l'écran (6 mots au plus).
- Il se passe quelque chose **toutes les 2 à 3 s**. Jamais d'image fixe.
- Compréhensible **sans le son**. Histoires : aucun dialogue, juste quelques mots anglais simples à l'écran.
- Fin à **suspense** + carte « EP. n+1 → + » (ou « Abonne-toi pour la réponse » pour les faits).
- Zones sûres TikTok : rien d'important au-dessus de y=200, sous y=1480, ni à droite de x=940.
- Faits et chiffres : **vérifiés sur le web le jour même** (NASA, ESA, UAI…). Un doute = on n'écrit pas.
- Interdits : personnages, logos, musiques ou images protégés ; personnes réelles ; contenu trompeur.

## 6. Mise en ligne du fichier

- Copie `master.mp4` dans `videos/<nom>.mp4`, commit **sur la branche `tiktok-media` seulement**, puis push.
- Ne touche jamais à `main` ni au code du site.
- Adresse publique : `https://raw.githubusercontent.com/Hugopro-Bazario/Bazario-Officiel/tiktok-media/videos/<nom>.mp4`

## 7. Programmation (connecteur Metricool, jamais de robot sur TikTok)

- Réseau `tiktok`, `autoPublish: true`, `tiktokData.title` obligatoire, `isAigc: true`, heure de Paris.
- Légende : mot-clé dès les premiers mots, 100 à 200 caractères, **3 à 5 hashtags**, une question qui fait commenter.
  Histoires sans paroles : anglais puis français (`… | …`). Faits : français.
- Avant de programmer : lis les publications déjà prévues pour ne pas doubler un créneau.

## 8. Après chaque vidéo

- Ajoute une ligne dans `SERIE.md` (date, créneau, fichier, idée, légende) et pousse.
