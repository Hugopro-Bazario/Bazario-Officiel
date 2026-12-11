# Clips NBA (vraies images) — mode d'emploi

> **PLEIN ÉCRAN depuis le 08/12/2026 (17h45)**, demande de Hugo : l'image de match remplit tout l'écran vertical et le cadre suit l'action (`reframe.py`). Plus de bande 16:9 au milieu sur fond flou.
>
> **Repris le 08/12/2026 à 14h45** à la demande de Hugo : **3 clips par jour en plus** des 4 vidéos originales (7 vidéos par jour) — aujourd'hui : voir « Objectif ». « Publicité » **en petit** à l'écran (lisible, c'est la loi), **rien de Prime Video à l'écran**, et la légende garde les tags de la campagne (condition pour avoir le droit aux images). Les vidéos originales sont dans **ORIGINAUX.md**.

Fabrication et publication des TikTok NBA de Hugo, avec les vidéos de la campagne Content Rewards « NBA France » (Prime Video).
Lire aussi **STRATEGIE.md** (ce qui marche, mis à jour chaque lundi) et **journal.json** (clips déjà faits).

> **Qualité v2 (09/12/2026, demande de Hugo)** : titre d'accroche visible **dès la 1re image** (plus de fondu d'entrée), **bas de l'image assombri** (cache le bandeau du score de la télé, coupé et agrandi par le plein écran, et rend la légende TikTok lisible), agrandissement **Lanczos** (plus net) et encodage final **CRF 18 / preset slow** (plus de détails après le réencodage de TikTok). Rien à changer dans la méthode : c'est dans `ovl.py`, `build.py` et `reframe.py`. Un clip pèse ~40 Mo pour 18 s (GitHub accepte jusqu'à 100 Mo).

## Objectif
- **4 clips par jour** (depuis le 11/12/2026, choix de Hugo du 10/12 : **4 clips + 3 vidéos originales de 1 min**) : **10h30, 12h30, 21h00 et 22h30** (heure de Paris). Les autres heures (8h30, 16h00, 18h30) sont aux vidéos originales de plus d'1 min (ORIGINAUX.md). Fabriquer et programmer **un créneau après l'autre**, dans l'ordre (10h30 d'abord), et revérifier juste avant de programmer que le créneau est libre.
- **Plan B** : s'il n'y a pas de clip à 12h30, 21h00 ou 22h30 (campagne finie, clip raté), la tâche « Vidéos courtes NBA TikTok (plan B) » (10h40) y met une vidéo originale. (Du 10/12 : 2 clips, 10h30 et 22h30.)
- **Réserve de secours** (choix de Hugo du 10/12) : un créneau de clip qui resterait vide (campagne finie, clip raté ou pas prêt 30 min avant) reçoit tout de suite une **vidéo originale de la réserve** (ORIGINAUX.md « Réserve de secours ») : surtout **10h30**, que le plan B ne peut pas rattraper. Ce n'est pas un clip : sans #ad ni Prime Video.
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
- TikTok : label « Collaboration commerciale » **désactivé** → `commercialContentThirdParty: false`, `isAigc: false`. Choix de Hugo le 09/12/2026, après avoir été prévenu : pour TikTok, une pub = argent **ou tout autre avantage** (ici les images gratuites) et une vidéo de marque sans label peut être moins diffusée (Pour Toi). **Restent obligatoires** : « Publicité » à l'écran et tous les tags de la légende (dont #ad).

