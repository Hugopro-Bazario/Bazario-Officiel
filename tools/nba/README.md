# Clips NBA (vraies images) — mode d'emploi

> **Repris le 08/12/2026 à 14h45** à la demande de Hugo : **3 clips par jour en plus** des 4 vidéos originales (7 vidéos par jour). « Publicité » **en petit** à l'écran (lisible, c'est la loi), **rien de Prime Video à l'écran**, et la légende garde les tags de la campagne (condition pour avoir le droit aux images). Les vidéos originales sont dans **ORIGINAUX.md**.

Fabrication et publication des TikTok NBA de Hugo, avec les vidéos de la campagne Content Rewards « NBA France » (Prime Video).
Lire aussi **STRATEGIE.md** (ce qui marche, mis à jour chaque lundi) et **journal.json** (clips déjà faits).

## Objectif
- **3 clips par jour** : **10h30, 16h00, 22h30** (heure de Paris). Les autres heures (8h30, 12h30, 18h30, 21h00) sont aux vidéos originales.
- Compte TikTok de Hugo, **100 % NBA en français**, publié via **Metricool** (marque `8656557`, fuseau `Europe/Paris`).
- **Pas de soumission** à la campagne (décision de Hugo, 08/12/2026) : les clips servent à gagner des **abonnés**. Les règles de la campagne restent obligatoires, car les vidéos viennent d'elle.
- But : vues + abonnés (objectif 100 000).

