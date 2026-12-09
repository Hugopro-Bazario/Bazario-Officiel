"""Lettres que nos polices n'ont pas (Anton et Space Grotesk : seulement les lettres du français).
č, ć, š, ž, ņ, ğ, Ş… seraient dessinées avec une autre police (vu le 09/12/2026 : « Dončić » à moitié dans
une autre police). Pour l'écriture À L'ÉCRAN seulement, on les écrit sans accent, comme la presse française :
Dončić → Doncic, Jokić → Jokic, Şengün → Sengün, Porziņģis → Porzingis. Les lettres du français (é, è, ê, à,
ç, ô, ù, ü, œ…) ne changent pas. Jamais pour le texte de la voix (voix.py garde le texte d'origine).
Utilisé par build_recap.py (vidéos), voix.py (sous-titres) et carrousel.py (carrousels).
"""
import unicodedata

KEEP = set("ıŒœ")                                   # présents dans nos polices
EXTRA = {"Ł": "L", "ł": "l", "Đ": "D", "đ": "d", "Ħ": "H", "ħ": "h"}   # sans accent séparable


def latin(x, changed=None):
    """Remplace dans x (texte, liste ou dict : seulement les valeurs) les lettres U+0100 à U+024F
    absentes de nos polices. changed (dict facultatif) reçoit {avant: après} pour le rapport."""
    if isinstance(x, dict):
        return {k: latin(v, changed) for k, v in x.items()}
    if isinstance(x, list):
        return [latin(v, changed) for v in x]
    if not isinstance(x, str):
        return x
    out = "".join(c if not ("Ā" <= c <= "ɏ") or c in KEEP else
                  EXTRA.get(c) or "".join(k for k in unicodedata.normalize("NFD", c) if not unicodedata.combining(k))
                  for c in x)
    if changed is not None and out != x:
        changed[x] = out
    return out