## Outils (ce dossier)
| Fichier | Rôle |
|---|---|
| `assets.py out.json` | Liste les vidéos de la campagne (plus récentes en premier), avec taille et durée. |
| `asr.py nom…` | Transcrit le commentaire FR de `aud/<nom>.wav` → `aud/<nom>.json` (faster-whisper small). |
| `ovl.py ovl.json dossier` | Calques PNG : `base.png` (« Publicité » + léger dégradé en bas), `title.png` (badge + titre 2 lignes, accroche des 3 premières secondes), 1 étiquette par segment. Plus de CTA à l'écran. |
| `build.py spec.json sortie.mp4 [t1,t2…]` | Clip **PLEIN ÉCRAN** 1080x1920 30 i/s : le cadre suit l'action, coup de zoom + flash à chaque coupe, titre 3 s puis étiquettes, son -14 LUFS. Écrit aussi les **planches de contrôle** `work/sheet<i>.jpg` (dossier `work` à côté de spec.json, avec un cache : refaire un rendu est rapide). Avec des temps : aperçu en images. |
| `reframe.py` | Le suivi de l'action pour le plein écran : ballon et joueurs détectés (YOLOX-S, `models/yolox_s.onnx`, licence Apache-2.0), sujet des gros plans, mouvement des joueurs, coupes de plan ; trajet de caméra lisse. Test seul : `python3 reframe.py src.mp4 a b - planche.jpg`. |
| `journal.json` | Tous les clips faits. Ne jamais refaire la même action. |
| `STRATEGIE.md` | Ce qui marche. À lire avant de choisir. |

## Installation (session neuve)
```bash
pip install --break-system-packages faster-whisper playwright scipy numpy
python3 -c "import cv2" 2>/dev/null || pip install --break-system-packages opencv-python-headless   # plein écran (reframe.py)
[ -d /opt/pw-browsers ] && export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers || python3 -m playwright install chromium
fc-list | grep -i -E "anton|montserrat|color emoji"   # polices nécessaires aux calques
```
Polices manquantes : les télécharger depuis github.com/google/fonts (Anton, Montserrat) et fonts-noto-color-emoji, puis `fc-cache -f`.