## Règles de la campagne (obligatoires)
- Contenu **en français** pour les fans français. Par post : ≥ 50 % de vues France, ≥ 3 000 vues, ≥ 0,2 % d'engagement.
- **Clips montés et originaux** uniquement (pas de repost brut). Publier vite après les matchs.
- **Seulement les vidéos fournies** par la campagne (page Notion → liens clipro.tv, voir `assets.py`). Aucune autre source.
- Légende : **@primevideosportfr** + **#NBA #PrimeVideo #PrimeVideoSport #ad** + appel à l'action FR : « Retrouvez la NBA sur Prime Video. »
- Accroche : la **meilleure action avant 3 s**, coupes rapides, texte FR à l'écran.
- **Interdit** : bots ou vues achetées ; doublons ou spam ; autres sources ; changer score, ordre ou contexte ; paris ; insultes ou haine ; bagarres ou blessures mises en avant ; image, voix ou commentaire générés par IA ; musique ajoutée (garder le son d'origine) ; tags manquants.
- Mention **« Publicité »** visible toute la vidéo (loi 2023-451) : déjà dans le calque `ovl.py`, **en petit** (22 px, en haut à gauche) mais lisible. Ne pas la rendre plus petite ni l'enlever.
- **Pas de ligne Prime Video à l'écran** (choix de Hugo, 08/12/2026) : `ovl.json` **sans `cta`**. L'appel à l'action « Retrouvez la NBA sur Prime Video. » reste **dans la légende** (obligatoire).
- TikTok : contenu de marque → `commercialContentThirdParty: true` (label « Collaboration commerciale »), `isAigc: false`. **Gardé** (choix de Hugo, 08/12/2026 17h, après vérif) : pour TikTok, une pub = argent **ou tout autre avantage** (ici les images gratuites) ; sans label, la vidéo peut sortir du Pour Toi ; avec label, aucune perte de vues. Ne pas l'enlever.

## Outils (ce dossier)
| Fichier | Rôle |
|---|---|
| `assets.py out.json` | Liste les vidéos de la campagne (plus récentes en premier), avec taille et durée. |
| `asr.py nom…` | Transcrit le commentaire FR de `aud/<nom>.wav` → `aud/<nom>.json` (faster-whisper small). |
| `ovl.py spec.json dossier` | Calques PNG : « Publicité », badge, titre 2 lignes, 1 étiquette par segment (plus de CTA à l'écran). |
| `build.py spec.json sortie.mp4 [t1,t2…]` | Clip 1080x1920 30 i/s : vidéo 16:9 au centre, fond flou, calques, son -14 LUFS. Avec des temps : aperçu en images. |
| `journal.json` | Tous les clips faits. Ne jamais refaire la même action. |
| `STRATEGIE.md` | Ce qui marche. À lire avant de choisir. |

## Installation (session neuve)
```bash
pip install --break-system-packages faster-whisper playwright scipy numpy
[ -d /opt/pw-browsers ] && export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers || python3 -m playwright install chromium
fc-list | grep -i -E "anton|montserrat|color emoji"   # polices nécessaires aux calques
```
Polices manquantes : les télécharger depuis github.com/google/fonts (Anton, Montserrat) et fonts-noto-color-emoji, puis `fc-cache -f`.

## Méthode pour 1 clip
1. `python3 assets.py assets.json` → garder les versions **1920x1080**, les plus récentes, pas encore dans `journal.json`.
2. Télécharger : `curl -sL -o src/<nom>.mp4 <url>` ; son : `ffmpeg -i src/<nom>.mp4 -ac 1 -ar 16000 aud/<nom>.wav` ; texte : `python3 asr.py <nom>`.
3. Chercher dans le texte les moments forts : joueurs (voir STRATEGIE.md), cris du commentateur (« oh ! », « c'est quoi ce… », « monstrueux »), contres, dunks, alley-oops, buzzer-beaters, tirs décisifs, score final.
4. Planches d'images pour caler les coupes (2 à 4 images/s avec l'heure écrite) :
   `ffmpeg -ss A -t 10 -i src/<nom>.mp4 -vf "fps=4,scale=320:-1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{pts\:flt\:A}':x=4:y=4:fontsize=20:fontcolor=yellow,tile=8x5" -frames:v 1 planche.jpg`
   Vérifier **qui** fait l'action (maillot, numéro) et **le score** sur l'image. Les ralentis et gros plans de la diffusion sont les meilleurs moments.
5. Segments : 2 ou 3 morceaux **dans l'ordre du match** (action → ralenti/réaction de la diffusion → score final), **12 à 25 s** au total, meilleure action visible avant 3 s.
6. `ovl.json` : `badge` « NBA Cup · Équipe 🆚 Équipe » (ou « NBA · … »), `title1` + `title2` (ligne 2 en jaune, emoji à la fin), `labels` (1 par segment, ≤ 35 caractères). **Pas de `cta`** (plus de ligne Prime Video à l'écran).
   `spec.json` : `{"src": "src/<nom>.mp4", "segs": [[a, b], …], "ovl": "dossier"}`.
7. `python3 ovl.py …` puis aperçu `python3 build.py spec.json prev.png 1.5,5,9,14` → **regarder les images** → rendu final → vérifier 1080x1920, durée, son ≈ -14 LUFS (`ffmpeg -af ebur128`).
8. Copier dans `videos/nba/nba-NN-<slug>.mp4` (NN = numéro suivant du journal), commit + push **sur la branche `tiktok-media` uniquement**.
   URL publique : `https://raw.githubusercontent.com/Hugopro-Bazario/bazario-officiel/tiktok-media/videos/nba/<fichier>`

## Publication
- Metricool `createScheduledPost` : `blogId 8656557`, `providers [{"network":"tiktok"}]`, `media [URL raw]`, `text` = légende, `publicationDate {dateTime, timezone "Europe/Paris"}`, `videoCoverMilliseconds` (image forte), `tiktokData {title, privacyOption "PUBLIC_TO_EVERYONE", commercialContentThirdParty true, commercialContentOwnBrand false, autoAddMusic false, isAigc false}`.
- **Quota gratuit Metricool : 20 posts publiés par mois civil.** Compter les posts non brouillons du mois (`getScheduledPosts` du 1er au dernier jour du mois, en comptant aussi ceux déjà programmés). Metricool d'abord (il met l'étiquette TikTok « contenu de marque »).
- **Quand Metricool est plein → Buffer** (offre gratuite, pas de limite par mois, 10 posts en attente max par chaîne) :
  - `get_account` → organisation « My organization » (`6b17dc58b5fac3d0ee6a861e`), fuseau Europe/Paris ; `list_channels` → la chaîne TikTok de Hugo (ne jamais deviner l'ID ; le 08/12/2026 : « cosmozoom.tv », `6b17de255ead0a865d57137b`, publication automatique par défaut).
  - Le vrai @ TikTok de Hugo est **@cosmozoom.tv** (les liens Metricool affichent @CosmoZoom).
  - `create_post` : `channelId`, `schedulingType "automatic"`, `mode "customScheduled"`, `dueAt` (ex. `2026-12-12T21:00:00+01:00`), `text` = légende, `assets [{"video": {"url": URL raw, "metadata": {"thumbnailOffset": ms}}}]`, `metadata {"tiktok": {"title": …, "isAiGenerated": false}}`.
  - Buffer ne met pas l'étiquette TikTok « contenu de marque » : la vidéo garde « Publicité » à l'écran et `#ad` dans la légende (obligatoire).
- Si ni Metricool ni Buffer ne peuvent publier → **mode manuel** : ne rien programmer, donner à Hugo le lien de téléchargement, la légende et l'heure.
- **Pas de soumission** sur Content Rewards et **pas de rappels** (décision de Hugo, 08/12/2026). Personne ne se connecte à son compte Content Rewards.

## Fin de campagne
- Page de la campagne (ClipHaus, NBA x Prime Video, 1 $ / 1 000 vues, 150 $ max) : *pas encore notée — la noter ici dès qu'on la trouve*. Les campagnes NBA de ViralClips ne sont **pas** la sienne.
- La campagne est **finie** si sa page dit « Paused », « Completed » ou « Submissions closed », ou montre 0 $ restant, **ou** si le match le plus récent fourni a plus de 5 jours alors que la NBA a joué depuis.
- Campagne finie → **plus aucun clip** avec ses vidéos (sinon : vidéos de Prime Video sans droit → retrait et risque de bannissement du compte). Le dire à Hugo dans le rapport ; la vidéo du matin continue. Le bilan du lundi propose la suite (par ex. des vidéos originales à la place des clips).

## Légende type (référencement : voir STRATEGIE.md)
```
<1re ligne = le mot-clé que les gens cherchent : nom complet du joueur + l'action + emoji>
<contexte vrai : équipes, compétition, score final>
<question pour les commentaires> 👇
Retrouvez la NBA sur Prime Video.
@primevideosportfr #NBA #PrimeVideo #PrimeVideoSport #ad #<Joueur> #<Équipe>
```
- 100 à 200 caractères avant les tags. Nom **complet** du joueur (« Victor Wembanyama »), pas seulement le surnom.
- Une **émotion** par clip (STRATEGIE.md, « Émotions ») : fierté, admiration, suspense, débat ; tutoiement et une question qui demande l'avis.
- Titre TikTok (`tiktokData.title` / `metadata.tiktok.title`) : le même mot-clé (« Victor Wembanyama contre LeBron 🤯 »).
- Le titre à l'écran (`title1` + `title2`) contient le nom du joueur.
