# Leçons des tâches TikTok (auto-amélioration)

Demande de Hugo (09/12/2026) : à chaque fois, s'améliorer dans tout, selon les situations.
**Toutes les tâches TikTok lisent ce fichier au début et l'appliquent.** À la fin de chaque tâche, l'auto-bilan ajoute les vraies leçons ici.
Le bilan du lundi transforme les leçons confirmées en règles (README.md, ORIGINAUX.md, STRATEGIE.md) et range ce fichier (60 lignes au plus).

## Comment écrire une leçon
- Une ligne : `- JJ/MM (tâche) : situation → règle pour la prochaine fois` (+ « → appliqué dans X » si déjà mis dans un guide).
- Seulement du vécu vérifié : une erreur, un raté évité de justesse, une correction, une situation nouvelle, ou quelque chose qui a très bien marché (avec les chiffres).
- 1 à 3 leçons par tâche au plus. Pas de doublon : si la leçon existe déjà, ajoute « (encore le JJ/MM) » à sa ligne.
- Jamais : changer les horaires, le nombre de vidéos, les règles de la campagne ou ce que Hugo a accepté. Code des outils : seulement une petite correction testée (aperçu regardé, contrôles OK) ; sinon, l'écrire ici comme proposition.

## Auto-bilan (fin de chaque tâche, 3 questions)
1. Qu'est-ce qui a raté ou failli rater ?
2. Qu'est-ce que j'ai dû corriger (fait, cadrage, texte, son, publication) ?
3. Quelle situation nouvelle ai-je rencontrée, et qu'ai-je décidé ?