## Méthode pour 1 clip
1. `python3 assets.py assets.json` → choisir les matchs les plus récents pas encore dans `journal.json` (**l'ordre de la liste n'est pas toujours celui des dates** : le 10/12, les demi-finales étaient après les quarts ; regarder 1 image de chaque match nouveau : bandeau « SEMIFINALS », score), et télécharger **les 2 versions** de chaque match : **1920x1080** (`src/<nom>.mp4`, l'image) **et 608x1080** (`src/<nom>_vertical.mp4`, la version verticale de la campagne : son cadrage de monteur guide le plein écran).
   **Gagner du temps** (11/12 : 4 clips programmés à 9h17, avant le plan B de 10h40) : dès le début, en arrière-plan, télécharger (~10 s par fichier) et transcrire en `small` tous les matchs candidats (~2 à 4 min par match) ; pendant ce temps, une planche par match sur les images-clés (`ffmpeg -skip_frame nokey -i src/<nom>.mp4 -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,4.5)',scale=300:-1,drawtext=…,tile=8x9" -fps_mode vfr`, ~10 s) pour voir scores et temps forts ; `medium` seulement sur 7 à 20 s autour du moment (~15 à 30 s).
2. Télécharger : `curl -sL -o src/<nom>.mp4 <url>` ; son : `ffmpeg -i src/<nom>.mp4 -ac 1 -ar 16000 aud/<nom>.wav` ; texte : `python3 asr.py <nom>`.
3. Chercher dans le texte les moments forts : joueurs (voir STRATEGIE.md), cris du commentateur (« oh ! », « c'est quoi ce… », « monstrueux »), contres, dunks, alley-oops, buzzer-beaters, tirs décisifs, score final.
4. Planches d'images pour caler les coupes (2 à 4 images/s avec l'heure écrite) :
   `ffmpeg -ss A -t 10 -i src/<nom>.mp4 -vf "fps=4,scale=320:-1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{pts\:flt\:A}':x=4:y=4:fontsize=20:fontcolor=yellow,tile=8x5" -frames:v 1 planche.jpg`
   Vérifier **qui** fait l'action (maillot, numéro) et **le score** sur l'image. Les ralentis et gros plans de la diffusion sont les meilleurs moments.
   **Chiffres de la télé = chiffres du moment, pas du match** : un total affiché pendant le match (ex. « 31 PTS » au 3e quart-temps) n'est **pas** le total final. Avant d'écrire un chiffre de joueur (titre, étiquette, légende), vérifier les stats finales avec `mcp__widgets__fetch_sports_data` (`scores` puis `game_stats` du match). **Si cet outil manque** (11/12) : ESPN par Firecrawl, `alexandria_library_read` → `espn-com` `sports-data/team_schedule` (`team_id` du club, ex. Spurs 24, Pistons 8, Nuggets 7 : date et `event_id` de chaque match) puis `sports-data/boxscore` (`event_id`) : score final, stats **et numéro de maillot** de chaque joueur (le comparer au numéro vu sur l'image), 5 crédits par appel. Un chiffre en cours de match s'écrit « Déjà 31 pts… » avec le vrai total (« il finira à 40 »). Erreur du 09/12/2026 (clip 6 refait) : ne pas la refaire.
5. Choisir d'abord **l'émotion** du clip (STRATEGIE.md, « Émotions » : adrénaline, choc, suspense, fierté, admiration, rivalité, revanche, joie), la noter dans le journal (champ `emotion`). Segments : 2 ou 3 morceaux **dans l'ordre du match** (action → ralenti/réaction de la diffusion → score final), **12 à 25 s** au total, meilleure action visible avant 3 s. **Adrénaline** : l'action, puis **le ralenti de la télé** (meilleure qualité qu'un ralenti fabriqué : la vidéo de la campagne est en 30 images/s), puis la réaction (banc, foule, visage).
6. `ovl.json` : `badge` « NBA Cup · Équipe 🆚 Équipe » (ou « NBA · … »), `title1` + `title2` (ligne 2 en jaune, emoji à la fin), `labels` (1 par segment, ≤ 35 caractères). **Pas de `cta`** (plus de ligne Prime Video à l'écran).
   **Sous-titres du commentateur** (comme les gros comptes : beaucoup regardent sans le son) : `"subs": [[début, fin, "mots exacts"], …]` en secondes du clip final, affichés au-dessus de l'étiquette avec 🎙️ et « ». Règles : seulement les **mots exacts** du commentateur, lus dans la transcription (`asr.py`) **et** vérifiés avec l'image (noms souvent mal entendus : les corriger ou ne pas les mettre) ; 3 à 7 mots ; les cris et phrases fortes (« Oh oui, oh oui ! », « La passe parfaite ») ; jamais la même chose que l'étiquette ; jamais pendant le titre (après 3,5 s) ; un chiffre dit pendant le match = chiffre du moment (étape 4) ; `**mot**` = en jaune (le nom du joueur). 1 à 3 sous-titres par clip ; dans le doute, aucun. Mots exacts : retranscrire 30 à 40 s autour du moment avec faster-whisper `medium` (mots horodatés, `initial_prompt` avec les noms, ~30 s de calcul ; plus juste que `small`) ; si le téléchargement du modèle est bloqué, garder `small` et seulement les mots sûrs. Espaces insécables (` `) entre les 2 ou 3 derniers mots, sinon « ? » part seul à la ligne.
   `spec.json` : `{"src": "src/<nom>.mp4", "vsrc": "src/<nom>_vertical.mp4", "segs": [[a, b], …], "ovl": "dossier"}` (+ `"keys"` si besoin, voir 7). Toujours mettre `vsrc` quand la campagne fournit la version 608x1080 du match.
   **Version verticale décalée** : si les 2 versions n'ont pas la même durée (ex. 606 s contre 599 s), le monteur a coupé autrement et les temps ne collent plus. Mesurer le décalage de chaque segment sur le son (enveloppe à 100 Hz de `aud/<nom>.wav` et du son de la version verticale, corrélation `scipy.signal.fftconvolve` d'une fenêtre de 6 à 8 s autour du segment) et l'écrire dans `"voff": [o0, o1, …]` (temps vertical = temps TV + o). Sans `voff`, le cadrage du monteur est perdu sur ces segments (le suivi marche quand même, en moins bien).
   **Titre et action** : le titre (en haut, de 0 à `title_s` s, 3,2 s par défaut) cache le haut de l'image, donc le panier. Si le dunk ou le panier tombe avant la fin du titre, réduire `"title_s"` dans spec.json (ex. 2,2 s pour un dunk à 2,6 s) : le titre doit être parti au moment du panier.
   **Identité du joueur** : la transcription se trompe souvent de nom (09/12 : « Yannis » dit sur un panier de Bam Adebayo, n°13). Toujours lire le **numéro ou le nom sur le maillot** au moment de l'action, et vérifier sur le web le numéro d'un joueur qui a changé d'équipe (ex. Giannis Antetokounmpo : n°7 au Heat depuis juillet 2026).
7. `python3 ovl.py …` puis aperçu `python3 build.py spec.json prev.png 0.5,3.5,…` (≈ 2 à 3 min par clip : détection + rendu) → **regarder** les images d'aperçu **et** les planches `work/sheet<i>.jpg` (en haut l'image TV avec la fenêtre gardée en jaune, en bas le rendu vertical) :
   - l'action (ballon, joueur qui fait l'action, panier au moment du dunk ou du contre) doit être **dans le cadre** ; le titre ne doit pas cacher la tête du joueur ;
   - **au moment où le panier est marqué (ou le contre), on doit voir le ballon ET le panier** : c'est le moment que les gens attendent. Le cadre anticipe l'action de 0,3 s (reframe.py), et build.py écrit « ⚠️ ballon HORS DU CADRE à … s » quand le ballon détecté sort du cadre : regarder ces moments sur la planche (marqués HORS CADRE en rouge) ; un vrai raté → repère `keys` et relancer ; un faux ballon (objet, public) → on peut ignorer ;
   - si le cadre rate l'action : ajouter des repères dans spec.json, `"keys": {"<n° du segment>": [[t, x], …]}` avec t = secondes depuis le début du segment et x = position de l'action dans l'image TV (0 = bord gauche, 0,5 = milieu, 1 = bord droit), puis relancer (seul ce segment est refait). Le cadre anticipe de 0,3 s : pour qu'il soit sur x au temps t, poser le repère vers t + 0,3, un repère toutes les 0,4 à 0,8 s. Tir de loin en plan large : repères sur le tireur jusqu'au tir, puis vers le panier (clip 11).
   Puis rendu final → vérifier 1080x1920, durée, son ≈ -14 LUFS (`ffmpeg -af ebur128`), « Publicité » visible.
   **Son trop bas** (clip court, 11/12 : -15,3 LUFS sur 13 s) : corriger le fichier final en 2 passes, image copiée : mesurer avec `-af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null -`, puis réappliquer avec `measured_I/TP/LRA/thresh`, `offset` et `linear=true` (`-c:v copy -c:a aac -b:a 192k`) → -14,1 LUFS.
8. Copier dans `videos/nba/nba-NN-<slug>.mp4` (NN = numéro suivant du journal), commit + push **sur la branche `tiktok-media` uniquement**.
   URL publique : `https://raw.githubusercontent.com/Hugopro-Bazario/bazario-officiel/tiktok-media/videos/nba/<fichier>`

## Publication
- Metricool `createScheduledPost` : `blogId 8656557`, `providers [{"network":"tiktok"}]`, `media [URL raw]`, `text` = légende, `publicationDate {dateTime, timezone "Europe/Paris"}`, `videoCoverMilliseconds` (1200 : image avec le titre, la plus efficace sur la grille du profil), `tiktokData {title, privacyOption "PUBLIC_TO_EVERYONE", commercialContentThirdParty false, commercialContentOwnBrand false, autoAddMusic false, isAigc false}`.
- **Quota gratuit Metricool : 20 posts publiés par mois civil.** Compter les posts non brouillons du mois (`getScheduledPosts` du 1er au dernier jour du mois, en comptant aussi ceux déjà programmés). Metricool d'abord.
- **Quand Metricool est plein → Buffer** (offre gratuite, pas de limite par mois, 10 posts en attente max par chaîne) :
  - `get_account` → organisation « My organization » (`6b17dc58b5fac3d0ee6a861e`), fuseau Europe/Paris ; `list_channels` → la chaîne TikTok de Hugo (ne jamais deviner l'ID ; le 08/12/2026 : « cosmozoom.tv », `6b17de255ead0a865d57137b`, publication automatique par défaut).
  - Le vrai @ TikTok de Hugo est **@cosmozoom.tv** (les liens Metricool affichent @CosmoZoom).
  - `create_post` : `channelId`, `schedulingType "automatic"`, `mode "customScheduled"`, `dueAt` (ex. `2026-12-12T21:00:00+01:00`), `text` = légende, `assets [{"video": {"url": URL raw, "metadata": {"thumbnailOffset": ms}}}]`, `metadata {"tiktok": {"title": …, "isAiGenerated": false}}`.
  - Ni Metricool ni Buffer ne mettent l'étiquette TikTok (choix de Hugo, 09/12/2026) : la vidéo garde « Publicité » à l'écran et `#ad` dans la légende (obligatoire).
- Si ni Metricool ni Buffer ne peuvent publier → **mode manuel** : ne rien programmer, donner à Hugo le lien de téléchargement, la légende et l'heure.
- **Pas de soumission** sur Content Rewards et **pas de rappels** (décision de Hugo, 08/12/2026). Personne ne se connecte à son compte Content Rewards.

## Fin de campagne
- Page de la campagne (ClipHaus, NBA x Prime Video, 1 $ / 1 000 vues, 150 $ max) : *pas encore notée — la noter ici dès qu'on la trouve*. Les campagnes NBA de ViralClips ne sont **pas** la sienne (la recherche web tombe sur elles : contentrewards.com/discover/dcb8fc54-… et /b0efa0c0-…, « Paused », 10/12).
- Dates des matchs fournis (NBA.com, vérifié le 10/12) : quarts 4 et 5/12, demi-finales 8/12 (Celtics-Hawks, Spurs-Grizzlies). Finale le 11/12 à 20h00 ET (samedi 2h00 à Paris).
- 11/12 : toujours les **mêmes 13 matchs** (aucun nouveau depuis les demi-finales du 8/12 ; page de la campagne toujours introuvable sur le web, seulement ViralClips). Dates ESPN des matchs de groupe : Nuggets-Rockets et Pistons-Raptors 20/11, Hawks-Pistons 22/11, Spurs-Lakers 27/11 (heure US). Sans nouveau match fourni, la règle des 5 jours rend la campagne « finie » vers le **14/12**. Matchs encore jamais utilisés : Hawks-Pistons, Nuggets-Rockets (Jokić : passes, contre de Bagley), et 2 matchs sans version 1920x1080 (Pacers-Knicks, 76ers-Pacers).
- La campagne est **finie** si sa page dit « Paused », « Completed » ou « Submissions closed », ou montre 0 $ restant, **ou** si le match le plus récent fourni a plus de 5 jours alors que la NBA a joué depuis.
- **Campagnes de rechange** (choix de Hugo du 10/12, secours n°1) : Prime Video lance ses campagnes **match par match** chez plusieurs agences (ClipHaus, ViralClips : ex. « NBA Lakers - Portland X ViralClips® », en pause le 10/12, 0 $ restant). Chaque lundi, le bilan cherche sur Content Rewards (contentrewards.com/discover : « NBA », « Prime Video ») celles qui sont **ouvertes** (pas « Paused », budget restant) et qui **fournissent les vidéos** ; jamais les montages sur une chanson (vidéos non fournies → interdit). Hugo s'inscrit **lui-même** et envoie le lien des vidéos ; on adapte alors `assets.py` (page des vidéos de la nouvelle campagne) et on note ses règles ici.
- Campagne finie → **plus aucun clip** avec ses vidéos (sinon : vidéos de Prime Video sans droit → retrait et risque de bannissement du compte). Le dire à Hugo dans le rapport ; les 3 vidéos originales de 1 min continuent, et le **plan B** remplit 12h30 et 21h00 avec des vidéos courtes originales (10h30 et 22h30 restent vides). Le bilan du lundi propose la suite (par ex. des vidéos originales à la place des clips).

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