## Leçons
- 08/12 (clips) : le cadre rate le ballon au moment du panier → cadre guidé par la version verticale de la campagne (`vsrc`), anticipation 0,3 s, alertes « HORS CADRE » → appliqué dans README.md.
- 09/12 (clips) : un point rouge « HORS CADRE » sur le logo au centre du terrain = faux ballon → on peut l'ignorer après avoir regardé la planche.
- 09/12 (clips) : « 31 points pour le Français » écrit d'après l'incrustation TV du 3e quart-temps ; Wemby a fini à 40 → toujours vérifier les stats finales (`game_stats`) avant d'écrire un chiffre → appliqué dans README.md (clip 6 refait).
- 09/12 (originaux) : la 1re image des vidéos était vide (l'accroche arrivait après 0,2 s) → accroche déjà à l'écran à la 1re image (recap.js, HOOK0) ; toujours regarder l'aperçu à 0 s → appliqué.
- 09/12 (toutes) : nuit du 9 au 10 sans match (pause avant la finale de la NBA Cup) → règle « Soir ou nuit sans match » → appliqué dans ORIGINAUX.md.
- 09/12 (clips) : un clip d'un match d'il y a 4 jours marche mieux s'il est relié à l'actu du jour (ex. Tatum : « et cette nuit, 33 points pour aller en finale ») → dans la légende, relier le clip à la dernière nouvelle vraie du joueur.
- 09/12 (clips) : modifier un post Metricool change son ID → mettre à jour `metricool_id` dans journal.json à chaque modification.
- 09/12 (courts 12h30-21h00) : l'exemple « VENDREDI 2H00 » était faux (finale vendredi 20h00 ET = samedi 2h00 à Paris) → toujours convertir l'heure ET → Paris et écrire « samedi 2h00 » / « nuit de vendredi à samedi » → appliqué dans ORIGINAUX.md.
- 09/12 (courts) : 1 seul Français dans la nuit → scène des Français presque vide ; 1re image à « 19 PTS » (le chiffre compte) à côté de « Memphis : 19 » → `french_note2` et `"count": false` dans l'accroche → appliqué dans recap.js et ORIGINAUX.md.
- 09/12 (courts) : `fetch_sports_data` absent → sources sûres : NBA.com « key dates » (heure de la finale), Bleacher Report et NerdSports (stats) ; legz.com.au range par date US mais affiche l'heure UTC (ne pas s'y fier pour l'heure). Risacher joue à Dallas en 2026-27.
- 09/12 (clips) : le « 31 points pour le Français » était dit par le commentateur au 3e quart-temps (transcription) → un mot du commentateur peut être vrai sur le moment mais faux comme total : vérifier avec `game_stats` avant de l'écrire.
- 09/12 (clips) : un sous-titre qui répète l'étiquette ne sert à rien (test du clip 6) → sous-titres = autres mots du commentateur que l'étiquette → appliqué dans README.md.
- 09/12 (sujets) : top à 4 lignes → la 4e passait sous la signature et la note tombait dans la zone de la légende TikTok → mise en page serrée pour 4 lignes (recap.js) ; toujours regarder l'aperçu de la scène top → appliqué.
- 09/12 (sujets) : « Tatum 33 pts » était en demie, pas en quart (27 en quart) → avant un classement, lire les feuilles de match de tous les matchs de la période → appliqué dans ORIGINAUX.md.
- 09/12 (analyse avec Hugo) : vidéos originales regardées 2 à 5 s en moyenne (Buffer) contre 28 s pour la meilleure vidéo du compte ; on voyait la rubrique en grand, le nom en petit, puis un balayage jaune à 3 s → accroche v3 : `hook.title` (nom ou phrase choc) en énorme dès 0 s, `hook.twist` vers 1,3 s, plus de balayage → appliqué dans recap.js, build_recap.py, ORIGINAUX.md (« Accroche v3 »).
- 09/12 (soirée spéciale) : TikTok limite à ~15 vidéos par 24 h glissantes via l'API (Buffer + Metricool ensemble ; erreur spam_risk_too_many_posts) → avant d'ajouter des vidéos en plus, compter les vidéos des 24 h passées ET l'effet sur les vidéos prévues le lendemain matin (fenêtre glissante) ; garder 1 place de marge.
- 09/12 (clip 9, Giannis) : la transcription disait « Yannis » sur le panier à 95-94, mais l'image montre Bam Adebayo (n°13, nom sur le maillot) → toujours lire le numéro ou le nom sur le maillot ; Giannis porte le n°7 au Heat (vérifié sur le web) → appliqué dans README.md (« Identité du joueur »).
- 09/12 (clip 9) : version verticale de la campagne plus courte (599 s contre 606 s) → décalage différent à chaque segment, mesuré sur le son → `voff` dans spec.json (build.py, reframe.py) → appliqué dans README.md (« Version verticale décalée »).
- 09/12 (clip 9) : le titre cachait le dunk (panier en haut de l'image, à 2,6 s) → `title_s` réduit à 2,2 s → appliqué dans README.md (« Titre et action »).
- 09/12 (voix, avec Hugo) : 1re voix gratuite (Piper) jugée pas assez naturelle → Kyutai Pocket TTS (french_24l, « estelle ») validé par Hugo → `tools/voix.py`, appliqué dans ORIGINAUX.md (« Voix off »).
- 09/12 (voix) : cette voix est tirée au hasard à chaque fois et se trompe parfois (« trente-huit » entendu « rentre huit », « les Spurs prennent » → « craignent », « NBA Cup » mâché) → contrôle par reconnaissance vocale à vitesse normale, nombres entendus exactement, 4 essais et on garde le meilleur → appliqué dans voix.py.
- 09/12 (voix) : écrire « N B A » (lettres séparées) est dit bien plus nettement que « NBA » ou « N.B.A. » ; les noms anglais tels quels (Cooper Flagg, Spurs) sortent mieux qu'en phonétique (« Koupeur », « Speurz ») → automatique dans voix.py.
- 09/12 (voix) : un « prompt » Whisper qui finit par les mots du début de l'audio les fait sauter (« Cooper Flagg » disparaissait) → les noms au début du prompt, une phrase neutre à la fin → appliqué dans voix.py.
- 09/12 (voix) : à y 1350, les sous-titres touchaient les notes du bas (match, top à 3-4 lignes, fin de scène zoomée) → sous-titres dans la bande de la signature (y 1458), signature seulement pendant l'accroche, pas de sous-titres sur une scène trop remplie en bas → appliqué dans voix.py et recap.js.
- 09/12 (voix) : la reconnaissance écrit « carton » pour « quart-temps » et « Bah » pour « bat » alors que la voix dit juste (fausses alertes, essais perdus) → comparaison sur les sons (espeak-ng de piper-tts), plus sur les lettres → appliqué dans voix.py.
- 09/12 (carrousel) : Anton et Space Grotesk (sous-ensemble latin) n'ont pas č, ć, š, ž : « DONČIĆ » s'affichait avec une autre police → écrites sans accent À L'ÉCRAN (Doncic, Jokic, Sengün) dans les carrousels, les vidéos et les sous-titres (tools/lettres.py, accord de Hugo le 09/12) ; la voix garde le vrai nom → appliqué dans carrousel.py, build_recap.py, voix.py.
- 09/12 (carrousel) : une lueur jaune (text-shadow) sur un texte en overflow:hidden laissait un rectangle sombre autour du chiffre → mesurer le texte avec un span, sans overflow:hidden → appliqué dans carrousel.py. Buffer accepte un post TikTok à plusieurs images (brouillon testé puis supprimé).
- 10/12 (nuit) : top « les plus gros matchs » avec un joueur 2 fois (équipe « Spurs · quart contre Dallas ») → la scène du joueur écrivait « quart contre Dallas » sous le score de la demie (faux) → une équipe avec « · » n'est plus ajoutée sous le score (recap.js, aperçu regardé) → appliqué.
- 10/12 (nuit, stats) : Buffer mesure les chiffres ~1 fois par jour (`metricsUpdatedAt`) ; une vidéo publiée après la dernière mesure revient avec des 0 partout (faux 0), et Metricool n'avait plus le nombre d'abonnés après le 07/12 → dans stats.json : null si la mesure est avant la publication, `stats_du` (date de la mesure) et `compte` (plus de 24 h) → appliqué dans stats.json.
- 10/12 (voix) : « les Knicks » entendu « l'échnique » (la voix disait le K) → `"_prononcer": {"Knicks": "Nix"}` : entendu « les Knicks » au 1er essai → appliqué dans ORIGINAUX.md (« Voix off »).
- 10/12 (clips) : les 2 demi-finales (Celtics-Hawks, Spurs-Grizzlies) étaient sur la page de la campagne APRÈS les quarts : l'ordre d'assets.py n'est pas l'ordre des dates → pour chaque match pas encore dans le journal, regarder 1 image (bandeau « SEMIFINALS », score) avant de choisir → appliqué dans README.md (étape 1).
- 10/12 (clips) : sous-titres : la transcription `small` se trompait de mots (« son action » au lieu de « cette action ») et « ? » partait seul à la ligne → retranscrire 30 à 40 s autour du moment avec faster-whisper `medium` (mots horodatés, ~30 s) + espaces insécables entre les derniers mots → appliqué dans README.md (étape 6).
- 10/12 (clips) : tir de loin en plan large : le cadre partait vers le panier avant le tir (tireur invisible) → `keys` sur le tireur jusqu'au tir puis vers le panier, posées 0,3 s après le moment voulu (le cadre anticipe de 0,3 s) → appliqué dans README.md (étape 7).
