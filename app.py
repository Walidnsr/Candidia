#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Candidia — Candidatures Spontanées (Dashboard Futuriste 2026)
Lancement : python -m streamlit run app.py
"""

import base64, csv, hashlib, html as html_mod, io, json, re, smtplib, time
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

try:
    import anthropic
except ImportError:
    st.error("Lance : python -m pip install -r requirements.txt")
    st.stop()

try:
    from google_auth_oauthlib.flow import Flow
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request as GRequest
    from googleapiclient.discovery import build as gbuild
    GOOGLE_OK = True
except ImportError:
    GOOGLE_OK = False

# ─── Chemins ──────────────────────────────────────────────────────────────────
DIR       = Path(__file__).resolve().parent
CONFIG_F  = DIR / "config.json"
ENVOYES_F = DIR / "envoyes.csv"
PROFIL_F  = DIR / "profil.txt"
STATUTS_F = DIR / "statuts.json"
PROFIL_JSON_F = DIR / "profil_details.json"
PHOTO_F   = DIR / "photo_utilisateur.bin"
PHOTO_META_F = DIR / "photo_utilisateur.json"
CV_PROFIL_F = DIR / "cv_profil.bin"
CONTACTS_DB_F = DIR / "contacts_base.csv"
ENTRETIENS_F = DIR / "entretiens.csv"
RELANCES_F = DIR / "relances.csv"

STATUTS = ["En attente", "Répondu", "Entretien", "Refus"]

# ─── Icônes SVG professionnelles (remplacent les emojis dans le HTML) ─────────
def _svg(paths: str, size: int = 20) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" style="vertical-align:-3px">{paths}</svg>')

ICONES = {
    "recherche": _svg('<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>'),
    "alerte":    _svg('<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'),
    "contacts":  _svg('<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>', 22),
    "fusee":     _svg('<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>', 22),
    "mail":      _svg('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'),
    "cle":       _svg('<path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0 3 3L22 7l-3-3m-3.5 3.5L19 4"/>'),
    "reglages":  _svg('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>'),
    "dossier":   _svg('<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2z"/>'),
    "document":  _svg('<path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>'),
    "profil":    _svg('<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>'),
    "plume":     _svg('<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.586 7.586"/><circle cx="11" cy="11" r="2"/>'),
    "envoyer":   _svg('<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>'),
    "graphique": _svg('<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/><path d="M2 20h20"/>'),
    "cible":     _svg('<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>'),
    "micro":     _svg('<path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/>'),
    "histo":     _svg('<path d="M3 3v5h5"/><path d="M3.05 13A9 9 0 1 0 6 5.3L3 8"/><path d="M12 7v5l4 2"/>'),
    "pj":        _svg('<path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/>', 14),
    "lettre":    _svg('<path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><path d="M10.4 12.6a2 2 0 0 1 3 3L8 21l-4 1 1-4 5.4-5.4z"/>'),
    "eclair":    _svg('<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>', 16),
    "cadenas":   _svg('<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>', 26),
}

def charger_statuts() -> dict:
    try:
        d = json.loads(STATUTS_F.read_text("utf-8")) if STATUTS_F.exists() else {}
    except Exception:
        return {}
    # migration des anciennes valeurs avec emoji
    anciens = {"⏳ En attente": "En attente", "💬 Répondu": "Répondu",
               "🎤 Entretien": "Entretien", "❌ Refus": "Refus"}
    return {k: anciens.get(v, v) for k, v in d.items()}

def sauver_statuts(d: dict):
    STATUTS_F.write_text(json.dumps(d, ensure_ascii=False, indent=2), "utf-8")

MODELES = ["claude-sonnet-4-6", "claude-haiku-4-5-20251001", "claude-opus-4-6"]
PRIX    = {
    "claude-sonnet-4-6":         {"in": 3.00, "out": 15.00},
    "claude-haiku-4-5-20251001": {"in": 1.00, "out":  5.00},
    "claude-opus-4-6":           {"in": 5.00, "out": 25.00},
}
GMAIL_SCOPES   = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/userinfo.email",
    "openid",
]
OAUTH_REDIRECT = "http://localhost:8501"

# ─── Styles de rédaction ───────────────────────────────────────────────────────
TONS = {
    "Professionnel sobre":  "courtois, précis, sans familiarité ni emphase inutile",
    "Chaleureux":           "humain et engageant, avec un enthousiasme mesuré et sincère",
    "Direct & percutant":   "phrases courtes, orienté impact et résultats, zéro remplissage",
}
LONGUEURS = {
    "Court (90–120 mots)":     "90 à 120 mots",
    "Standard (120–180 mots)": "120 à 180 mots",
}

# ═══════════════════════════════════════════════════════════════════════════════
# LOGIQUE
# ═══════════════════════════════════════════════════════════════════════════════
def charger_cfg() -> dict:
    try:
        return json.loads(CONFIG_F.read_text("utf-8")) if CONFIG_F.exists() else {}
    except Exception:
        return {}

def sauver_cfg(d: dict):
    CONFIG_F.write_text(json.dumps(d, ensure_ascii=False, indent=2), "utf-8")

def persister_cout(usage: dict, modele: str):
    """Ajoute le coût d'un appel au cumul persistant (pour le suivi du solde API)."""
    p = PRIX.get(modele, {"in": 3.0, "out": 15.0})
    cout = (usage.get("in", 0) * p["in"] + usage.get("out", 0) * p["out"]) / 1_000_000
    cfg = charger_cfg()
    cfg["cout_cumule"] = float(cfg.get("cout_cumule", 0.0)) + cout
    sauver_cfg(cfg)

def charger_profil() -> str:
    """Lit le profil depuis le fichier (survit aux changements de section)."""
    return PROFIL_F.read_text("utf-8") if PROFIL_F.exists() else ""

def profil_enregistre() -> bool:
    """Vrai uniquement si un profil réel (non gabarit) a été sauvegardé."""
    txt = charger_profil().strip()
    if not txt:
        return False
    if "Prénom Nom" in txt[:40] or "[ton métier]" in txt:
        return False
    return True

ALIAS = {
    "prenom":     ["prenom","prénom","first_name","firstname"],
    "nom":        ["nom","last_name","lastname"],
    "email":      ["email","mail","e-mail","courriel","adresse_mail"],
    "entreprise": ["entreprise","societe","société","company","boite"],
    "poste":      ["poste","fonction","role","titre","job"],
    "note":       ["note","remarque","contexte","accroche","pourquoi"],
}

def _champ(row: dict, key: str) -> str:
    lo = {k.lower().strip(): v for k, v in row.items() if k}
    for a in ALIAS.get(key, [key]):
        if a in lo and lo[a]:
            return lo[a].strip()
    return ""

def analyser_csv(data: bytes) -> tuple[list[dict], int, int]:
    """Parse le CSV (séparateur auto), dédoublonne par email et compte les
    lignes invalides. Retourne (contacts, nb_doublons, nb_invalides)."""
    txt = data.decode("utf-8-sig")
    premiere = next((l for l in txt.splitlines() if l.strip()), "")
    try:
        delim = csv.Sniffer().sniff(premiere, delimiters=",;\t").delimiter
    except Exception:
        delim = max([",", ";", "\t"], key=premiere.count)
    contacts, vus, doublons, invalides = [], set(), 0, 0
    for r in csv.DictReader(io.StringIO(txt), delimiter=delim):
        em = _champ(r, "email").lower()
        if "@" not in em:
            invalides += 1
            continue
        if em in vus:
            doublons += 1
            continue
        vus.add(em)
        contacts.append({k: _champ(r, k) for k in
                         ("prenom","nom","email","entreprise","poste","note")})
    return contacts, doublons, invalides

def deja_envoyes() -> set:
    if not ENVOYES_F.exists():
        return set()
    with open(ENVOYES_F, newline="", encoding="utf-8") as f:
        return {r.get("email","").strip().lower()
                for r in csv.DictReader(f) if r.get("email")}

def noter_envoi(c: dict, objet: str):
    nouveau = not ENVOYES_F.exists()
    with open(ENVOYES_F, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nouveau:
            w.writerow(["date","email","entreprise","objet"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M"), c["email"], c["entreprise"], objet])

def historique_envois() -> list[dict]:
    """Historique complet, dates parsées, du plus récent au plus ancien."""
    if not ENVOYES_F.exists():
        return []
    with open(ENVOYES_F, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        d = r.get("date", "")
        try:
            ts = time.mktime(time.strptime(d, "%Y-%m-%d %H:%M"))
        except Exception:
            ts = 0.0
        out.append({"date": d, "ts": ts,
                    "email": (r.get("email") or "").strip().lower(),
                    "entreprise": r.get("entreprise") or "",
                    "objet": r.get("objet") or ""})
    out.sort(key=lambda x: x["ts"], reverse=True)
    return out

SYSTEM_REDACTION = (
    "Tu es un expert en candidatures spontanées et en prospection écrite. "
    "Tu rédiges des mails courts, humains et ultra-personnalisés qui obtiennent des réponses. "
    "Tu n'inventes JAMAIS de faits : tout ce qui concerne le candidat vient exclusivement de son profil. "
    "Tu n'utilises jamais de tirets comme ponctuation. "
    "Tu réponds STRICTEMENT au format demandé, sans commentaire."
)

def _sans_tirets(texte: str) -> str:
    """Filet de sécurité : remplace les tirets de ponctuation (marqueur d'IA)
    par une ponctuation naturelle, sans toucher aux mots composés."""
    t = texte
    t = re.sub(r"\s+[—–]\s+", ", ", t)        # tiret cadratin/demi entre espaces
    t = re.sub(r"\s+-\s+", ", ", t)           # tiret simple entre espaces
    t = re.sub(r"([:,]) ?— ?", r"\1 ", t)
    t = t.replace("—", ", ").replace("–", ", ")
    t = re.sub(r", ,", ",", t)
    return t

def generer_mail(api_key: str, modele: str, profil: str, c: dict,
                 ton: str = "Professionnel sobre",
                 longueur: str = "Standard (120\u2013180 mots)",
                 consigne: str = "") -> tuple[str, str, dict]:
    lines = []
    if c["prenom"] or c["nom"]:
        lines.append(f"- Destinataire : {c['prenom']} {c['nom']}".strip())
    for k, label in [("poste","Poste"),("entreprise","Entreprise"),("note","Note perso")]:
        if c[k]:
            lines.append(f"- {label} : {c[k]}")
    bloc = "\n".join(lines) or "(pas d'informations supplémentaires)"

    extra = f"\nCONSIGNE SUPPLÉMENTAIRE DE L'UTILISATEUR (prioritaire) : {consigne.strip()}" if consigne.strip() else ""

    prompt = f"""Tu rédiges un mail de CANDIDATURE SPONTANÉE en français de la part du candidat.
Date du jour : {time.strftime("%d/%m/%Y")}.

PROFIL DU CANDIDAT (unique source de vérité — ne rien inventer au-delà) :
{profil}

DESTINATAIRE :
{bloc}

ANALYSE À FAIRE AVANT D'ÉCRIRE (ne pas l'inclure dans la réponse) :
1. Déduis le secteur de l'entreprise à partir de son nom et du poste du contact, UNIQUEMENT pour choisir le bon vocabulaire et les bons éléments du profil. Ne restitue pas cette analyse dans le mail.
2. Sélectionne dans le profil les 2 ou 3 éléments (compétences, réalisations, chiffres) LES PLUS pertinents pour CE destinataire précis, ignore le reste du profil.
3. Si une "Note perso" existe, intègre-la naturellement dans le mail (c'est un point de contexte, pas un compliment à faire).
4. Adapte le vocabulaire au poste du contact : un profil RH attend du potentiel, de l'intégration et du savoir-être ; un profil technique (CTO, lead, ingénieur) attend du concret : outils, architecture, impact mesurable.

CONSIGNES DE RÉDACTION :
- Ton : {TONS.get(ton, ton)}.
- Longueur du corps : {LONGUEURS.get(longueur, longueur)}.
- C'est une candidature spontanée : je me présente et je propose ma valeur. Structure : qui je suis et ce que je vise chez eux (1-2 phrases directes, le nom de l'entreprise apparaît naturellement) → ce que j'apporte, avec UNE réalisation concrète choisie pour ce destinataire (2-3 phrases) → ma disponibilité telle qu'indiquée dans le profil → appel à l'action doux (proposer un échange rapide) → signature du profil.
- NE JAMAIS ouvrir le mail en parlant de l'entreprise, en la décrivant ou en la complimentant : le destinataire connaît sa propre entreprise. Pas de "J'ai vu que [entreprise] fait X", pas de "Votre entreprise est leader de…".
- PONCTUATION : n'utilise JAMAIS de tirets (—, –, -) comme ponctuation, pour séparer des idées ou introduire une précision. Utilise des virgules, des points ou des deux-points. Le tiret n'est autorisé que dans les mots composés (ex : peut-être, savoir-faire) ou les noms propres.
- Mentionner UNE seule fois, naturellement, que mon CV est en pièce jointe.
- Si le prénom est connu, commencer par "Bonjour <prénom>," sinon "Bonjour,".
- INTERDITS : superlatifs creux ("passionné", "motivé" sans preuve), formules bateau ("Je me permets de vous contacter"), paraphraser tout le CV, toute mention d'IA.
- OBJET : 60 caractères max, spécifique et utile (métier + valeur), sans tiret, éviter le générique "Candidature spontanée" seul.{extra}

RÉPONDS STRICTEMENT dans ce format (rien d'autre) :
OBJET: <objet>
CORPS:
<corps complet du mail, signature comprise>"""

    client = anthropic.Anthropic(api_key=api_key)
    rep = client.messages.create(
        model=modele, max_tokens=1024,
        system=SYSTEM_REDACTION,
        messages=[{"role": "user", "content": prompt}],
    )
    txt   = "".join(b.text for b in rep.content if b.type == "text").strip()
    usage = {"in": rep.usage.input_tokens, "out": rep.usage.output_tokens}
    m = re.search(r"OBJET:\s*(.+?)\s*\n+CORPS:\s*(.+)", txt, re.S)
    if not m:
        objet = "Candidature spontanée" + (f" {c['entreprise']}" if c["entreprise"] else "")
        return objet, _sans_tirets(txt), usage
    return _sans_tirets(m.group(1).strip()), _sans_tirets(m.group(2).strip()), usage

def score_brouillon(ob: str, co: str, c: dict) -> tuple[int, list[str]]:
    """Score qualité local (sans IA) d'un brouillon, avec conseils d'amélioration."""
    pts, total, conseils = 0, 0, []
    mots = len(co.split())
    total += 25
    if 80 <= mots <= 210: pts += 25
    else: conseils.append(f"Vise 90 à 180 mots (actuellement {mots}).")
    total += 15
    if len(ob) <= 60 and ob.strip(): pts += 15
    else: conseils.append("Raccourcis l'objet (60 caractères max).")
    total += 15
    if c.get("entreprise") and c["entreprise"].lower() in co.lower(): pts += 15
    elif c.get("entreprise"): conseils.append("Mentionne l'entreprise dans le corps.")
    else: pts += 15
    total += 15
    if c.get("prenom") and c["prenom"].lower() in co.lower()[:80]: pts += 15
    elif c.get("prenom"): conseils.append(f"Salue {c['prenom']} par son prénom.")
    else: pts += 15
    total += 15
    interdits = ["je me permets", "passionné", "passionnée", "n'hésitez pas"]
    if not any(x in co.lower() for x in interdits): pts += 15
    else: conseils.append("Retire les formules convenues (je me permets, passionné, n'hésitez pas).")
    total += 15
    if "—" not in co and "–" not in co: pts += 15
    else: conseils.append("Des tirets de ponctuation subsistent.")
    return round(pts / total * 100), conseils

def generer_lettre_motivation(api_key: str, modele: str, profil: str,
                              entreprise: str, poste_vise: str = "",
                              contact: dict | None = None) -> tuple[str, dict]:
    """Lettre de motivation complète, prête à joindre ou coller."""
    ctx = f"\nPoste visé : {poste_vise}." if poste_vise.strip() else ""
    if contact and contact.get("note"):
        ctx += f"\nContexte connu : {contact['note']}"
    prompt = f"""Rédige une LETTRE DE MOTIVATION en français pour une candidature spontanée
chez "{entreprise}".{ctx}

PROFIL DU CANDIDAT (unique source de vérité, ne rien inventer sur lui) :
{profil}

CONSIGNES :
- 250 à 320 mots, 4 paragraphes : qui je suis et ce que je vise · ce que j'apporte
  (2 réalisations concrètes du profil) · pourquoi cette candidature a du sens ·
  disponibilité et appel à l'échange.
- NE PAS ouvrir en décrivant ou complimentant l'entreprise.
- PONCTUATION : aucun tiret (—, –, -) comme ponctuation. Virgules, points, deux-points.
- Pas de superlatifs creux, pas de "Je me permets", pas de mention d'IA.
- Terminer par une formule de politesse sobre et la signature du profil.
- Commencer par "Madame, Monsieur," sauf si un destinataire précis est connu.

RÉPONDS UNIQUEMENT avec le texte de la lettre, rien d'autre."""
    client = anthropic.Anthropic(api_key=api_key)
    rep = client.messages.create(
        model=modele, max_tokens=1200,
        system="Tu es un expert des candidatures en France. Tu écris sobre, précis et humain. Tu n'utilises jamais de tirets comme ponctuation.",
        messages=[{"role": "user", "content": prompt}],
    )
    txt   = "".join(b.text for b in rep.content if b.type == "text").strip()
    usage = {"in": rep.usage.input_tokens, "out": rep.usage.output_tokens}
    return _sans_tirets(txt), usage

# ═══════════════════════════════════════════════════════════════════════════════
# OSINT — Recherche de contacts professionnels publics
# ═══════════════════════════════════════════════════════════════════════════════
import urllib.parse as _urlparse
import urllib.request as _urlreq

def _email_valide(e: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", e or ""))

def osint_hunter(cle: str, domaine: str, poste: str = "",
                 region: str = "", limite: int = 50) -> tuple[list[dict], str]:
    """Recherche les emails publics d'un domaine via l'API Hunter.io (Domain Search).
    Retourne (contacts, erreur). Les emails sont réels et fournis avec un score."""
    domaine = (domaine or "").strip().lower()
    # extraire un domaine propre si l'utilisateur a tapé une URL ou un nom
    m = re.search(r"([a-z0-9\-]+\.[a-z0-9\.\-]+)", domaine)
    if m:
        domaine = m.group(1)
    if not domaine or "." not in domaine:
        return [], "Indique un domaine valide (ex : entreprise.com) pour Hunter.io."
    params = {"domain": domaine, "api_key": cle, "limit": str(min(limite, 100))}
    if poste.strip():
        # Hunter filtre par département (executive, hr, it, sales…) ou seniority
        params["department"] = _hunter_departement(poste)
    url = "https://api.hunter.io/v2/domain-search?" + _urlparse.urlencode(params)
    try:
        with _urlreq.urlopen(url, timeout=20) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        msg = str(e)
        if "401" in msg:
            return [], "Clé Hunter.io invalide ou expirée."
        if "429" in msg:
            return [], "Quota Hunter.io atteint pour ce mois."
        return [], f"Hunter.io injoignable : {msg}"
    out = []
    org = (data.get("data", {}) or {}).get("organization", "") or domaine
    for it in (data.get("data", {}) or {}).get("emails", []):
        email = (it.get("value") or "").strip().lower()
        if not _email_valide(email):
            continue
        out.append({
            "email": email,
            "prenom": it.get("first_name") or "",
            "nom": it.get("last_name") or "",
            "poste": it.get("position") or "",
            "entreprise": org,
            "source": "Hunter.io",
            "confiance": f"{it.get('confidence', '')}%" if it.get("confidence") is not None else "",
        })
    # filtre région optionnel (Hunter ne filtre pas par région : on filtre localement sur le poste/texte)
    if region.strip():
        rg = region.strip().lower()
        gardes = [c for c in out if rg in (c["poste"] + " " + c["entreprise"]).lower()]
        out = gardes or out      # si le filtre vide tout, on garde la liste complète
    return out, ""

def _hunter_departement(poste: str) -> str:
    p = poste.lower()
    table = {
        "rh": "hr", "ressources humaines": "hr", "recrut": "hr", "talent": "hr",
        "it": "it", "informatique": "it", "cyber": "it", "sécurité": "it", "secu": "it",
        "dev": "it", "ingénieur": "it", "réseau": "it",
        "commercial": "sales", "vente": "sales", "sales": "sales",
        "direction": "executive", "ceo": "executive", "cto": "executive", "dsi": "executive",
        "marketing": "marketing", "communication": "communication", "finance": "finance",
    }
    for k, v in table.items():
        if k in p:
            return v
    return ""

def osint_claude_web(api_key: str, modele: str, entreprise: str = "",
                     domaine: str = "", region: str = "", poste: str = "",
                     limite: int = 25) -> tuple[list[dict], dict, str]:
    """Recherche des contacts publics via Claude avec l'outil de recherche web.
    Retourne (contacts, usage, erreur). Les résultats sont des PISTES à vérifier."""
    criteres = []
    if entreprise.strip(): criteres.append(f"entreprise : {entreprise.strip()}")
    if domaine.strip():    criteres.append(f"domaine email : {domaine.strip()}")
    if region.strip():     criteres.append(f"région / localisation : {region.strip()}")
    if poste.strip():      criteres.append(f"secteur ou poste visé : {poste.strip()}")
    if not criteres:
        return [], {}, "Renseigne au moins un critère de recherche."
    crit_txt = "\n".join(f"- {c}" for c in criteres)
    prompt = f"""Tu es un assistant de recherche OSINT professionnel et éthique. À l'aide de
la recherche web, trouve des adresses email PROFESSIONNELLES PUBLIQUES correspondant à ces critères :
{crit_txt}

RÈGLES STRICTES :
- N'utilise QUE des emails réellement trouvés sur des pages web publiques (sites entreprise,
  pages contact, annuaires pro, communiqués, pages équipe). Cite mentalement la source.
- N'INVENTE JAMAIS d'adresse. Si tu déduis un format (prenom.nom@), ne l'inclus PAS.
- Uniquement des emails professionnels nominatifs ou de service (contact@, rh@), jamais d'emails personnels privés.
- Maximum {limite} résultats, les plus pertinents.

RÉPONDS UNIQUEMENT avec un tableau JSON (aucun texte autour), chaque entrée ayant ces clés :
"email", "prenom", "nom", "poste", "entreprise". Mets "" si une info manque.
Exemple : [{{"email":"contact@acme.fr","prenom":"","nom":"","poste":"Service RH","entreprise":"ACME"}}]"""
    client = anthropic.Anthropic(api_key=api_key)
    try:
        rep = client.messages.create(
            model=modele, max_tokens=2000,
            system="Tu es un outil OSINT rigoureux. Tu ne fournis que des emails publics réels, jamais inventés. Tu réponds en JSON strict.",
            messages=[{"role": "user", "content": prompt}],
            tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 6}],
        )
    except Exception as e:
        return [], {}, f"Recherche web indisponible : {e}"
    txt = "".join(b.text for b in rep.content if getattr(b, "type", "") == "text").strip()
    usage = {"in": rep.usage.input_tokens, "out": rep.usage.output_tokens}
    m = re.search(r"\[.*\]", txt, re.S)
    if not m:
        return [], usage, "Aucun contact exploitable trouvé. Élargis ou précise les critères."
    try:
        brut = json.loads(m.group(0))
    except Exception:
        return [], usage, "Réponse illisible. Réessaie ou change de critères."
    out, vus = [], set()
    for it in brut:
        email = (it.get("email") or "").strip().lower()
        if not _email_valide(email) or email in vus:
            continue
        vus.add(email)
        out.append({
            "email": email,
            "prenom": it.get("prenom") or "",
            "nom": it.get("nom") or "",
            "poste": it.get("poste") or "",
            "entreprise": it.get("entreprise") or entreprise.strip(),
            "source": "Recherche web",
            "confiance": "à vérifier",
        })
    return out[:limite], usage, ""

def osint_vers_csv(contacts: list[dict]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["prenom", "nom", "email", "entreprise", "poste", "source", "confiance"])
    for c in contacts:
        w.writerow([c.get("prenom",""), c.get("nom",""), c.get("email",""),
                    c.get("entreprise",""), c.get("poste",""),
                    c.get("source",""), c.get("confiance","")])
    return buf.getvalue().encode("utf-8-sig")

def generer_fiche_entretien(api_key: str, modele: str, profil: str,
                            entreprise: str, contact: dict | None = None) -> tuple[str, dict]:
    """Fiche de préparation d'entretien : pitch, questions probables, questions à poser."""
    ctx = ""
    if contact:
        qui = " ".join(x for x in (contact.get("prenom",""), contact.get("nom","")) if x).strip()
        if qui or contact.get("poste"):
            ctx = f"\nContact connu dans l'entreprise : {qui or '?'} ({contact.get('poste') or 'poste inconnu'})."
        if contact.get("note"):
            ctx += f"\nNote personnelle sur ce contact : {contact['note']}"

    prompt = f"""Tu es un coach en entretien d'embauche. Prépare une fiche de préparation
concise et actionnable pour un entretien chez "{entreprise}".{ctx}

PROFIL DU CANDIDAT (unique source de vérité, ne rien inventer sur lui) :
{profil}

Déduis le secteur probable de l'entreprise à partir de son nom pour contextualiser,
en restant prudent (formule les hypothèses comme telles).

RÉPONDS en Markdown avec EXACTEMENT ces sections :
## 🎯 Pitch de 30 secondes
(à la première personne, prêt à réciter, adapté à cette entreprise)
## ❓ 5 questions probables
(pour chacune : la question en gras, puis une ligne "Ce qu'ils évaluent :" et une ligne "Angle de réponse :" basée sur le profil)
## 🙋 3 questions intelligentes à leur poser
## 💪 Points du profil à marteler
(3 puces max, les plus différenciants pour cette entreprise)"""

    client = anthropic.Anthropic(api_key=api_key)
    rep = client.messages.create(
        model=modele, max_tokens=1500,
        system="Tu es un coach carrière senior, concret et direct. Tu n'inventes aucun fait sur le candidat.",
        messages=[{"role": "user", "content": prompt}],
    )
    txt   = "".join(b.text for b in rep.content if b.type == "text").strip()
    usage = {"in": rep.usage.input_tokens, "out": rep.usage.output_tokens}
    return txt, usage


def envoyer_smtp(gmail: str, mdp: str, nom: str, c: dict, objet: str,
                 corps: str, cv_bytes, cv_nom: str):
    msg = EmailMessage()
    msg["From"]    = f"{nom} <{gmail}>" if nom else gmail
    msg["To"]      = c["email"]
    msg["Subject"] = objet
    msg.set_content(corps)
    if cv_bytes:
        msg.add_attachment(cv_bytes, maintype="application",
                           subtype="octet-stream", filename=cv_nom)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(gmail, mdp)
        s.send_message(msg)

# ─── Gmail OAuth2 ──────────────────────────────────────────────────────────────
def _make_flow(cid: str, csec: str):
    return Flow.from_client_config(
        {"web": {"client_id": cid, "client_secret": csec,
                 "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                 "token_uri": "https://oauth2.googleapis.com/token",
                 "redirect_uris": [OAUTH_REDIRECT]}},
        scopes=GMAIL_SCOPES,
        redirect_uri=OAUTH_REDIRECT,
        autogenerate_code_verifier=False,  # PKCE désactivé : client web confidentiel
    )

def gmail_auth_url(cid: str, csec: str) -> str:
    url, _ = _make_flow(cid, csec).authorization_url(
        prompt="consent", access_type="offline")
    return url

def gmail_exchange_code(cid: str, csec: str, code: str) -> dict:
    flow = _make_flow(cid, csec)
    flow.fetch_token(code=code)
    c = flow.credentials
    return {
        "token": c.token, "refresh_token": c.refresh_token,
        "token_uri": c.token_uri, "client_id": c.client_id,
        "client_secret": c.client_secret, "scopes": list(c.scopes or []),
    }

def gmail_get_user_email(token_info: dict) -> str:
    creds = Credentials(**{k: token_info[k] for k in
                           ["token","refresh_token","token_uri","client_id","client_secret"]})
    # Gmail API users.getProfile — ne nécessite aucune API supplémentaire
    svc = gbuild("gmail", "v1", credentials=creds)
    return svc.users().getProfile(userId="me").execute().get("emailAddress", "")

def envoyer_gmail_api(token_info: dict, nom: str, c: dict, objet: str,
                      corps: str, cv_bytes, cv_nom: str):
    creds = Credentials(**{k: token_info[k] for k in
                           ["token","refresh_token","token_uri","client_id","client_secret"]})
    if creds.expired and creds.refresh_token:
        creds.refresh(GRequest())
        token_info["token"] = creds.token
    msg = EmailMessage()
    sender = token_info.get("email", "")
    msg["From"]    = f"{nom} <{sender}>" if nom else sender
    msg["To"]      = c["email"]
    msg["Subject"] = objet
    msg.set_content(corps)
    if cv_bytes:
        msg.add_attachment(cv_bytes, maintype="application",
                           subtype="octet-stream", filename=cv_nom)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    gbuild("gmail", "v1", credentials=creds).users().messages().send(
        userId="me", body={"raw": raw}).execute()

def revoquer_token_google(token_info: dict):
    """Révoque le token OAuth côté Google (best-effort, ne plante jamais)."""
    try:
        import urllib.request, urllib.parse
        tok = (token_info or {}).get("refresh_token") or (token_info or {}).get("token")
        if not tok:
            return
        data = urllib.parse.urlencode({"token": tok}).encode()
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/revoke", data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"})
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass  # déconnexion locale garantie même si la révocation échoue

def reinitialiser_tout():
    """Déconnecte Gmail + supprime la clé API et remet la chronologie à zéro.
    On conserve : Client ID/Secret Google, nom, modèle, délai (confort)."""
    cfg = charger_cfg()
    # 1) révoquer le token Google côté serveur (best-effort)
    if cfg.get("gmail_token"):
        revoquer_token_google(cfg["gmail_token"])
    # 2) ne garder que les préférences neutres
    a_garder = ("nom", "modele", "delai", "google_client_id", "google_client_secret")
    sauver_cfg({k: cfg[k] for k in a_garder if k in cfg})
    # 3) vider l'état de session (données + widgets liés aux identifiants)
    a_vider = [
        "contacts", "brouillons", "cv_bytes", "cv_nom", "csv_hash", "cv_hash",
        "relance_brouillons", "tok_in", "tok_out",
        "api_key_inp", "smtp_gmail", "smtp_mdp", "up_csv", "up_cv",
        "_sec", "_p_cfg", "_p_data", "_p_draft", "_celebrate",
        "profil_valide", "sec2_valide", "brouillons_valides", "relances_valides", "_prev_sec",
    ]
    for k in a_vider:
        st.session_state.pop(k, None)
    st.session_state["_sec"] = "dashboard"

def reset_usine():
    """Réinitialisation totale : supprime TOUS les fichiers de données locaux et
    vide la session. L'application redevient vierge, comme au premier lancement."""
    cfg = charger_cfg()
    # Révoquer le token Google côté serveur si présent (best-effort)
    if cfg.get("gmail_token"):
        try:
            revoquer_token_google(cfg["gmail_token"])
        except Exception:
            pass
    # Supprimer tous les fichiers de données connus
    for fichier in (CONFIG_F, ENVOYES_F, PROFIL_F, STATUTS_F, PROFIL_JSON_F,
                    PHOTO_F, PHOTO_META_F, CV_PROFIL_F, CONTACTS_DB_F,
                    ENTRETIENS_F, RELANCES_F):
        try:
            fichier.unlink(missing_ok=True)
        except Exception:
            pass
    # Vider entièrement la session
    for k in list(st.session_state.keys()):
        st.session_state.pop(k, None)
    st.session_state["_sec"] = "configuration"

def send_mail(cfg: dict, nom: str, c: dict, objet: str, corps: str, cv_bytes, cv_nom: str):
    if cfg.get("gmail_connected") and cfg.get("gmail_token") and GOOGLE_OK:
        envoyer_gmail_api(cfg["gmail_token"], nom, c, objet, corps, cv_bytes, cv_nom)
    else:
        raise ValueError("Gmail n'est pas connecté. Va dans Configuration et connecte-toi avec Google.")

# ─── Validation ────────────────────────────────────────────────────────────────
def valider_cle_anthropic(api_key: str) -> tuple[bool, str]:
    try:
        client = anthropic.Anthropic(api_key=api_key)
        client.messages.create(
            model="claude-haiku-4-5-20251001", max_tokens=1,
            messages=[{"role": "user", "content": "test"}],
        )
        return True, "Clé valide"
    except anthropic.AuthenticationError:
        return False, "Clé invalide. Vérifie sur console.anthropic.com"
    except anthropic.RateLimitError:
        return True, "Clé valide (limite de débit atteinte)"
    except Exception as e:
        return False, f"Erreur réseau : {e}"

def valider_smtp(gmail: str, mdp: str) -> tuple[bool, str]:
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as s:
            s.login(gmail, mdp)
        return True, f"Connexion OK"
    except smtplib.SMTPAuthenticationError:
        return False, "Identifiants incorrects. Utilise un mot de passe d'application Google"
    except Exception as e:
        return False, f"Erreur : {e}"


# ─── Données locales v3 : profil, photo, CV, base, relances ────────────────────
def _json_lire(path: Path, default):
    try:
        return json.loads(path.read_text("utf-8")) if path.exists() else default
    except Exception:
        return default


def _json_ecrire(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")


def charger_profil_details() -> dict:
    d = _json_lire(PROFIL_JSON_F, {})
    if not d and PROFIL_F.exists():
        nom_cfg = charger_cfg().get("nom", "")
        parts = nom_cfg.split()
        d = {
            "prenom": parts[0] if parts else "",
            "nom": " ".join(parts[1:]) if len(parts) > 1 else "",
            "email": charger_cfg().get("gmail_email") or charger_cfg().get("gmail", ""),
            "telephone": "",
            "mobilite": "",
            "linkedin": "",
            "description": charger_profil(),
            "cv_nom": "",
        }
    return d


def sauver_profil_details(d: dict):
    _json_ecrire(PROFIL_JSON_F, d)


def profil_texte_depuis_details(d: dict) -> str:
    nom = " ".join(x for x in [d.get("prenom", "").strip(), d.get("nom", "").strip()] if x)
    lignes = [
        f"Nom du candidat : {nom}".strip(),
        f"Email : {d.get('email','').strip()}",
        f"Téléphone : {d.get('telephone','').strip()}",
        f"Mobilité : {d.get('mobilite','').strip()}",
        f"LinkedIn : {d.get('linkedin','').strip()}",
        "",
        "Description du profil :",
        d.get("description", "").strip(),
        "",
        f"Signature : {nom} · {d.get('telephone','').strip()} · {d.get('email','').strip()} · {d.get('linkedin','').strip()}",
    ]
    return "\n".join(l for l in lignes if l is not None).strip()


def cv_profil_charge() -> tuple[bytes | None, str]:
    d = charger_profil_details()
    if CV_PROFIL_F.exists():
        try:
            return CV_PROFIL_F.read_bytes(), d.get("cv_nom", "CV.pdf") or "CV.pdf"
        except Exception:
            return None, ""
    return None, ""


def profil_complet() -> tuple[bool, list[str]]:
    d = charger_profil_details()
    champs = {
        "prenom": "prénom",
        "nom": "nom",
        "telephone": "numéro de téléphone",
        "email": "adresse mail",
        "mobilite": "mobilité",
        "linkedin": "compte LinkedIn",
        "description": "description du profil",
    }
    manques = [label for key, label in champs.items() if not d.get(key, "").strip()]
    cv_bytes, _ = cv_profil_charge()
    if not cv_bytes:
        manques.append("CV")
    if not profil_enregistre():
        manques.append("profil sauvegardé")
    return len(manques) == 0, manques


def photo_data_uri() -> str:
    if not PHOTO_F.exists():
        initials = "CD"
        d = charger_profil_details()
        if d.get("prenom") or d.get("nom"):
            initials = (d.get("prenom", "")[:1] + d.get("nom", "")[:1]).upper() or "CD"
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160">
        <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#4A8FFF"/><stop offset="1" stop-color="#00CFFF"/></linearGradient></defs>
        <rect width="160" height="160" rx="80" fill="url(#g)"/><text x="80" y="91" text-anchor="middle" font-family="Inter,Arial" font-size="48" font-weight="800" fill="white">{html_mod.escape(initials)}</text></svg>"""
        return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()
    try:
        raw = PHOTO_F.read_bytes()
        meta = _json_lire(PHOTO_META_F, {})
        mime = meta.get("mime", "")
        if not mime:
            mime = "image/jpeg" if raw.startswith(b"\xff\xd8") else ("image/webp" if raw.startswith(b"RIFF") else "image/png")
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    except Exception:
        PHOTO_F.unlink(missing_ok=True)
        PHOTO_META_F.unlink(missing_ok=True)
        return photo_data_uri()


def upsert_contacts_base(contacts: list[dict], source: str = "CSV"):
    if not contacts:
        return
    existants = {}
    if CONTACTS_DB_F.exists():
        with open(CONTACTS_DB_F, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("email"):
                    existants[r["email"].strip().lower()] = r
    now = time.strftime("%Y-%m-%d %H:%M")
    for c in contacts:
        email = c.get("email", "").strip().lower()
        if not email:
            continue
        ancien = existants.get(email, {})
        existants[email] = {
            "email": email,
            "entreprise": c.get("entreprise") or ancien.get("entreprise", ""),
            "prenom": c.get("prenom") or ancien.get("prenom", ""),
            "nom": c.get("nom") or ancien.get("nom", ""),
            "poste": c.get("poste") or ancien.get("poste", ""),
            "note": c.get("note") or ancien.get("note", ""),
            "source": source,
            "dernier_import": now,
        }
    champs = ["email", "entreprise", "prenom", "nom", "poste", "note", "source", "dernier_import"]
    with open(CONTACTS_DB_F, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(sorted(existants.values(), key=lambda r: (r.get("entreprise","").lower(), r.get("email",""))))


def charger_contacts_base() -> list[dict]:
    if not CONTACTS_DB_F.exists():
        return []
    with open(CONTACTS_DB_F, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def contact_depuis_historique(h: dict) -> dict:
    db = {r.get("email", "").strip().lower(): r for r in charger_contacts_base()}
    r = db.get(h.get("email", ""), {})
    return {
        "prenom": r.get("prenom", ""),
        "nom": r.get("nom", ""),
        "email": h.get("email", ""),
        "entreprise": h.get("entreprise") or r.get("entreprise", ""),
        "poste": r.get("poste", ""),
        "note": r.get("note", ""),
    }


def noter_relance(c: dict, objet: str):
    nouveau = not RELANCES_F.exists()
    with open(RELANCES_F, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nouveau:
            w.writerow(["date", "email", "entreprise", "objet"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M"), c["email"], c.get("entreprise", ""), objet])


def charger_entretien_records() -> list[dict]:
    if not ENTRETIENS_F.exists():
        return []
    with open(ENTRETIENS_F, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ajouter_entretien(entreprise: str, email: str, poste: str):
    nouveau = not ENTRETIENS_F.exists()
    with open(ENTRETIENS_F, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nouveau:
            w.writerow(["date", "entreprise", "email", "poste"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M"), entreprise, email.strip().lower(), poste])
    statuts = charger_statuts()
    if email.strip():
        statuts[email.strip().lower()] = "Entretien"
        sauver_statuts(statuts)


def generer_relance(api_key: str, modele: str, profil: str, c: dict,
                    objet_initial: str, jours: int,
                    ton: str = "Professionnel sobre",
                    consigne: str = "") -> tuple[str, str, dict]:
    extra = f"\nCONSIGNE SUPPLÉMENTAIRE : {consigne.strip()}" if consigne.strip() else ""
    prompt = f"""Tu rédiges un mail de RELANCE courte en français après une candidature spontanée restée sans réponse.
Date du jour : {time.strftime("%d/%m/%Y")}.

PROFIL DU CANDIDAT, unique source de vérité :
{profil}

DESTINATAIRE :
- Email : {c.get('email','')}
- Prénom : {c.get('prenom','')}
- Nom : {c.get('nom','')}
- Entreprise : {c.get('entreprise','')}
- Poste : {c.get('poste','')}
- Objet du premier mail : {objet_initial}
- Délai sans retour : {jours} jours

CONSIGNES :
- Ton : {TONS.get(ton, ton)}.
- 60 à 95 mots maximum.
- Rester professionnel, simple et non insistant.
- Ne pas culpabiliser le destinataire.
- Ne pas inventer de faits sur l'entreprise.
- Mentionner que je reste disponible pour échanger.
- Ne pas utiliser de tirets comme ponctuation.
- Si le prénom est connu, commencer par "Bonjour <prénom>," sinon "Bonjour,".{extra}

RÉPONDS STRICTEMENT dans ce format :
OBJET: <objet>
CORPS:
<corps complet du mail, signature comprise>"""
    client = anthropic.Anthropic(api_key=api_key)
    rep = client.messages.create(
        model=modele, max_tokens=700,
        system=SYSTEM_REDACTION,
        messages=[{"role": "user", "content": prompt}],
    )
    txt = "".join(b.text for b in rep.content if b.type == "text").strip()
    usage = {"in": rep.usage.input_tokens, "out": rep.usage.output_tokens}
    m = re.search(r"OBJET:\s*(.+?)\s*\n+CORPS:\s*(.+)", txt, re.S)
    if not m:
        return "Relance candidature", _sans_tirets(txt), usage
    return _sans_tirets(m.group(1).strip()), _sans_tirets(m.group(2).strip()), usage


def scanner_reponses_gmail(cfg: dict, hist: list[dict]) -> dict:
    if not (GOOGLE_OK and cfg.get("gmail_connected") and cfg.get("gmail_token")):
        return {"ok": False, "msg": "Scan Gmail indisponible : connecte Gmail avec Google OAuth.", "maj": 0}
    token_info = cfg.get("gmail_token") or {}
    scopes = set(token_info.get("scopes") or [])
    if "https://www.googleapis.com/auth/gmail.readonly" not in scopes:
        return {"ok": False, "msg": "Reconnecte Gmail pour autoriser le scan des réponses.", "maj": 0}
    try:
        creds = Credentials(**{k: token_info[k] for k in
                               ["token", "refresh_token", "token_uri", "client_id", "client_secret"]})
        if creds.expired and creds.refresh_token:
            creds.refresh(GRequest())
            token_info["token"] = creds.token
            cfg["gmail_token"] = token_info
            sauver_cfg(cfg)
        svc = gbuild("gmail", "v1", credentials=creds)
        moi = (cfg.get("gmail_email") or token_info.get("email") or "").strip().lower()

        def header_value(message: dict, name: str) -> str:
            for h in message.get("payload", {}).get("headers", []):
                if h.get("name", "").lower() == name.lower():
                    return h.get("value", "")
            return ""

        def from_is_me(message: dict) -> bool:
            from_header = header_value(message, "From").lower()
            return bool(moi and moi in from_header)

        def message_is_external_reply(message: dict, sent_ms: int) -> bool:
            try:
                msg_ms = int(message.get("internalDate", "0"))
            except Exception:
                msg_ms = 0
            labels = set(message.get("labelIds") or [])
            if msg_ms <= sent_ms + 60_000:
                return False
            if "SENT" in labels:
                return False
            if from_is_me(message):
                return False
            return True

        def has_reply_in_thread(thread_id: str, sent_ms: int) -> bool:
            try:
                thread = svc.users().threads().get(
                    userId="me", id=thread_id, format="metadata",
                    metadataHeaders=["From", "To", "Date", "Subject"],
                ).execute()
                return any(message_is_external_reply(message, sent_ms)
                           for message in thread.get("messages", []))
            except Exception:
                return False

        def list_message_ids(query: str, limit: int = 5) -> list[dict]:
            try:
                return svc.users().messages().list(
                    userId="me", q=query, maxResults=limit,
                    includeSpamTrash=True,
                ).execute().get("messages", [])
            except Exception:
                return []

        def email_has_reply(email: str, h: dict) -> bool:
            sent_ts = float(h.get("ts") or 0)
            sent_ms = int(sent_ts * 1000)
            after = time.strftime("%Y/%m/%d", time.localtime(max(sent_ts - 86400, 1)))

            # 1) Chemin fiable : retrouver le mail envoyé, puis inspecter son fil.
            sent_queries = [
                f'in:sent to:{email} after:{after}',
                f'to:{email} after:{after}',
            ]
            for query in sent_queries:
                for msg_ref in list_message_ids(query, limit=10):
                    thread_id = msg_ref.get("threadId")
                    if thread_id and has_reply_in_thread(thread_id, sent_ms):
                        return True

            # 2) Chemin direct : réponse venant de la même adresse.
            for msg_ref in list_message_ids(f'from:{email} after:{after}', limit=5):
                try:
                    msg = svc.users().messages().get(
                        userId="me", id=msg_ref["id"], format="metadata",
                        metadataHeaders=["From", "To", "Date", "Subject"],
                    ).execute()
                    if message_is_external_reply(msg, sent_ms):
                        return True
                except Exception:
                    continue

            # 3) Chemin large : utile quand une boîte RH répond depuis une autre adresse
            # dans le même fil ou en citant l'adresse initiale.
            for msg_ref in list_message_ids(f'{email} after:{after}', limit=10):
                try:
                    msg = svc.users().messages().get(
                        userId="me", id=msg_ref["id"], format="metadata",
                        metadataHeaders=["From", "To", "Date", "Subject"],
                    ).execute()
                    if message_is_external_reply(msg, sent_ms):
                        return True
                except Exception:
                    continue
            return False

        statuts = charger_statuts()
        maj = 0
        derniers = {}
        for h in hist:
            if h["email"] and h["email"] not in derniers:
                derniers[h["email"]] = h
        for email, h in derniers.items():
            if statuts.get(email) in ("Entretien", "Refus"):
                continue
            nouveau = "Répondu" if email_has_reply(email, h) else "En attente"
            if statuts.get(email, "En attente") != nouveau:
                statuts[email] = nouveau
                maj += 1
        sauver_statuts(statuts)
        return {"ok": True, "msg": f"Scan terminé : {maj} statut(s) mis à jour.", "maj": maj}
    except Exception as e:
        return {"ok": False, "msg": f"Scan Gmail impossible : {e}", "maj": 0}

# ═══════════════════════════════════════════════════════════════════════════════
# STYLE
# ═══════════════════════════════════════════════════════════════════════════════
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
  --bg:       #030609;
  --surface:  #060B14;
  --card:     #080E1A;
  --card-2:   #0B121E;
  --raised:   #0E1828;
  --bd:       #0F1C2E;
  --bd-2:     #172638;
  --bd-3:     #213248;
  --acc:      #4A8FFF;
  --acc-2:    #00CFFF;
  --acc2:     #00CFFF;   /* alias utilisé par les composants tableau de bord */
  --acc-glow: rgba(74,143,255,.13);
  --acc-ring: rgba(74,143,255,.22);
  --ok:       #1FD47A;
  --ok-dim:   rgba(31,212,122,.09);
  --ok-bd:    rgba(31,212,122,.22);
  --warn:     #F5A623;
  --warn-dim: rgba(245,166,35,.09);
  --err:      #F25757;
  --err-dim:  rgba(242,87,87,.09);
  --err-bd:   rgba(242,87,87,.22);
  --tx:   #E8F0FF;
  --tx-2: #7A96BE;
  --tx-3: #324060;
  --r-sm: 6px; --r: 10px; --r-lg: 14px; --r-xl: 20px;
  --t: .15s cubic-bezier(.4,0,.2,1);
}
*, *::before, *::after { box-sizing: border-box; }
html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
  font-family: 'Inter', system-ui, sans-serif !important;
  background: var(--bg) !important; color: var(--tx) !important;
}
[data-testid="stAppViewContainer"]::before {
  content: ''; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background-image: radial-gradient(circle, rgba(74,143,255,.05) 1px, transparent 1px);
  background-size: 30px 30px;
}
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--bd-3); border-radius: 9px; }
::-webkit-scrollbar-thumb:hover { background: var(--acc); }
/* Header : on NE le masque pas en entier (le bouton de réouverture de la barre
   latérale vit dans la toolbar). On le rend transparent + non bloquant, et on
   garde la toolbar + son bouton cliquables. La toolbar est déjà "minimal" via
   config.toml (pas de menu ni bouton Deploy), donc rien d'autre n'apparaît. */
[data-testid="stHeader"] { background: transparent !important; pointer-events: none !important; }
[data-testid="stDecoration"],
footer { display: none !important; }
[data-testid="stToolbar"] { pointer-events: auto !important; }
[data-testid="stExpandSidebarButton"] {
  display: flex !important; visibility: visible !important; opacity: 1 !important; pointer-events: auto !important;
}
[data-testid="stMainBlockContainer"] {
  padding: 1.75rem 2.25rem 5rem !important; max-width: 1120px !important;
}
[data-testid="stSidebar"] {
  background: var(--surface) !important; border-right: 1px solid var(--bd) !important;
}
[data-testid="stSidebarContent"] { padding: 0 1.1rem 2.5rem !important; }

label,
.stSelectbox label, .stTextInput label, .stTextArea label,
.stSlider label, .stFileUploader label, .stNumberInput label {
  font-family: 'Inter', sans-serif !important; font-size: .70rem !important;
  font-weight: 700 !important; color: var(--tx-3) !important;
  text-transform: uppercase !important; letter-spacing: .10em !important;
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
  background: var(--card-2) !important; border: 1px solid var(--bd-2) !important;
  border-radius: var(--r) !important; color: var(--tx) !important;
  font-family: 'Inter', sans-serif !important; font-size: .87rem !important;
  transition: border-color var(--t), box-shadow var(--t) !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
  border-color: var(--acc) !important; box-shadow: 0 0 0 3px var(--acc-ring) !important; outline: none !important;
}
[data-baseweb="select"] > div:first-child {
  background: var(--card-2) !important; border: 1px solid var(--bd-2) !important;
  border-radius: var(--r) !important; color: var(--tx) !important;
  font-family: 'Inter', sans-serif !important; transition: border-color var(--t) !important;
}
[data-baseweb="popover"] [data-baseweb="menu"] {
  background: var(--raised) !important; border: 1px solid var(--bd-2) !important;
  border-radius: var(--r-lg) !important; box-shadow: 0 8px 40px rgba(0,0,0,.7) !important;
}
[data-baseweb="option"]:hover { background: var(--acc-glow) !important; }
[data-baseweb="slider"] [role="slider"] {
  background: var(--acc) !important; border-color: var(--acc) !important;
  box-shadow: 0 0 10px rgba(74,143,255,.4) !important;
}

/* ── Buttons ─────────────────────────────────────────────────────────────────── */
.stButton > button {
  font-family: 'Inter', sans-serif !important; font-weight: 600 !important;
  font-size: .83rem !important; letter-spacing: .015em !important;
  border-radius: var(--r) !important; border: 1px solid var(--bd-2) !important;
  background: var(--card-2) !important; color: var(--tx-2) !important;
  transition: all var(--t) !important; padding: .46rem 1.05rem !important;
}
.stButton > button:hover {
  border-color: var(--acc) !important; color: var(--tx) !important;
  background: var(--acc-glow) !important; transform: translateY(-1px) !important;
  box-shadow: 0 4px 20px rgba(74,143,255,.20) !important;
}
.stButton > button:focus-visible { outline: 2px solid var(--acc) !important; outline-offset: 2px !important; }
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #1E5CE8 0%, #4A8FFF 55%, #00CFFF 100%) !important;
  border: none !important; color: #fff !important;
  box-shadow: 0 2px 22px rgba(74,143,255,.32) !important;
}
.stButton > button[kind="primary"]:hover {
  transform: translateY(-2px) !important; box-shadow: 0 6px 34px rgba(74,143,255,.48) !important;
  filter: brightness(1.08) !important;
}
/* Link button */
[data-testid="stLinkButton"] a {
  font-family: 'Inter', sans-serif !important; font-weight: 600 !important;
  font-size: .83rem !important; border-radius: var(--r) !important;
  background: linear-gradient(135deg, #1E5CE8 0%, #4A8FFF 55%, #00CFFF 100%) !important;
  border: none !important; color: #fff !important; text-decoration: none !important;
  box-shadow: 0 2px 22px rgba(74,143,255,.32) !important;
  transition: all var(--t) !important; padding: .5rem 1.1rem !important;
  display: inline-flex !important; align-items: center !important; gap: 7px !important;
}
[data-testid="stLinkButton"] a:hover {
  box-shadow: 0 6px 34px rgba(74,143,255,.48) !important; filter: brightness(1.08) !important;
  transform: translateY(-2px) !important;
}

/* ── File uploader ────────────────────────────────────────────────────────────── */
[data-testid="stFileUploader"] section {
  background: var(--card) !important; border: 1.5px dashed var(--bd-2) !important;
  border-radius: var(--r-lg) !important; transition: all var(--t) !important;
}
[data-testid="stFileUploader"] section:hover {
  border-color: var(--acc) !important; background: var(--acc-glow) !important;
}

/* ── Tabs ────────────────────────────────────────────────────────────────────── */
[data-testid="stTabs"] [role="tablist"] {
  background: var(--card) !important; border: 1px solid var(--bd) !important;
  border-radius: 99px !important; padding: 5px 6px !important; gap: 3px !important;
}
[data-testid="stTabs"] [role="tab"] {
  font-family: 'Inter', sans-serif !important; font-weight: 600 !important;
  font-size: .77rem !important; letter-spacing: .03em !important;
  color: var(--tx-3) !important; border-radius: 99px !important;
  padding: .38rem 1.1rem !important; border: none !important;
  background: transparent !important; transition: all var(--t) !important;
  text-transform: uppercase !important;
}
[data-testid="stTabs"] [role="tab"]:hover { color: var(--tx-2) !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background: linear-gradient(135deg, #162E60 0%, #1A3570 100%) !important;
  color: var(--acc) !important; box-shadow: 0 1px 12px rgba(74,143,255,.22) !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none !important; }

/* ── Radio ───────────────────────────────────────────────────────────────────── */
[data-testid="stRadio"] label { font-size: .83rem !important; color: var(--tx-2) !important;
  text-transform: none !important; letter-spacing: 0 !important; font-weight: 500 !important; }
[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p { font-size: .83rem !important; }

/* ── Progress ────────────────────────────────────────────────────────────────── */
[data-testid="stProgressBar"] > div {
  background: var(--bd) !important; border-radius: 99px !important; height: 5px !important; overflow: hidden !important;
}
[data-testid="stProgressBar"] > div > div {
  background: linear-gradient(90deg, var(--acc), var(--acc-2)) !important;
  border-radius: 99px !important; transition: width .3s ease !important;
}

/* ── Alerts ──────────────────────────────────────────────────────────────────── */
[data-testid="stAlert"] {
  background: var(--card-2) !important; border-radius: var(--r-lg) !important;
  border-left-width: 3px !important; font-size: .86rem !important;
  font-family: 'Inter', sans-serif !important;
}

/* ── Expanders ───────────────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
  background: var(--card) !important; border: 1px solid var(--bd) !important;
  border-radius: var(--r-lg) !important; margin-bottom: 8px !important;
  overflow: hidden !important; transition: border-color var(--t) !important;
}
[data-testid="stExpander"]:hover { border-color: var(--bd-2) !important; }
[data-testid="stExpander"] > details > summary {
  padding: 12px 18px !important; font-family: 'Inter', sans-serif !important;
  font-weight: 600 !important; font-size: .86rem !important; color: var(--tx-2) !important;
}
[data-testid="stExpander"] > details[open] > summary {
  color: var(--tx) !important; border-bottom: 1px solid var(--bd) !important;
}
[data-testid="stDataFrame"] {
  border: 1px solid var(--bd) !important; border-radius: var(--r-lg) !important; overflow: hidden !important;
}
hr { border-color: var(--bd) !important; margin: 1rem 0 !important; }
.stCaption, [data-testid="stCaptionContainer"] {
  font-family: 'Inter', sans-serif !important; font-size: .76rem !important; color: var(--tx-3) !important;
}

/* ══════════════════════════════════════════════════════════════════════════════
   COMPOSANTS CUSTOM
   ══════════════════════════════════════════════════════════════════════════════ */

/* ── Brand bar ───────────────────────────────────────────────────────────────── */
.brand {
  margin: 0 -1.1rem 1.75rem; padding: 1.25rem 1.4rem 1.1rem;
  background: linear-gradient(160deg, #07112B 0%, #050D1E 100%);
  border-bottom: 1px solid var(--bd); display: flex; align-items: center; gap: 11px;
}
.brand-logo {
  width: 36px; height: 36px; border-radius: 10px; flex-shrink: 0;
  background: linear-gradient(135deg, #1E5CE8, #00CFFF);
  display: flex; align-items: center; justify-content: center; font-size: 18px;
  box-shadow: 0 2px 18px rgba(74,143,255,.45), 0 0 0 1px rgba(74,143,255,.15);
}
.brand-name { font-size: .96rem; font-weight: 800; color: var(--tx); letter-spacing: -.02em; }
.brand-sub  { font-size: .66rem; color: var(--tx-3); font-weight: 500; margin-top: 1px; word-break: break-all; }
.brand-photo {
  width: 52px; height: 52px; border-radius: 50%; flex-shrink: 0; object-fit: cover;
  border: 2px solid rgba(0,207,255,.5);
  box-shadow: 0 0 16px rgba(0,207,255,.3), 0 0 0 1px rgba(74,143,255,.2);
}

.cfg-label {
  display: flex; align-items: center; gap: 7px;
  font-size: .66rem; font-weight: 700; color: var(--acc);
  text-transform: uppercase; letter-spacing: .12em;
  margin: 1.6rem 0 .7rem; padding-bottom: .45rem; border-bottom: 1px solid var(--bd);
  font-family: 'Inter', sans-serif;
}
.stat-card { background: var(--card); border: 1px solid var(--bd); border-radius: var(--r-lg); padding: 12px 14px; }
.stat-row { display: flex; align-items: center; gap: 9px; padding: 4px 0; font-size: .82rem; color: var(--tx-2); font-family: 'Inter', sans-serif; }
.dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.dot.on  { background: var(--ok);  box-shadow: 0 0 8px rgba(31,212,122,.6); }
.dot.off { background: var(--err); box-shadow: 0 0 8px rgba(242,87,87,.55); }
.tok-card { background: var(--card); border: 1px solid var(--bd); border-radius: var(--r-lg); padding: 12px 14px; }
.tok-row { display: flex; justify-content: space-between; align-items: center; font-size: .79rem; padding: 2.5px 0; font-family: 'Inter', sans-serif; }
.tok-lbl { color: var(--tx-3); }
.tok-val { color: var(--tx); font-weight: 600; font-variant-numeric: tabular-nums; }
.tok-cost { font-size: .88rem; font-weight: 700; color: var(--acc); padding-top: 9px; margin-top: 9px; border-top: 1px solid var(--bd); font-family: 'Inter', sans-serif; }
.bill-link {
  display: flex; align-items: center; gap: 8px; margin-top: 10px; padding: 9px 13px;
  background: var(--card); border: 1px solid var(--bd); border-radius: var(--r);
  text-decoration: none; font-size: .79rem; font-weight: 500; color: var(--tx-2);
  transition: all var(--t); font-family: 'Inter', sans-serif;
}
.bill-link:hover { border-color: var(--acc); color: var(--acc); }

/* ── Dashboard header ────────────────────────────────────────────────────────── */
.dash-head { margin-bottom: 1.4rem; }
.dash-title {
  font-size: 1.55rem; font-weight: 800; color: var(--tx);
  letter-spacing: -.04em; line-height: 1.1; margin: 0 0 4px;
  font-family: 'Inter', sans-serif;
}
.dash-title em {
  font-style: normal;
  background: linear-gradient(105deg, var(--acc) 0%, var(--acc-2) 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.dash-sub { font-size: .84rem; color: var(--tx-3); margin: 0; line-height: 1.55; font-family: 'Inter', sans-serif; }
.metrics {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 1.1rem 0 1.6rem;
}
.m-card {
  background: var(--card); border: 1px solid var(--bd); border-radius: var(--r-lg);
  padding: 15px 16px; position: relative; overflow: hidden;
  transition: border-color var(--t), transform var(--t);
}
.m-card:hover { border-color: var(--bd-2); transform: translateY(-1px); }
.m-card::after {
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, var(--acc), var(--acc-2)); opacity: 0; transition: opacity var(--t);
}
.m-card:hover::after { opacity: 1; }
.m-icon { font-size: .95rem; margin-bottom: 8px; opacity: .8; }
.m-val  { font-size: 1.55rem; font-weight: 800; color: var(--tx); line-height: 1; letter-spacing: -.03em; margin-bottom: 4px; font-family: 'Inter', sans-serif; }
.m-lbl  { font-size: .68rem; color: var(--tx-3); font-weight: 700; text-transform: uppercase; letter-spacing: .08em; font-family: 'Inter', sans-serif; }

/* ── Cartes néon (mises en valeur) ─────────────────────────────────────────── */
.metrics-neon { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@keyframes neon-breathe {
  0%, 100% { box-shadow: 0 0 18px rgba(0,207,255,.16), inset 0 0 22px rgba(74,143,255,.06); border-color: rgba(0,207,255,.35); }
  50%      { box-shadow: 0 0 30px rgba(0,207,255,.34), inset 0 0 26px rgba(74,143,255,.10); border-color: rgba(0,207,255,.6); }
}
.m-neon {
  background: linear-gradient(160deg, rgba(74,143,255,.10), rgba(0,207,255,.04));
  border: 1px solid rgba(0,207,255,.4); border-radius: var(--r-xl);
  padding: 22px 26px; animation: neon-breathe 3.4s ease-in-out infinite;
}
.m-neon::after { display: none; }
.m-neon:hover { transform: translateY(-2px); }
.m-neon .m-icon { font-size: 1.4rem; opacity: 1; filter: drop-shadow(0 0 8px rgba(0,207,255,.7)); }
.m-neon .m-val {
  font-size: 2.6rem; font-weight: 800; color: #F2F8FF;
  text-shadow: 0 0 14px rgba(0,207,255,.7), 0 0 34px rgba(74,143,255,.45);
}
.m-neon .m-lbl { color: #8FC7FF; letter-spacing: .12em; text-shadow: 0 0 10px rgba(0,207,255,.35); }

/* ── Stepper ─────────────────────────────────────────────────────────────────── */
.stepper {
  display: flex; align-items: center;
  background: var(--card); border: 1px solid var(--bd);
  border-radius: var(--r-xl); padding: 14px 20px; margin-bottom: 1.4rem;
}
.step-item { display: flex; flex-direction: column; align-items: center; gap: 5px; flex: 0 0 auto; }
.step-circle {
  width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: .80rem; font-weight: 700; font-family: 'Inter', sans-serif;
  transition: all var(--t);
}
.step-lbl { font-size: .67rem; font-weight: 600; text-transform: uppercase; letter-spacing: .07em; font-family: 'Inter', sans-serif; white-space: nowrap; }
.step-line { flex: 1; height: 1px; background: var(--bd-2); margin: 0 10px; align-self: center; margin-bottom: 18px; }
.step-line.ok { background: linear-gradient(90deg, var(--ok), rgba(31,212,122,.4)); }
.step-done .step-circle { background: var(--ok-dim); border: 1px solid var(--ok-bd); color: var(--ok); }
.step-done .step-lbl { color: var(--ok); }
.step-active .step-circle {
  background: linear-gradient(135deg, #1E5CE8, #00CFFF); color: #fff;
  box-shadow: 0 2px 14px rgba(74,143,255,.45);
}
.step-active .step-lbl { color: var(--acc); }
.step-locked .step-circle { background: var(--card-2); border: 1px solid var(--bd-2); color: var(--tx-3); }
.step-locked .step-lbl { color: var(--tx-3); }

/* ── Section header ──────────────────────────────────────────────────────────── */
.s-hd { display: flex; align-items: center; gap: 11px; margin-bottom: .95rem; padding-bottom: .85rem; border-bottom: 1px solid var(--bd); }
.s-icon { width: 32px; height: 32px; border-radius: 8px; flex-shrink: 0; background: var(--acc-glow); border: 1px solid var(--acc-ring); display: flex; align-items: center; justify-content: center; font-size: 14px; }
.s-title { font-size: .96rem; font-weight: 700; color: var(--tx); letter-spacing: -.01em; font-family: 'Inter', sans-serif; }
.s-sub   { font-size: .74rem; color: var(--tx-3); margin-top: 1px; font-family: 'Inter', sans-serif; }

/* ── Config card ─────────────────────────────────────────────────────────────── */
.cfg-card {
  background: var(--card); border: 1px solid var(--bd);
  border-radius: var(--r-xl); padding: 1.3rem 1.4rem; margin-bottom: .85rem;
}
.cfg-card-title {
  font-size: .85rem; font-weight: 700; color: var(--tx); letter-spacing: -.01em;
  margin-bottom: .9rem; padding-bottom: .7rem; border-bottom: 1px solid var(--bd);
  display: flex; align-items: center; gap: 9px; font-family: 'Inter', sans-serif;
}

/* ── Validation badges ───────────────────────────────────────────────────────── */
.vbadge {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 11px; border-radius: 99px; font-size: .76rem; font-weight: 600;
  letter-spacing: .02em; font-family: 'Inter', sans-serif;
}
.vbadge.ok   { background: var(--ok-dim);  border: 1px solid var(--ok-bd);  color: var(--ok);  }
.vbadge.err  { background: var(--err-dim); border: 1px solid var(--err-bd); color: var(--err); }
.vbadge.pend { background: var(--card-2);  border: 1px solid var(--bd-2);   color: var(--tx-3);}

/* ── Lock overlay ────────────────────────────────────────────────────────────── */
.lock-wrap {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: 220px; gap: 14px; padding: 2.5rem;
  background: var(--card); border: 1px solid var(--bd);
  border-radius: var(--r-xl); text-align: center; margin-top: .5rem;
}
.lock-icon { font-size: 2.2rem; opacity: .5; }
.lock-title { font-size: 1rem; font-weight: 700; color: var(--tx-2); font-family: 'Inter', sans-serif; }
.lock-sub   { font-size: .83rem; color: var(--tx-3); max-width: 360px; line-height: 1.55; font-family: 'Inter', sans-serif; }

/* ── Reduced motion ──────────────────────────────────────────────────────────── */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: .01ms !important; animation-duration: .01ms !important; }
  .stButton > button:hover { transform: none !important; }
  .m-card:hover { transform: none !important; }
}
@media (forced-colors: active) {
  .m-card, .cfg-card, .lock-wrap { border: 2px solid ButtonText !important; }
  .dash-title em { -webkit-text-fill-color: ButtonText !important; }
}

/* ── Aperçu mail réaliste ──────────────────────────────────────────────────── */
.mail-prev { border:1px solid var(--bd); border-radius:14px; overflow:hidden;
  background:linear-gradient(170deg, rgba(255,255,255,.035), rgba(255,255,255,.012)); }
.mp-head { padding:14px 18px; border-bottom:1px solid var(--bd); display:flex;
  flex-direction:column; gap:6px; background:rgba(74,143,255,.05); }
.mp-row { display:flex; gap:10px; font-family:'Inter',sans-serif; font-size:.82rem; }
.mp-row span { color:var(--tx-3); width:52px; flex:0 0 auto; text-transform:uppercase;
  font-size:.66rem; font-weight:700; letter-spacing:.08em; padding-top:2px; }
.mp-row b { color:var(--tx); font-weight:600; word-break:break-all; }
.mp-pj { display:inline-flex; align-items:center; gap:6px; margin-top:2px;
  font-size:.75rem; color:var(--acc); font-family:'Inter',sans-serif; font-weight:600; }
.mp-body { padding:18px 20px; font-family:'Inter',sans-serif; font-size:.9rem;
  line-height:1.65; color:var(--tx-2); white-space:normal; }

/* ── Mini-cartes statistiques (Suivi) ──────────────────────────────────────── */
.mini-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin:6px 0 18px; }
.mini-card { background:var(--card); border:1px solid var(--bd); border-radius:14px;
  padding:16px 18px; }
.mini-card .v { font-size:1.7rem; font-weight:800; color:var(--tx);
  font-family:'Inter',sans-serif; }
.mini-card .l { font-size:.66rem; color:var(--tx-3); font-weight:700;
  text-transform:uppercase; letter-spacing:.08em; margin-top:4px; font-family:'Inter',sans-serif; }
.mini-card.hl { border-color:rgba(0,207,255,.4);
  box-shadow:0 0 18px rgba(0,207,255,.12), inset 0 0 18px rgba(74,143,255,.05); }
.mini-card.hl .v { color:#9FE3FF; text-shadow:0 0 12px rgba(0,207,255,.55); }

/* ── Graphique néon (activité 14 jours) ────────────────────────────────────── */
.nchart { display:flex; align-items:flex-end; gap:8px; height:120px;
  padding:14px 16px 8px; background:var(--card); border:1px solid var(--bd);
  border-radius:14px; }
.nbar { flex:1; display:flex; flex-direction:column; align-items:center;
  justify-content:flex-end; height:100%; gap:6px; }
.nbar i { display:block; width:100%; max-width:26px; border-radius:5px 5px 2px 2px;
  background:linear-gradient(180deg, var(--acc2), var(--acc));
  box-shadow:0 0 10px rgba(0,207,255,.45); min-height:2px; }
.nbar.zero i { background:rgba(120,170,255,.12); box-shadow:none; }
.nbar small { font-size:.58rem; color:var(--tx-3); font-family:'Inter',sans-serif;
  font-weight:600; letter-spacing:.02em; }
.nbar b { font-size:.62rem; color:var(--acc2); font-family:'Inter',sans-serif; }

/* ── Objectif hebdomadaire (barre néon) ────────────────────────────────────── */
.goal-wrap { background:var(--card); border:1px solid var(--bd); border-radius:14px;
  padding:14px 18px 16px; }
.goal-top { display:flex; justify-content:space-between; align-items:center;
  font-family:'Inter',sans-serif; font-size:.82rem; color:var(--tx-2); margin-bottom:10px; }
.goal-top b { color:var(--tx); font-weight:800; }
.goal-pct { font-weight:800; color:var(--acc2); text-shadow:0 0 10px rgba(0,207,255,.5); }
.goal-track { height:10px; border-radius:99px; background:rgba(120,170,255,.1);
  overflow:hidden; }
.goal-track i { display:block; height:100%; border-radius:99px;
  background:linear-gradient(90deg, var(--acc), var(--acc2));
  box-shadow:0 0 14px rgba(0,207,255,.55);
  transition:width .8s cubic-bezier(.22,1,.36,1); }

/* ── Pack design : animations d'entrée ─────────────────────────────────────── */
@keyframes fadeUp { from { opacity:0; transform:translateY(10px); }
                    to   { opacity:1; transform:none; } }
.cfg-card, .mini-grid, .nchart, .goal-wrap, .mail-prev,
[data-testid="stExpander"] { animation: fadeUp .35s ease both; }

/* ── Scrollbar personnalisée ───────────────────────────────────────────────── */
::-webkit-scrollbar { width:10px; height:10px; }
::-webkit-scrollbar-track { background:transparent; }
::-webkit-scrollbar-thumb { background:rgba(120,170,255,.22); border-radius:99px;
  border:2px solid transparent; background-clip:content-box; }
::-webkit-scrollbar-thumb:hover { background:rgba(0,207,255,.45);
  border:2px solid transparent; background-clip:content-box; }

/* ── Accessibilité : focus clavier visible ─────────────────────────────────── */
*:focus-visible { outline:2px solid var(--acc2) !important; outline-offset:2px;
  border-radius:8px; }

/* ── Labels de widgets bien lisibles ───────────────────────────────────────── */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
  color: #EAF2FF !important; font-weight: 600 !important; opacity: 1 !important; }
[data-testid="stWidgetLabel"] { opacity: 1 !important; }

/* ── Bouton Google (même onglet) ───────────────────────────────────────────── */
a.gbtn { display:inline-flex; align-items:center; gap:10px; text-decoration:none !important;
  font-family:'Inter',sans-serif; font-weight:700; font-size:.92rem; color:#04140C !important;
  background:linear-gradient(135deg, var(--acc), var(--acc2));
  padding:11px 22px; border-radius:12px; box-shadow:0 8px 26px rgba(0,207,255,.35);
  transition:transform .2s ease, box-shadow .2s ease; }
a.gbtn:hover { transform:translateY(-1px); box-shadow:0 12px 32px rgba(0,207,255,.5); }

/* ── Fil d'Ariane (page tableau de bord) ───────────────────────────────────── */
.crumb { font-family:'Inter',sans-serif; font-size:.7rem; font-weight:700;
  letter-spacing:.12em; text-transform:uppercase; color:var(--tx-3); margin:0 0 6px; }

/* ── Micro-interactions ────────────────────────────────────────────────────── */
.mini-card { transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease; }
.mini-card:hover { transform: translateY(-3px); border-color: rgba(0,207,255,.45);
  box-shadow: 0 10px 28px rgba(0,0,0,.35), 0 0 18px rgba(0,207,255,.12); }
.mini-grid .mini-card:nth-child(1){animation-delay:.02s}
.mini-grid .mini-card:nth-child(2){animation-delay:.07s}
.mini-grid .mini-card:nth-child(3){animation-delay:.12s}
.mini-grid .mini-card:nth-child(4){animation-delay:.17s}
.mini-grid .mini-card:nth-child(5){animation-delay:.22s}
.mini-grid .mini-card:nth-child(6){animation-delay:.27s}
.mini-card { animation: fadeUp .4s ease both; }
@keyframes popIn { from{opacity:0;transform:scale(.92)} to{opacity:1;transform:scale(1)} }
.mini-card .v { animation: popIn .45s cubic-bezier(.22,1,.36,1) both; animation-delay:.15s; }

/* ── Accessibilité : contraste renforcé si demandé par le système ──────────── */
@media (prefers-contrast: more) {
  :root { --tx-2:#D7E4F8; --tx-3:#A9BEDC; --bd:rgba(140,185,255,.45); }
  .mini-card, .cfg-card, .nchart, .goal-wrap { border-width:2px; }
}

/* ── Anneau de progression (sidebar) ───────────────────────────────────────── */
.ring-wrap { display:flex; align-items:center; gap:14px; margin:10px 0 4px; }
.ring-svg { filter:drop-shadow(0 0 8px rgba(0,207,255,.45)); }
.ring-lbl { font-family:'Inter',sans-serif; font-size:.7rem; font-weight:700;
  color:var(--tx-2); text-transform:uppercase; letter-spacing:.07em; line-height:1.5; }
.ring-lbl b { display:block; font-size:1rem; color:var(--tx); letter-spacing:0; }

/* ── Navigation principale v3 ──────────────────────────────────────────────── */
.nav-label { margin:14px 0 7px; color:var(--tx-3); font-family:'Inter',sans-serif;
  font-size:.66rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
.nav-hint { padding:10px 12px; border:1px solid var(--warn); border-radius:12px;
  background:var(--warn-dim); color:#FFD79A; font-size:.76rem; line-height:1.45; margin:7px 0; }
.status-dock { margin-top:18px; padding:12px; border:1px solid var(--bd);
  border-radius:15px; background:linear-gradient(180deg, rgba(255,255,255,.03), rgba(255,255,255,.01)); }
.status-title { font-family:'Inter',sans-serif; font-size:.68rem; font-weight:800;
  color:var(--tx-3); letter-spacing:.12em; text-transform:uppercase; margin-bottom:8px; }
.credits { margin-top:16px; text-align:center; font-family:'Inter',sans-serif;
  font-size:.64rem; line-height:1.7; color:var(--tx-3); letter-spacing:.03em; }
.credits a { color:var(--acc2); text-decoration:none; font-weight:700; }
.credits a:hover { text-decoration:underline; }
.page-kicker { color:var(--acc2); font-family:'Inter',sans-serif; font-size:.72rem;
  font-weight:800; letter-spacing:.12em; text-transform:uppercase; margin:0 0 5px; }
.soft-card { background:var(--card); border:1px solid var(--bd); border-radius:16px; padding:16px 18px; }
.pill-warn { display:inline-flex; align-items:center; gap:6px; color:#FFB8B8;
  border:1px solid rgba(242,87,87,.35); background:rgba(242,87,87,.10);
  border-radius:99px; padding:3px 10px; font-size:.76rem; font-weight:800; }
.pill-ok { display:inline-flex; align-items:center; gap:6px; color:var(--ok);
  border:1px solid var(--ok-bd); background:var(--ok-dim);
  border-radius:99px; padding:3px 10px; font-size:.76rem; font-weight:800; }
.calendar-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(12px,1fr));
  gap:4px; padding:14px; border:1px solid var(--bd); border-radius:15px; background:var(--card); }
.day-cell { height:12px; border-radius:3px; background:rgba(120,170,255,.10); }
.day-cell.l1 { background:rgba(74,143,255,.38); }
.day-cell.l2 { background:rgba(0,207,255,.55); }
.day-cell.l3 { background:rgba(31,212,122,.75); }
.row-card { border:1px solid var(--bd); border-radius:13px; padding:10px 12px; margin:7px 0;
  background:rgba(255,255,255,.018); }
</style>
"""


def design_css() -> str:
    """Surcharge visuelle sombre fixe sans toucher à la logique métier."""
    variables = {
        "bg": "#030609",
        "surface": "#060B14",
        "card": "#080E1A",
        "card_2": "#0B121E",
        "raised": "#0E1828",
        "bd": "#0F1C2E",
        "bd_2": "#172638",
        "bd_3": "#213248",
        "acc": "#4A8FFF",
        "acc_2": "#00CFFF",
        "acc_glow": "rgba(74,143,255,.13)",
        "acc_ring": "rgba(74,143,255,.22)",
        "ok": "#1FD47A",
        "ok_dim": "rgba(31,212,122,.09)",
        "ok_bd": "rgba(31,212,122,.22)",
        "warn": "#F5A623",
        "warn_dim": "rgba(245,166,35,.09)",
        "err": "#F25757",
        "err_dim": "rgba(242,87,87,.09)",
        "err_bd": "rgba(242,87,87,.22)",
        "tx": "#E8F0FF",
        "tx_2": "#7A96BE",
        "tx_3": "#7B8DAA",
        "shadow": "0 22px 60px rgba(0,0,0,.42)",
        "glow": "0 16px 44px rgba(0,207,255,.14)",
        "mesh": "radial-gradient(circle at 20% 14%, rgba(74,143,255,.16), transparent 30%), radial-gradient(circle at 86% 8%, rgba(0,207,255,.12), transparent 28%), linear-gradient(180deg, #030609 0%, #060B14 100%)",
    }
    return f"""
<style>
:root {{
  --bg:{variables["bg"]};
  --surface:{variables["surface"]};
  --card:{variables["card"]};
  --card-2:{variables["card_2"]};
  --raised:{variables["raised"]};
  --bd:{variables["bd"]};
  --bd-2:{variables["bd_2"]};
  --bd-3:{variables["bd_3"]};
  --acc:{variables["acc"]};
  --acc-2:{variables["acc_2"]};
  --acc2:{variables["acc_2"]};
  --acc-glow:{variables["acc_glow"]};
  --acc-ring:{variables["acc_ring"]};
  --ok:{variables["ok"]};
  --ok-dim:{variables["ok_dim"]};
  --ok-bd:{variables["ok_bd"]};
  --warn:{variables["warn"]};
  --warn-dim:{variables["warn_dim"]};
  --err:{variables["err"]};
  --err-dim:{variables["err_dim"]};
  --err-bd:{variables["err_bd"]};
  --tx:{variables["tx"]};
  --tx-2:{variables["tx_2"]};
  --tx-3:{variables["tx_3"]};
  --shadow-soft:{variables["shadow"]};
  --glow-soft:{variables["glow"]};
}}
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
  background:{variables["mesh"]} !important;
}}
[data-testid="stSidebar"] {{
  background: color-mix(in srgb, var(--surface) 92%, transparent) !important;
  backdrop-filter: blur(18px) saturate(130%);
  box-shadow: 12px 0 36px rgba(0,0,0,.22);
}}
[data-testid="stMainBlockContainer"] {{
  max-width: 1180px !important;
}}
.brand, .status-dock, .dash-head, .mini-card, .goal-wrap,
.mail-prev, .cfg-card, .soft-card, .nchart, .calendar-grid, .row-card,
[data-testid="stExpander"], [data-testid="stDataFrame"] {{
  box-shadow: var(--shadow-soft);
}}
.dash-head {{
  position: relative;
  overflow: hidden;
  padding: 1.25rem 1.35rem;
  border: 1px solid var(--bd);
  border-radius: 24px;
  background:
    radial-gradient(circle at top right, color-mix(in srgb, var(--acc-2) 16%, transparent), transparent 34%),
    linear-gradient(145deg, color-mix(in srgb, var(--card) 92%, transparent), color-mix(in srgb, var(--card-2) 88%, transparent));
}}
.dash-head::after {{
  content: "";
  position: absolute;
  width: 220px; height: 220px; right: -80px; top: -120px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--acc) 16%, transparent);
  filter: blur(8px);
  pointer-events: none;
}}
.dash-title {{
  font-size: clamp(1.8rem, 3vw, 2.75rem) !important;
}}
.brand {{
  margin: .35rem 0 1.15rem !important;
  border: 1px solid var(--bd);
  border-radius: 22px;
  padding: 13px 14px;
  display:flex; align-items:center; gap:12px;
  background:
    radial-gradient(circle at 18% 10%, color-mix(in srgb, var(--acc) 18%, transparent), transparent 42%),
    linear-gradient(145deg, color-mix(in srgb, var(--card) 92%, transparent), color-mix(in srgb, var(--card-2) 88%, transparent));
  position:relative;
  overflow:hidden;
}}
.brand::after {{
  content:""; position:absolute; inset:auto -34px -42px auto; width:96px; height:96px;
  border-radius:999px; background:rgba(0,207,255,.10); filter:blur(2px); pointer-events:none;
}}
.brand-logo {{
  width:42px !important; height:42px !important; border-radius:15px !important;
  background:
    radial-gradient(circle at 30% 22%, rgba(255,255,255,.55), transparent 18%),
    linear-gradient(135deg, var(--acc), var(--acc-2)) !important;
  box-shadow:0 14px 30px rgba(0,207,255,.22), inset 0 0 0 1px rgba(255,255,255,.24) !important;
  color:#fff !important;
}}
.brand-logo svg {{
  width:22px !important; height:22px !important;
}}
.brand-name {{
  font-size:1.05rem !important; letter-spacing:-.035em !important;
}}
.brand-sub {{
  color:var(--tx-2) !important; font-size:.70rem !important;
}}
.nav-label {{
  margin: 1rem 0 .55rem !important;
  padding-left: .15rem;
  color: color-mix(in srgb, var(--tx-3) 82%, var(--acc)) !important;
}}
[data-testid="stSidebar"] .stButton > button,
[data-testid="stSidebar"] button[kind] {{
  justify-content: flex-start !important;
  min-height: 43px;
  border-radius: 16px !important;
  background: linear-gradient(135deg, rgba(255,255,255,.018), rgba(255,255,255,.006)) !important;
  color: var(--tx-2) !important;
  border: 1px solid rgba(120,170,255,.08) !important;
  padding-left: .9rem !important;
  margin-bottom: .28rem !important;
  position:relative !important;
}}
[data-testid="stSidebar"] .stButton > button:hover,
[data-testid="stSidebar"] button[kind]:hover {{
  color: var(--tx) !important;
  border-color: var(--bd-2) !important;
  background: linear-gradient(135deg, rgba(74,143,255,.12), rgba(0,207,255,.055)) !important;
  transform: translateX(3px) !important;
  box-shadow: 0 8px 22px rgba(0,0,0,.16) !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] button[kind="primary"] {{
  color: #fff !important;
  border: 1px solid color-mix(in srgb, var(--acc) 32%, transparent) !important;
  background: linear-gradient(135deg, var(--acc), var(--acc-2)) !important;
  box-shadow: var(--glow-soft) !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"]::before,
[data-testid="stSidebar"] button[kind="primary"]::before {{
  content:""; position:absolute; left:8px; top:50%; width:4px; height:52%;
  transform:translateY(-50%); border-radius:999px; background:rgba(255,255,255,.78);
}}
.status-dock {{
  margin-top: 1.15rem !important;
  padding: 13px 14px !important;
  border-radius: 18px !important;
  background:
    radial-gradient(circle at 12% 0%, rgba(31,212,122,.10), transparent 40%),
    linear-gradient(160deg, rgba(255,255,255,.035), rgba(255,255,255,.012)) !important;
}}
.stat-row {{
  padding: 5px 0 !important;
}}
.mini-grid {{
  gap: 16px !important;
  margin: 10px 0 22px !important;
}}
.mini-card {{
  padding: 17px 19px !important;
}}
.goal-wrap {{
  margin: 4px 0 20px !important;
}}
.nchart {{
  margin: 8px 0 22px !important;
}}
.s-hd {{
  margin-top: 22px !important;
  margin-bottom: 12px !important;
}}
[data-testid="stDivider"] {{
  margin: 1.35rem 0 !important;
}}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-baseweb="select"] > div:first-child {{
  background: var(--card) !important;
  color: var(--tx) !important;
  border-color: var(--bd-2) !important;
  box-shadow: inset 0 1px 0 color-mix(in srgb, #fff 6%, transparent);
}}
.mini-card, .goal-wrap, .calendar-grid, .row-card, .mail-prev, .soft-card {{
  background: linear-gradient(160deg, color-mix(in srgb, var(--card) 94%, transparent), color-mix(in srgb, var(--card-2) 92%, transparent)) !important;
  border-color: var(--bd) !important;
}}
.mini-card:hover {{
  box-shadow: var(--glow-soft), var(--shadow-soft) !important;
}}
.pill-warn {{ color: var(--err) !important; }}
.nav-hint {{ color: var(--warn) !important; }}
.stDataFrame, [data-testid="stDataFrame"] {{
  border-radius: 18px !important;
  overflow: hidden !important;
}}
</style>
"""

# ─── Page d'accueil (splash) ───────────────────────────────────────────────────
SPLASH_HTML = """
<style>
@keyframes candidia-fade {
  0%, 70%   { opacity: 1; visibility: visible; }
  100%      { opacity: 0; visibility: hidden; }
}
@keyframes candidia-rise {
  0%   { opacity: 0; transform: translateY(14px) scale(.96); }
  100% { opacity: 1; transform: translateY(0)    scale(1); }
}
@keyframes candidia-spark {
  0%, 100% { opacity: .35; transform: scale(.8); }
  50%      { opacity: 1;   transform: scale(1.1); }
}
@keyframes candidia-bar {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(120%); }
}
#candidia-splash {
  position: fixed; inset: 0; z-index: 999999;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  background: radial-gradient(900px 600px at 50% 38%, #0A1830 0%, #050A14 55%, #030609 100%);
  animation: candidia-fade 2.2s ease forwards;
  pointer-events: none;
}
#candidia-splash .logo {
  width: 132px; height: 132px;
  animation: candidia-rise .7s cubic-bezier(.2,.8,.2,1) both;
  filter: drop-shadow(0 18px 50px rgba(74,143,255,.45));
}
#candidia-splash .spark { transform-origin: center; animation: candidia-spark 1.6s ease-in-out infinite; }
#candidia-splash .name {
  margin-top: 26px; font-family: 'Inter', sans-serif; font-weight: 800;
  font-size: 38px; letter-spacing: -.02em; color: #EAF2FF;
  animation: candidia-rise .7s .08s cubic-bezier(.2,.8,.2,1) both;
}
#candidia-splash .tag {
  margin-top: 8px; font-family: 'Inter', sans-serif; font-weight: 500;
  font-size: 15px; color: #7A96BE; letter-spacing: .01em;
  animation: candidia-rise .7s .16s cubic-bezier(.2,.8,.2,1) both;
}
#candidia-splash .track {
  margin-top: 34px; width: 190px; height: 3px; border-radius: 9px;
  background: rgba(122,150,190,.18); overflow: hidden;
  animation: candidia-rise .7s .24s cubic-bezier(.2,.8,.2,1) both;
}
#candidia-splash .track > i {
  display: block; height: 100%; width: 55%; border-radius: 9px;
  background: linear-gradient(90deg, #4A8FFF, #00CFFF);
  animation: candidia-bar 1.1s ease-in-out infinite;
}
</style>
<div id="candidia-splash">
  <svg class="logo" viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="cg" x1="0" y1="0" x2="120" y2="120" gradientUnits="userSpaceOnUse">
        <stop stop-color="#4A8FFF"/><stop offset="1" stop-color="#00CFFF"/>
      </linearGradient>
    </defs>
    <rect x="3" y="3" width="114" height="114" rx="27" fill="url(#cg)"/>
    <rect x="27" y="42" width="66" height="42" rx="6" stroke="#fff" stroke-width="4.5"/>
    <path d="M29 45 L60 66 L91 45" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
    <path class="spark" d="M88 30 l3 8 8 3 -8 3 -3 8 -3 -8 -8 -3 8 -3 z" fill="#fff"/>
  </svg>
  <div class="name">Candidia</div>
  <div class="tag">Tes candidatures spontanées, propulsées par l'IA</div>
  <div class="track"><i></i></div>
</div>
"""

# ─── Animation verte de validation d'étape ─────────────────────────────────────
def celebrate_html(next_label: str) -> str:
    return f"""
<style>
@keyframes cd-pop {{ 0%{{transform:scale(.4);opacity:0}} 55%{{transform:scale(1.12);opacity:1}} 100%{{transform:scale(1)}} }}
@keyframes cd-ring {{ 0%{{transform:scale(.5);opacity:.9}} 100%{{transform:scale(2.4);opacity:0}} }}
@keyframes cd-draw {{ to {{ stroke-dashoffset:0 }} }}
@keyframes cd-fade {{ 0%,72%{{opacity:1;visibility:visible}} 100%{{opacity:0;visibility:hidden}} }}
@keyframes cd-rise {{ 0%{{opacity:0;transform:translateY(10px)}} 100%{{opacity:1;transform:translateY(0)}} }}
#cd-celeb {{ position:fixed; inset:0; z-index:999998; display:flex; flex-direction:column;
  align-items:center; justify-content:center; pointer-events:none;
  background:radial-gradient(600px 420px at 50% 42%, rgba(31,212,122,.16), transparent 70%);
  animation:cd-fade 2.2s ease forwards; }}
#cd-celeb .badge {{ position:relative; width:118px; height:118px; }}
#cd-celeb .ring {{ position:absolute; inset:0; border-radius:50%; border:3px solid #1FD47A; animation:cd-ring 1s ease-out forwards; }}
#cd-celeb .disc {{ width:118px; height:118px; border-radius:50%;
  background:linear-gradient(135deg,#1FD47A,#19B86A); display:flex; align-items:center; justify-content:center;
  box-shadow:0 14px 50px rgba(31,212,122,.5); animation:cd-pop .55s cubic-bezier(.2,.9,.3,1.2) both; }}
#cd-celeb svg {{ width:60px; height:60px; }}
#cd-celeb .chk {{ stroke:#04140C; stroke-width:7; fill:none; stroke-linecap:round; stroke-linejoin:round;
  stroke-dasharray:48; stroke-dashoffset:48; animation:cd-draw .4s .35s ease forwards; }}
#cd-celeb .txt {{ margin-top:24px; font-family:'Inter',sans-serif; font-weight:800; font-size:27px;
  color:#EAF2FF; letter-spacing:-.4px; animation:cd-rise .5s .2s both; }}
#cd-celeb .nxt {{ margin-top:8px; font-family:'Inter',sans-serif; font-weight:600; font-size:16px;
  color:#1FD47A; animation:cd-rise .5s .3s both; }}
</style>
<div id="cd-celeb">
  <div class="badge">
    <div class="ring"></div>
    <div class="disc">
      <svg viewBox="0 0 52 52"><path class="chk" d="M14 27 l8 8 16-18"/></svg>
    </div>
  </div>
  <div class="txt">Étape validée&nbsp;!</div>
  <div class="nxt">→ on passe à « {next_label} »</div>
</div>
"""

# ─── Désactivation des suggestions de saisie (historique navigateur) ───────────
NO_AUTOCOMPLETE_JS = """
<script>
(function(){
  try {
    var doc = window.parent.document;
    function strip(){
      doc.querySelectorAll('input, textarea').forEach(function(el){
        el.setAttribute('autocomplete','off');
        el.setAttribute('autocorrect','off');
        el.setAttribute('autocapitalize','off');
        el.setAttribute('spellcheck','false');
        if (el.type !== 'password') el.setAttribute('name', 'no-' + (el.id || Math.random().toString(36).slice(2)));
      });
    }
    strip();
    setTimeout(strip, 600);
    setTimeout(strip, 1800);
    setTimeout(strip, 3600);
  } catch(e) {}
})();
</script>
"""

# ═══════════════════════════════════════════════════════════════════════════════
# INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════
def init_state():
    defaults = {
        "contacts":[], "cv_bytes":None, "cv_nom":"cv.pdf",
        "brouillons":[], "csv_hash":"", "cv_hash":"",
        "tok_in":0, "tok_out":0,
        "_sec":"dashboard",                # section active (navigation persistante)
        "_p_cfg":False, "_p_data":False, "_p_draft":False,  # complétions précédentes
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def vbadge(state, ok_label="Validé", err_label="Erreur", pend_label="Non vérifié") -> str:
    if state is True:
        return f'<span class="vbadge ok">✓ {ok_label}</span>'
    if state is False:
        return f'<span class="vbadge err">✗ {err_label}</span>'
    return f'<span class="vbadge pend">{pend_label}</span>'

def stepper_html(config_ok: bool, data_ok: bool, drafts_ok: bool) -> str:
    steps = [
        ("01", "Configuration", config_ok, True),
        ("02", "Contacts & CV", data_ok,   config_ok),
        ("03", "Rédiger",       drafts_ok,  data_ok and config_ok),
        ("04", "Envoyer",       False,      drafts_ok),
    ]
    parts = []
    for i, (num, label, done, avail) in enumerate(steps):
        if done:
            cls, icon = "step-done",   "✓"
        elif avail:
            cls, icon = "step-active", num
        else:
            cls, icon = "step-locked", num
        parts.append(f"""
        <div class="step-item {cls}">
          <div class="step-circle">{icon}</div>
          <div class="step-lbl">{label}</div>
        </div>""")
        if i < len(steps) - 1:
            line_cls = "ok" if done else ""
            parts.append(f'<div class="step-line {line_cls}"></div>')
    return f'<div class="stepper">{"".join(parts)}</div>'

def lock_msg(titre: str, sous_titre: str) -> str:
    return (f'<div class="lock-wrap"><div class="lock-icon">{ICONES["cadenas"]}</div>'
            f'<div class="lock-title">{titre}</div>'
            f'<div class="lock-sub">{sous_titre}</div></div>')


def main_legacy():
    st.set_page_config(
        page_title="Candidia · Candidatures Spontanées",
        page_icon="✉️", layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()

    # Désactive les suggestions de saisie du navigateur sur tous les champs
    components.html(NO_AUTOCOMPLETE_JS, height=0)

    # ─── Page d'accueil / Splash (une seule fois par session) ────────────────
    if not st.session_state.get("_splash_done"):
        st.session_state["_splash_done"] = True
        st.markdown(SPLASH_HTML, unsafe_allow_html=True)

    # ─── Interception callback OAuth ────────────────────────────────────────
    # Les erreurs sont stockées en config pour survivre au st.rerun()
    params = st.query_params
    if "code" in params:
        cfg_cb = charger_cfg()
        if not cfg_cb.get("gmail_connected"):
            if not GOOGLE_OK:
                cfg_cb["gmail_oauth_error"] = (
                    "Bibliothèques Google non installées. "
                    "Lance : python -m pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client"
                )
            else:
                cid  = cfg_cb.get("google_client_id", "")
                csec = cfg_cb.get("google_client_secret", "")
                if not cid or not csec:
                    cfg_cb["gmail_oauth_error"] = (
                        "Client ID ou Client Secret manquant. "
                        "Remplis-les avant de cliquer sur 'Se connecter avec Google'."
                    )
                else:
                    try:
                        token = gmail_exchange_code(cid, csec, params["code"])
                        try:
                            email = gmail_get_user_email(token)
                        except Exception:
                            email = ""
                        token["email"] = email
                        cfg_cb["gmail_token"]     = token
                        cfg_cb["gmail_connected"] = True
                        cfg_cb["gmail_email"]     = email
                        cfg_cb.pop("gmail_oauth_error", None)
                    except Exception as e:
                        cfg_cb["gmail_oauth_error"] = str(e)
            sauver_cfg(cfg_cb)
        st.query_params.clear()
        st.rerun()

    cfg = charger_cfg()

    # ─── Dériver l'état global ───────────────────────────────────────────────
    gmail_ok  = bool(cfg.get("gmail_connected"))
    api_ok    = bool(cfg.get("api_key_valid") and cfg.get("api_key"))
    prefs_ok  = bool(cfg.get("nom", "").strip())          # préférences sauvegardées
    config_ok = gmail_ok and api_ok and prefs_ok

    nb_contacts    = len(st.session_state.contacts)
    contacts_loaded = nb_contacts > 0
    profil_valide  = st.session_state.get("profil_valide", False)   # profil sauvegardé CETTE session
    sec2_ready     = contacts_loaded and profil_valide              # prêt à valider l'étape 02
    sec2_done      = st.session_state.get("sec2_valide", False)     # étape 02 validée explicitement

    nb_brou   = len(st.session_state.brouillons)
    drafts_ok = any(b.get("ok") for b in st.session_state.brouillons)
    sec3_done = st.session_state.get("brouillons_valides", False)   # brouillons confirmés explicitement

    nb_env   = len(deja_envoyes())
    tok_in   = st.session_state.get("tok_in", 0)
    tok_out  = st.session_state.get("tok_out", 0)
    modele_c = cfg.get("modele", MODELES[0])
    p_h      = PRIX.get(modele_c, {"in":3.00,"out":15.00})
    cout_h   = (tok_in * p_h["in"] + tok_out * p_h["out"]) / 1_000_000

    # ─── Auto-avancement (config uniquement) + animation verte ──────────────────
    def _advance(flag_key, done, cur, nxt, label):
        prev = st.session_state.get(flag_key, False)
        st.session_state[flag_key] = done
        if done and not prev and st.session_state["_sec"] == cur:
            st.session_state["_sec"] = nxt
            st.session_state["_celebrate"] = label
    _advance("_p_cfg", config_ok, "01", "02", "Contacts & CV")
    # Les étapes 02 et 03 se valident désormais avec un bouton de confirmation explicite.

    sender_email = cfg.get("gmail_email") if cfg.get("gmail_connected") else cfg.get("gmail","")

    # ─── Sidebar ─────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div class="brand">
          <div class="brand-logo">{ICONES["mail"]}</div>
          <div>
            <div class="brand-name">Candidia</div>
            <div class="brand-sub">Candidatures Spontanées IA</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="cfg-label">◈ Statut</div>', unsafe_allow_html=True)

        def _dot(ok):
            return f'<span class="dot {"on" if ok else "off"}"></span>'

        st.markdown(f"""
        <div class="stat-card">
          <div class="stat-row">{_dot(gmail_ok)}<span>Gmail {'connecté' if cfg.get('gmail_connected') else 'configuré'}</span></div>
          <div class="stat-row">{_dot(api_ok)}<span>API Anthropic validée</span></div>
          <div class="stat-row">{_dot(prefs_ok)}<span>Préférences sauvegardées</span></div>
          <div class="stat-row">{_dot(contacts_loaded)}<span>{nb_contacts} contact(s) chargé(s)</span></div>
          <div class="stat-row">{_dot(profil_valide)}<span>Profil validé</span></div>
          <div class="stat-row">{_dot(sec2_done)}<span>Étape Contacts validée</span></div>
          <div class="stat-row">{_dot(sec3_done)}<span>Brouillons confirmés</span></div>
        </div>
        """, unsafe_allow_html=True)

        if nb_env:
            st.caption(f"{nb_env} destinataire(s) déjà contacté(s)")

        # ── Anneau de progression du parcours ────────────────────────────────
        _etapes_ok = sum([bool(config_ok), bool(sec2_done), bool(sec3_done)])
        _pct = round(_etapes_ok / 3 * 100)
        _dash = 188.5 * (1 - _pct / 100)
        st.markdown(f"""
        <div class="ring-wrap">
          <svg class="ring-svg" width="74" height="74" viewBox="0 0 74 74">
            <circle cx="37" cy="37" r="30" fill="none" stroke="rgba(120,170,255,.12)" stroke-width="8"/>
            <circle cx="37" cy="37" r="30" fill="none" stroke="url(#rg)" stroke-width="8"
                    stroke-linecap="round" stroke-dasharray="188.5" stroke-dashoffset="{_dash}"
                    transform="rotate(-90 37 37)" style="transition:stroke-dashoffset .8s ease"/>
            <defs><linearGradient id="rg" x1="0" y1="0" x2="74" y2="74">
              <stop stop-color="#4A8FFF"/><stop offset="1" stop-color="#00CFFF"/>
            </linearGradient></defs>
            <text x="37" y="42" text-anchor="middle" fill="#EAF2FF"
                  font-family="Inter,sans-serif" font-size="15" font-weight="800">{_pct}%</text>
          </svg>
          <div class="ring-lbl">Parcours<br>complété<b>{_etapes_ok}/3 étapes</b></div>
        </div>
        """, unsafe_allow_html=True)

        # ── Accès au tableau de bord (page dédiée) ───────────────────────────
        _sur_dash = st.session_state.get("_sec") == "05"
        if st.button("Tableau de bord", key="open_dash",
                     icon=":material/monitoring:", use_container_width=True,
                     type="primary" if _sur_dash else "secondary"):
            st.session_state["_sec"] = "05"
            st.rerun()

        st.markdown(
            '<a class="bill-link" href="https://console.anthropic.com/settings/billing" target="_blank">'
            'Recharger mon compte Anthropic</a>',
            unsafe_allow_html=True,
        )

        # ── Déconnexion / Réinitialisation ───────────────────────────────────
        st.markdown('<div class="cfg-label">Session</div>', unsafe_allow_html=True)
        if st.session_state.get("_confirm_reset"):
            st.warning(
                "Déconnecter Gmail + supprimer la clé API et **repartir de l'étape 1** ?\n\n"
                "_(Tes identifiants Google OAuth et ton historique d'envois sont conservés.)_"
            )
            cc1, cc2 = st.columns(2)
            with cc1:
                if st.button("Oui", key="do_reset", use_container_width=True, type="primary", icon=":material/check:"):
                    reinitialiser_tout()
                    st.session_state["_confirm_reset"] = False
                    st.toast("Tout a été réinitialisé, retour à l'étape 1.", icon=":material/restart_alt:")
                    st.rerun()
            with cc2:
                if st.button("Annuler", key="cancel_reset", use_container_width=True):
                    st.session_state["_confirm_reset"] = False
                    st.rerun()
        else:
            if st.button("Déconnecter et repartir de zéro",
                         key="ask_reset", use_container_width=True, icon=":material/power_settings_new:"):
                st.session_state["_confirm_reset"] = True
                st.rerun()

    # ─── Résolution de la section active (avant tout rendu) ──────────────────
    _sections = [
        ("01", "Configuration", config_ok, False),
        ("02", "Contacts & CV", sec2_done, not config_ok),
        ("03", "Rédiger",       sec3_done, not (config_ok and sec2_done)),
        ("04", "Envoyer",       False,     not sec3_done),
    ]
    _lock = {n: l for n, _, _, l in _sections}
    _lock["05"] = False                                       # tableau de bord : toujours accessible
    if _lock.get(st.session_state["_sec"], True):             # section active verrouillée ?
        st.session_state["_sec"] = next((n for n, _, _, l in _sections if not l), "01")
    _sec = st.session_state["_sec"]
    if _sec != "05":
        st.session_state["_last_main_sec"] = _sec             # pour le bouton retour du tableau de bord

    # ── Navigation fluide : remonter en haut quand on change de section ──────
    if st.session_state.get("_prev_sec") != _sec:
        st.session_state["_prev_sec"] = _sec
        components.html("""<script>
          try {
            const d = window.parent.document;
            const m = d.querySelector('[data-testid="stMain"]')
                   || d.querySelector('section.main') || d.scrollingElement;
            if (m) m.scrollTo({top: 0, behavior: 'smooth'});
          } catch(e) {}
        </script>""", height=0)

    if _sec == "05":
        # ─── Page dédiée : Tableau de bord ────────────────────────────────────
        bc1, bc2 = st.columns([5, 1])
        with bc1:
            st.markdown("""
            <div class="dash-head">
              <p class="crumb">Candidia · Tableau de bord</p>
              <h1 class="dash-title">Tableau <em>de bord</em></h1>
              <p class="dash-sub">Statistiques, pipeline, coach entretien et historique de tes candidatures.</p>
            </div>""", unsafe_allow_html=True)
        with bc2:
            st.write("")
            if st.button("Retour", key="back_main", icon=":material/arrow_back:",
                         use_container_width=True):
                st.session_state["_sec"] = st.session_state.get("_last_main_sec", "01")
                st.rerun()
    else:
        # ─── Header ──────────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="dash-head">
          <h1 class="dash-title">Candidatures <em>Spontanées</em></h1>
          <p class="dash-sub">L'agent rédige et envoie des mails personnalisés depuis ton Gmail, en sécurité · 100 % local.</p>
          <div class="metrics metrics-neon">
            <div class="m-card m-neon"><div class="m-icon">{ICONES['contacts']}</div><div class="m-val">{nb_contacts}</div><div class="m-lbl">Contacts chargés</div></div>
            <div class="m-card m-neon"><div class="m-icon">{ICONES['fusee']}</div><div class="m-val">{nb_env}</div><div class="m-lbl">Candidatures spontanées envoyées</div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ─── Stepper ─────────────────────────────────────────────────────────
        st.markdown(stepper_html(config_ok, sec2_done, sec3_done), unsafe_allow_html=True)

        # ─── Animation verte de validation (jouée une fois) ──────────────────
        _celeb = st.session_state.pop("_celebrate", None)
        if _celeb:
            st.markdown(celebrate_html(_celeb), unsafe_allow_html=True)

        # ─── Navigation par sections ─────────────────────────────────────────
        _navcols = st.columns(4)
        for _col, (num, label, done, locked) in zip(_navcols, _sections):
            with _col:
                _icone = ":material/lock:" if locked else (":material/check_circle:" if done else None)
                _active = _sec == num
                if st.button(f"{num} · {label}", key=f"nav_{num}", icon=_icone,
                             use_container_width=True, disabled=locked,
                             type="primary" if _active else "secondary"):
                    st.session_state["_sec"] = num
                    st.rerun()

    def apercu_mail_html(ob: str, co: str, dest: str) -> str:
        corps = html_mod.escape(co).replace("\n", "<br>")
        pj = (f'<span class="mp-pj">{ICONES["pj"]} {html_mod.escape(st.session_state.cv_nom)}</span>'
              if st.session_state.cv_bytes else "")
        exp = html_mod.escape(f"{cfg.get('nom','')} <{sender_email or '?'}>".strip())
        return (f'<div class="mail-prev"><div class="mp-head">'
                f'<div class="mp-row"><span>De</span><b>{exp}</b></div>'
                f'<div class="mp-row"><span>À</span><b>{html_mod.escape(dest)}</b></div>'
                f'<div class="mp-row"><span>Objet</span><b>{html_mod.escape(ob)}</b></div>{pj}'
                f'</div><div class="mp-body">{corps}</div></div>')

    # ══════════════════════════════════════════════════════════════════════════
    # ONGLET 1 — CONFIGURATION
    # ══════════════════════════════════════════════════════════════════════════
    if _sec == "01":

        # ── Gmail ────────────────────────────────────────────────────────────
        st.markdown(f'''
        <div class="s-hd">
          <div class="s-icon">{ICONES["mail"]}</div>
          <div><div class="s-title">Connexion Gmail</div>
          <div class="s-sub">Le compte qui enverra tes candidatures, connecté en toute sécurité</div></div>
        </div>''', unsafe_allow_html=True)

        gmail_mode = st.radio(
            "Méthode",
            ["Google OAuth (recommandé)", "Mot de passe d'application"],
            horizontal=True, key="gmail_mode",
            index=0 if not cfg.get("smtp_valid") else 1,
        )

        if gmail_mode == "Google OAuth (recommandé)":
            if not GOOGLE_OK:
                st.warning("Bibliothèques Google manquantes. Lance :")
                st.code("python -m pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client")
            elif cfg.get("gmail_connected"):
                email_co = cfg.get("gmail_email","")
                c1, c2 = st.columns([3,1])
                with c1:
                    st.success(f"Connecté avec **{email_co or 'ton compte Google'}**")
                with c2:
                    if st.button("Déconnecter", key="gmail_disco"):
                        for k in ("gmail_token","gmail_connected","gmail_email",
                                  "google_client_id","google_client_secret","gmail_oauth_error"):
                            cfg.pop(k, None)
                        sauver_cfg(cfg); st.rerun()
            else:
                # ── Afficher l'erreur OAuth si elle existe ──────────────────
                oauth_err = cfg.get("gmail_oauth_error","")
                if oauth_err:
                    st.error(f"Erreur de connexion : {oauth_err}")
                    if st.button("Effacer l'erreur et réessayer", key="clear_oauth_err"):
                        cfg_n = charger_cfg()
                        cfg_n.pop("gmail_oauth_error", None)
                        sauver_cfg(cfg_n); st.rerun()
                    st.markdown("---")

                c1, c2 = st.columns(2)
                with c1:
                    cid_v = st.text_input("Client ID Google",
                                          value=cfg.get("google_client_id",""),
                                          type="password",
                                          help="Google Cloud Console → Identifiants → OAuth 2.0",
                                          key="goog_cid")
                with c2:
                    csec_v = st.text_input("Client Secret Google",
                                           value=cfg.get("google_client_secret",""),
                                           type="password", key="goog_csec")

                if cid_v and csec_v:
                    cfg_tmp = charger_cfg()
                    cfg_tmp["google_client_id"]     = cid_v
                    cfg_tmp["google_client_secret"] = csec_v
                    cfg_tmp.pop("gmail_oauth_error", None)
                    sauver_cfg(cfg_tmp)
                    url = gmail_auth_url(cid_v, csec_v)
                    st.markdown(
                        f'<a class="gbtn" href="{url}" target="_self">'
                        f'{ICONES["mail"]} Se connecter avec Google</a>',
                        unsafe_allow_html=True)
                    st.caption("Clique sur le bouton → autorise → tu seras redirigé automatiquement ici.")
                else:
                    st.info("Renseigne ton Client ID et Client Secret pour afficher le bouton de connexion.")
                    with st.expander(":material/menu_book: Comment obtenir les identifiants Google (5 min)"):
                        st.markdown(
                            "**1.** Va sur [console.cloud.google.com](https://console.cloud.google.com)\n\n"
                            "**2.** Crée un projet → dans la barre de recherche tape **Gmail API** → Active-la\n\n"
                            "**3.** Menu **Identifiants** → **Créer des identifiants** → **ID client OAuth 2.0**\n\n"
                            "**4.** Type d'application : **Application Web**\n\n"
                            "**5.** URI de redirection autorisé → Ajoute exactement : `http://localhost:8501`\n\n"
                            "**6.** Copie le **Client ID** et le **Client Secret** dans les champs ci-dessus\n\n"
                            "> ⚠️ Si Google dit \"accès bloqué\", va dans **Écran de consentement OAuth** "
                            "et ajoute ton adresse Gmail comme **Utilisateur test**."
                        )

        else:  # SMTP / App password
            with st.expander("ℹ️ C'est quoi un mot de passe d'application ?", expanded=False):
                st.markdown(
                    "Un **mot de passe d'application** est un code de 16 caractères généré par Google, "
                    "**différent de ton mot de passe Gmail habituel**. Il permet à l'appli d'envoyer "
                    "des mails sans connaître ton vrai mot de passe.\n\n"
                    "**Prérequis** : la validation en 2 étapes doit être activée sur ton compte.\n\n"
                    "Génère-en un ici : [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) "
                    "→ choisis **Autre (nom personnalisé)** → tape \"Candidia\" → clique sur **Générer**."
                )

            c1, c2 = st.columns(2)
            with c1:
                gmail_v = st.text_input("Adresse Gmail", value=cfg.get("gmail",""),
                                        placeholder="toi@gmail.com", key="smtp_gmail")
            with c2:
                mdp_v = st.text_input("Mot de passe d'application (16 caractères)",
                                      value=cfg.get("mdp",""), type="password",
                                      help="Généré sur myaccount.google.com/apppasswords",
                                      key="smtp_mdp")

            smtp_valid = cfg.get("smtp_valid")
            smtp_msg   = cfg.get("smtp_msg","")

            col_btn, col_badge = st.columns([1, 3])
            with col_btn:
                if st.button("Tester la connexion", disabled=not (gmail_v and mdp_v),
                             key="test_smtp", type="primary"):
                    with st.spinner("Connexion à Gmail en cours…"):
                        ok, msg = valider_smtp(gmail_v, mdp_v)
                    cfg_n = charger_cfg()
                    cfg_n.update({"gmail": gmail_v, "mdp": mdp_v,
                                  "smtp_valid": ok, "smtp_msg": msg})
                    sauver_cfg(cfg_n); st.rerun()
            with col_badge:
                st.write("")
                st.markdown(
                    vbadge(smtp_valid, smtp_msg or "Connexion OK", smtp_msg or "Échec"),
                    unsafe_allow_html=True,
                )

            if smtp_valid is False:
                st.error(
                    f"**{smtp_msg}**\n\n"
                    "Causes fréquentes :\n"
                    "- Tu utilises ton mot de passe Gmail habituel → génère un mot de passe d'application\n"
                    "- La validation en 2 étapes n'est pas activée sur ton compte\n"
                    "- Le mot de passe a été copié avec des espaces (retire-les)"
                )


        # ── API Anthropic ─────────────────────────────────────────────────────
        st.divider()
        st.markdown(f'''
        <div class="s-hd">
          <div class="s-icon">{ICONES["cle"]}</div>
          <div><div class="s-title">API Anthropic</div>
          <div class="s-sub">La clé qui permet à l'agent de rédiger tes mails</div></div>
        </div>''', unsafe_allow_html=True)

        c1, c2, c3 = st.columns([3, 1, 2])
        with c1:
            api_key_v = st.text_input("Clé API", value=cfg.get("api_key",""),
                                      type="password",
                                      help="console.anthropic.com → API Keys", key="api_key_inp")
        with c2:
            st.write("")
            if st.button("Valider", disabled=not api_key_v, key="val_api", type="primary"):
                with st.spinner("Vérification…"):
                    ok, msg = valider_cle_anthropic(api_key_v)
                cfg_n = charger_cfg()
                cfg_n.update({"api_key": api_key_v, "api_key_valid": ok, "api_key_msg": msg})
                sauver_cfg(cfg_n); st.rerun()
        with c3:
            st.write("")
            api_valid = cfg.get("api_key_valid")
            api_msg   = cfg.get("api_key_msg","")
            st.markdown(
                vbadge(api_valid, api_msg or "Clé valide", api_msg or "Clé invalide"),
                unsafe_allow_html=True,
            )


        # ── Préférences ───────────────────────────────────────────────────────
        st.divider()
        st.markdown(f'''
        <div class="s-hd">
          <div class="s-icon">{ICONES["reglages"]}</div>
          <div><div class="s-title">Préférences</div>
          <div class="s-sub">Ton identité d'envoi, le modèle de l'agent et le rythme entre deux mails</div></div>
        </div>''', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            nom_v = st.text_input("Ton nom complet", value=cfg.get("nom",""),
                                  placeholder="Prénom Nom", key="pref_nom")
        with c2:
            modele_v = st.selectbox("Modèle Claude", MODELES,
                                    index=MODELES.index(cfg.get("modele", MODELES[0])),
                                    key="pref_modele")
        with c3:
            delai_v = st.slider("Pause entre envois (s)", 30, 180,
                                cfg.get("delai", 60), key="pref_delai")

        if st.session_state.pop("_flash_prefs", False):
            st.success("Préférences sauvegardées !")
        if st.button("Sauvegarder les préférences", key="save_prefs", icon=":material/save:"):
            cfg_n = charger_cfg()
            cfg_n.update({"nom": nom_v, "modele": modele_v, "delai": delai_v})
            sauver_cfg(cfg_n)
            st.session_state["_flash_prefs"] = True
            st.rerun()


    # ══════════════════════════════════════════════════════════════════════════
    # ONGLET 2 — CONTACTS & CV
    # ══════════════════════════════════════════════════════════════════════════
    if _sec == "02":
        if not config_ok:
            st.markdown(lock_msg(
                "Configuration requise",
                "Valide ta connexion Gmail et ta clé Anthropic dans l'onglet 01 avant de continuer.",
            ), unsafe_allow_html=True)
        else:
            col_csv, col_cv = st.columns(2, gap="large")

            with col_csv:
                st.markdown(f"""
                <div class="s-hd">
                  <div class="s-icon">{ICONES["dossier"]}</div>
                  <div><div class="s-title">Fichier de contacts</div>
                  <div class="s-sub">CSV · colonnes : prenom, nom, email, entreprise, poste, note</div></div>
                </div>""", unsafe_allow_html=True)
                up_csv = st.file_uploader("Dépose ton fichier CSV", type="csv", key="up_csv")
                if up_csv:
                    data = up_csv.getvalue()   # robuste : read() peut renvoyer vide après un rerun
                    h = hashlib.md5(data).hexdigest()
                    if h != st.session_state.csv_hash:
                        try:
                            ctcs, dbl, inval = analyser_csv(data)
                            st.session_state.contacts   = ctcs
                            st.session_state.csv_hash   = h
                            st.session_state.brouillons = []
                            st.session_state.csv_report = (dbl, inval)
                        except Exception as e:
                            st.error(f"Erreur CSV : {e}")
                if st.session_state.contacts:
                    faits    = deja_envoyes()
                    restants = [c for c in st.session_state.contacts if c["email"].lower() not in faits]
                    st.success(f"**{len(st.session_state.contacts)}** contacts · **{len(restants)}** à contacter")
                    dbl, inval = st.session_state.get("csv_report", (0, 0))
                    if dbl or inval:
                        st.caption(f"Nettoyage automatique : {dbl} doublon(s) ignoré(s) · {inval} ligne(s) sans email valide écartée(s)")
                    else:
                        st.caption("Aperçu masqué : tes contacts sont chargés et prêts.")
                else:
                    st.info("ℹ️ Seule la colonne `email` est obligatoire. La colonne `note` aide Claude à personnaliser l'accroche.")

            with col_cv:
                st.markdown(f"""
                <div class="s-hd">
                  <div class="s-icon">{ICONES["document"]}</div>
                  <div><div class="s-title">Ton CV</div>
                  <div class="s-sub">Joint automatiquement à chaque mail (PDF, Word)</div></div>
                </div>""", unsafe_allow_html=True)
                up_cv = st.file_uploader("Dépose ton CV", type=["pdf","doc","docx"], key="up_cv")
                if up_cv:
                    data = up_cv.getvalue()   # robuste : read() peut renvoyer vide après un rerun
                    h = hashlib.md5(data).hexdigest()
                    if h != st.session_state.cv_hash:
                        st.session_state.cv_bytes = data
                        st.session_state.cv_nom   = up_cv.name
                        st.session_state.cv_hash  = h
                if st.session_state.cv_bytes:
                    taille = len(st.session_state.cv_bytes) // 1024
                    st.success(f"**{st.session_state.cv_nom}** ({taille} Ko) prêt à joindre")
                else:
                    st.warning("Sans CV, les mails partiront sans pièce jointe.")

            st.divider()
            st.markdown(f"""
            <div class="s-hd">
              <div class="s-icon">{ICONES["profil"]}</div>
              <div><div class="s-title">Ton profil</div>
              <div class="s-sub">Ce que l'agent lit pour rédiger. Plus c'est concret, meilleurs sont les mails</div></div>
            </div>""", unsafe_allow_html=True)
            if PROFIL_F.exists():
                profil_defaut = PROFIL_F.read_text("utf-8")
            else:
                profil_defaut = (
                    "Je m'appelle Prénom Nom. Je termine en septembre 2026 une alternance de "
                    "[ton métier] chez [entreprise], dans le cadre de [ta formation].\n\n"
                    "Ce que je recherche : un CDI à partir de septembre 2026, sur des missions de "
                    "[type de poste].\n\n"
                    "Compétences principales : [ex : Python, SQL, Power BI…]\n\n"
                    "Réalisations concrètes en alternance :\n"
                    "- [ex : automatisation d'un reporting → 3h/semaine gagnées]\n\n"
                    "Mobilité : [ex : Île-de-France / remote]\n\n"
                    "Signature : Prénom Nom · 06 XX XX XX XX · linkedin.com/in/ton-profil"
                )
            profil = st.text_area("Profil", value=profil_defaut, height=240,
                                  key="profil_text", label_visibility="collapsed")
            if st.session_state.pop("_flash_profil", False):
                st.success("Profil sauvegardé et validé !")
            if st.button("Sauvegarder le profil", key="save_profil", icon=":material/save:"):
                txt = profil.strip()
                if not txt or "Prénom Nom" in txt[:40] or "[ton métier]" in txt:
                    st.error("Personnalise ton profil avant de l'enregistrer (le gabarit n'est pas valide).")
                else:
                    PROFIL_F.write_text(profil, "utf-8")
                    st.session_state["profil_valide"] = True
                    st.session_state["_flash_profil"] = True
                    st.rerun()

            # ── Validation explicite de l'étape 02 ───────────────────────────
            st.divider()
            if sec2_done:
                st.success("Étape Contacts & CV validée. Tu peux passer à la rédaction.")
            else:
                manque = []
                if not contacts_loaded: manque.append("charger ton fichier de contacts")
                if not st.session_state.get("profil_valide"): manque.append("sauvegarder ton profil")
                if manque:
                    st.info("Pour valider cette étape : " + " et ".join(manque) + ".")
            st.markdown("""
            <style>
            @keyframes cd-glow2 { 0%,100%{box-shadow:0 0 0 0 rgba(31,212,122,.45)} 50%{box-shadow:0 0 0 10px rgba(31,212,122,0)} }
            .st-key-valider_sec2 button { background:linear-gradient(135deg,#1FD47A,#19B86A) !important;
              color:#04140C !important; border:none !important; font-weight:700 !important;
              animation:cd-glow2 1.6s ease-in-out infinite !important; }
            .st-key-valider_sec2 button:hover { filter:brightness(1.05) !important; }
            </style>
            """, unsafe_allow_html=True)
            if st.button("Valider l'étape · Passer à la rédaction", icon=":material/check_circle:",
                         key="valider_sec2", type="primary", use_container_width=True,
                         disabled=not sec2_ready):
                st.session_state["sec2_valide"] = True
                st.session_state["_sec"] = "03"
                st.session_state["_celebrate"] = "Rédiger"
                st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # ONGLET 3 — RÉDIGER
    # ══════════════════════════════════════════════════════════════════════════
    if _sec == "03":
        if not config_ok:
            st.markdown(lock_msg(
                "Configuration requise",
                "Valide d'abord ta connexion Gmail et ta clé API dans l'onglet 01.",
            ), unsafe_allow_html=True)
        elif not sec2_done:
            st.markdown(lock_msg(
                "Étape Contacts & CV requise",
                "Dans l'onglet 02 : charge tes contacts, ton CV, sauvegarde ton profil puis clique sur « Valider l'étape ».",
            ), unsafe_allow_html=True)
        else:
            api_key  = cfg.get("api_key","")
            modele_c = cfg.get("modele", MODELES[0])
            faits     = deja_envoyes()
            a_traiter = [c for c in st.session_state.contacts if c["email"].lower() not in faits]

            if not a_traiter:
                st.success("Tous les contacts ont déjà été contactés !")
            else:
                # ── Style de rédaction ────────────────────────────────────────
                s1, s2 = st.columns(2)
                with s1:
                    ton_sel = st.selectbox(":material/graphic_eq: Ton du mail", list(TONS.keys()),
                                           index=list(TONS.keys()).index(cfg.get("ton", "Professionnel sobre"))
                                           if cfg.get("ton") in TONS else 0, key="ton_gen")
                with s2:
                    long_sel = st.selectbox(":material/straighten: Longueur", list(LONGUEURS.keys()),
                                            index=list(LONGUEURS.keys()).index(cfg.get("longueur"))
                                            if cfg.get("longueur") in LONGUEURS else 1, key="long_gen")
                with st.expander(":material/tune: Affiner le style (optionnel)"):
                    consigne_glob = st.text_area(
                        "Consigne appliquée à TOUS les mails générés",
                        value=cfg.get("consigne_globale", ""),
                        placeholder="Ex : insiste sur mon expérience SOC · évite le mot « opportunité » · tutoiement interdit…",
                        height=80, key="consigne_glob")

                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.markdown(
                        f'<p style="font-size:.87rem;color:var(--tx-2);margin:.4rem 0 0;font-family:Inter,sans-serif">'
                        f'<strong style="color:var(--tx)">{len(a_traiter)}</strong> en attente · '
                        f'<strong style="color:var(--ok)">{len(faits)}</strong> déjà contacté(s)</p>',
                        unsafe_allow_html=True,
                    )
                with c2:
                    maxg = len(a_traiter)
                    if st.session_state.get("nb_gen", 0) > maxg:
                        st.session_state["nb_gen"] = maxg   # éviter valeur hors bornes
                    nb = st.number_input("À générer", 1, maxg,
                                         min(5, maxg), step=1, key="nb_gen")
                with c3:
                    st.write("")
                    go = st.button("Générer", type="primary", use_container_width=True, icon=":material/auto_awesome:")

                if go:
                    profil_actuel = charger_profil()
                    if not profil_enregistre():
                        st.error("Sauvegarde d'abord un profil personnalisé dans l'onglet 02.")
                    else:
                        # mémoriser les préférences de style
                        cfg_s = charger_cfg()
                        cfg_s.update({"ton": ton_sel, "longueur": long_sel,
                                      "consigne_globale": st.session_state.get("consigne_glob","")})
                        sauver_cfg(cfg_s)
                        sel = a_traiter[:int(nb)]
                        st.session_state.brouillons = []
                        barre = st.progress(0)
                        info  = st.empty()
                        for i, c in enumerate(sel):
                            info.caption(f"Rédaction {i+1}/{len(sel)} · {c['email']} ({c['entreprise'] or '?'})…")
                            barre.progress((i + 1) / len(sel))
                            try:
                                ob, co, usage = generer_mail(
                                    api_key, modele_c, profil_actuel, c,
                                    ton=ton_sel, longueur=long_sel,
                                    consigne=st.session_state.get("consigne_glob",""))
                                st.session_state.tok_in  += usage["in"]
                                st.session_state.tok_out += usage["out"]
                                persister_cout(usage, modele_c)
                                st.session_state.brouillons.append({"c":c,"ob":ob,"co":co,"ok":True})
                            except Exception as e:
                                st.session_state.brouillons.append({"c":c,"ob":"","co":str(e),"ok":False})
                        barre.empty(); info.empty()
                        nb_ok = sum(1 for b in st.session_state.brouillons if b["ok"])
                        st.success(f"{nb_ok} brouillon(s) générés. Relis et modifie avant d'envoyer.")
                        st.toast(f"{nb_ok} mail(s) rédigé(s)", icon=":material/auto_awesome:")

            if st.session_state.brouillons:
                st.divider()
                # Recalcul à partir de l'état courant : sinon le bouton n'apparaît
                # qu'au rerun suivant (drafts_ok du haut de page est obsolète après génération).
                drafts_pret = any(b.get("ok") for b in st.session_state.brouillons)
                st.markdown(
                    '<p style="font-size:.9rem;font-weight:700;color:var(--tx);margin:0 0 .75rem;'
                    'font-family:Inter,sans-serif">Tes brouillons, à relire et modifier librement :</p>',
                    unsafe_allow_html=True,
                )
                for i, b in enumerate(st.session_state.brouillons):
                    c    = b["c"]
                    icon = "✓" if b["ok"] else "✗"
                    label = f"{icon}  {c['email']}  ·  {c['entreprise'] or '(entreprise ?)'}"
                    with st.expander(label, expanded=(i == 0 and b["ok"])):
                        if not b["ok"]:
                            st.error(f"Erreur : {b['co']}"); continue
                        t_edit, t_prev = st.tabs([":material/edit: Éditer", ":material/visibility: Aperçu"])
                        with t_edit:
                            st.text_input("Objet", value=b["ob"], key=f"ob_{i}")
                            st.text_area("Corps du mail", value=b["co"], height=260, key=f"co_{i}")
                            # Persister les éditions (survit au changement de section)
                            b["ob"] = st.session_state.get(f"ob_{i}", b["ob"])
                            b["co"] = st.session_state.get(f"co_{i}", b["co"])
                            nb_mots = len(b["co"].split())
                            sc, conseils = score_brouillon(b["ob"], b["co"], c)
                            coul = "#1FD47A" if sc >= 80 else ("#FFB244" if sc >= 60 else "#FF6B6B")
                            st.markdown(
                                f'<div style="display:flex;align-items:center;gap:10px;margin:.2rem 0 .4rem;'
                                f'font-family:Inter,sans-serif;font-size:.78rem;color:var(--tx-2)">'
                                f'<span style="font-weight:800;color:{coul};border:1px solid {coul}55;'
                                f'border-radius:99px;padding:2px 10px;background:{coul}14">Qualité {sc}%</span>'
                                f'<span>{nb_mots} mots · {max(1, round(nb_mots/220*60))} s de lecture</span></div>',
                                unsafe_allow_html=True)
                            if conseils:
                                st.caption("Conseils : " + " ".join(conseils))
                            rc1, rc2 = st.columns([3, 1])
                            with rc1:
                                consigne_i = st.text_input(
                                    "Consigne de régénération (optionnel)",
                                    placeholder="Ex : plus court · insiste sur le SOC · accroche moins formelle…",
                                    key=f"cons_{i}", label_visibility="collapsed")
                            with rc2:
                                regen = st.button("Régénérer", key=f"regen_{i}", use_container_width=True, icon=":material/refresh:")
                            if regen:
                                profil_actuel = charger_profil()
                                with st.spinner("Rédaction…"):
                                    try:
                                        ob, co, usage = generer_mail(
                                            api_key, modele_c, profil_actuel, c,
                                            ton=st.session_state.get("ton_gen", cfg.get("ton", "Professionnel sobre")),
                                            longueur=st.session_state.get("long_gen", cfg.get("longueur", "Standard (120–180 mots)")),
                                            consigne=consigne_i or st.session_state.get("consigne_glob",""))
                                        st.session_state.tok_in  += usage["in"]
                                        st.session_state.tok_out += usage["out"]
                                        persister_cout(usage, modele_c)
                                        st.session_state.brouillons[i] = {"c":c,"ob":ob,"co":co,"ok":True}
                                        st.session_state.pop(f"ob_{i}", None)
                                        st.session_state.pop(f"co_{i}", None)
                                        st.rerun()
                                    except Exception as e:
                                        st.error(str(e))
                        with t_prev:
                            st.markdown(apercu_mail_html(b["ob"], b["co"], c["email"]),
                                        unsafe_allow_html=True)

                if drafts_pret:
                    st.divider()
                    if sec3_done:
                        st.success("Brouillons confirmés. L'étape Envoi est débloquée.")
                    st.markdown("""
                    <style>
                    @keyframes cd-glow { 0%,100%{box-shadow:0 0 0 0 rgba(31,212,122,.45)} 50%{box-shadow:0 0 0 10px rgba(31,212,122,0)} }
                    .st-key-go_send button {
                      background:linear-gradient(135deg,#1FD47A,#19B86A) !important;
                      color:#04140C !important; border:none !important; font-weight:700 !important;
                      animation:cd-glow 1.6s ease-in-out infinite !important;
                    }
                    .st-key-go_send button:hover { filter:brightness(1.05) !important; }
                    </style>
                    """, unsafe_allow_html=True)
                    if st.button("Confirmer les brouillons · Passer à l'envoi", icon=":material/check_circle:",
                                 key="go_send", type="primary", use_container_width=True):
                        st.session_state["brouillons_valides"] = True
                        st.session_state["_sec"] = "04"
                        st.session_state["_celebrate"] = "Envoyer"
                        st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # ONGLET 4 — ENVOYER
    # ══════════════════════════════════════════════════════════════════════════
    if _sec == "04":
        if not sec3_done:
            st.markdown(lock_msg(
                "Confirmation requise",
                "Dans l'onglet 03 : génère tes brouillons puis clique sur « Confirmer les brouillons ».",
            ), unsafe_allow_html=True)
        else:
            nom_s   = cfg.get("nom","")
            delai_s = cfg.get("delai", 60)
            bons = [b for b in st.session_state.brouillons if b.get("ok")]

            if not st.session_state.cv_bytes:
                st.warning("Aucun CV chargé : les mails partiront sans pièce jointe.")

            st.markdown(
                f'<div class="s-hd"><div class="s-icon">{ICONES["envoyer"]}</div>'
                f'<div><div class="s-title">{len(bons)} mail(s) prêt(s) à envoyer</div>'
                f'<div class="s-sub">Depuis <strong>{sender_email or "?"}</strong>'
                f' · pause de <strong>{delai_s}s</strong> entre chaque envoi</div></div></div>',
                unsafe_allow_html=True,
            )

            with st.expander(":material/list_alt: Récapitulatif des envois", expanded=True):
                for b in bons:
                    st.markdown(f"- `{b['c']['email']}` · **{b['c']['entreprise'] or '?'}** — *{b['ob']}*")

            if len(bons) > 1:
                tot = (len(bons) - 1) * delai_s
                st.caption(f"Durée estimée : ~{tot//60} min {tot%60:02d} s")
            st.caption("Conseil : le meilleur créneau d'envoi va du mardi au jeudi, entre 8h et 10h. Les recruteurs lisent leurs mails en début de journée.")

            # ── Mail de test : recevoir le 1er brouillon dans SA boîte ───────
            tc1, tc2 = st.columns([1, 2])
            with tc1:
                if st.button("M'envoyer un test", use_container_width=True, icon=":material/forward_to_inbox:",
                             disabled=not (bons and sender_email),
                             help="Reçois le 1er brouillon dans ta propre boîte pour vérifier le rendu (PJ comprise)."):
                    try:
                        b0 = bons[0]
                        moi = dict(b0["c"]); moi["email"] = sender_email
                        send_mail(cfg, nom_s, moi, f"[TEST] {b0['ob']}", b0["co"],
                                  st.session_state.cv_bytes, st.session_state.cv_nom)
                        st.toast(f"Mail de test envoyé à {sender_email}", icon=":material/mark_email_read:")
                    except Exception as e:
                        st.error(f"Échec du test : {e}")
            with tc2:
                st.caption("Le test reprend le 1er brouillon (objet préfixé [TEST]). Il n'est pas compté dans l'historique.")

            st.divider()
            if st.button(f"Envoyer les {len(bons)} mails", type="primary", use_container_width=True, icon=":material/send:"):
                barre, zone = st.progress(0), st.empty()
                logs, erreurs = [], 0
                for j, b in enumerate(bons):
                    ob, co = b["ob"], b["co"]
                    barre.progress((j + 1) / len(bons),
                                   text=f"Envoi {j+1}/{len(bons)} → {b['c']['email']}…")
                    try:
                        send_mail(cfg, nom_s, b["c"], ob, co,
                                  st.session_state.cv_bytes, st.session_state.cv_nom)
                        noter_envoi(b["c"], ob)
                        logs.append(f"✓ `{b['c']['email']}` envoyé")
                    except Exception as e:
                        logs.append(f"✗ `{b['c']['email']}` erreur : {e}")
                        erreurs += 1
                    zone.markdown("\n".join(logs))
                    if j < len(bons) - 1:
                        time.sleep(delai_s)
                barre.empty()
                st.session_state.brouillons = []
                st.session_state["brouillons_valides"] = False
                if erreurs == 0:
                    st.success("Tous les mails ont été envoyés !")
                    st.balloons()
                else:
                    st.warning(f"Terminé avec {erreurs} erreur(s), voir le détail ci-dessus.")

    # ══════════════════════════════════════════════════════════════════════════
    # PAGE TABLEAU DE BORD (statistiques, pipeline, coach, documents, historique)
    # ══════════════════════════════════════════════════════════════════════════
    if _sec == "05":
        hist = historique_envois()
        statuts = charger_statuts()

        # ── Statistiques ─────────────────────────────────────────────────────
        maintenant = time.time()
        envois_7j  = sum(1 for h in hist if h["ts"] > maintenant - 7 * 86400)
        entreprises = len({h["entreprise"].strip().lower() for h in hist if h["entreprise"].strip()})
        jours_actifs = len({h["date"][:10] for h in hist if h["date"]})
        uniq_emails = {h["email"] for h in hist if h["email"]}
        repondus    = sum(1 for e in uniq_emails
                          if statuts.get(e, STATUTS[0]) in (STATUTS[1], STATUTS[2]))
        entretiens  = sum(1 for e in uniq_emails if statuts.get(e) == STATUTS[2])
        taux = round(repondus / len(uniq_emails) * 100) if uniq_emails else 0
        st.markdown(f"""
        <div class="mini-grid">
          <div class="mini-card hl"><div class="v">{len(hist)}</div><div class="l">Mails envoyés</div></div>
          <div class="mini-card"><div class="v">{envois_7j}</div><div class="l">Ces 7 derniers jours</div></div>
          <div class="mini-card"><div class="v">{entreprises}</div><div class="l">Entreprises touchées</div></div>
          <div class="mini-card hl"><div class="v">{taux}%</div><div class="l">Taux de réponse</div></div>
          <div class="mini-card"><div class="v">{entretiens}</div><div class="l">Entretiens décrochés</div></div>
          <div class="mini-card"><div class="v">{jours_actifs}</div><div class="l">Jours actifs</div></div>
        </div>""", unsafe_allow_html=True)

        # ── Objectif hebdomadaire ────────────────────────────────────────────
        obj = int(cfg.get("objectif_hebdo", 10))
        pct_obj = min(100, round(envois_7j / obj * 100)) if obj else 0
        atteint = envois_7j >= obj
        og1, og2 = st.columns([5, 1])
        with og1:
            st.markdown(f"""
            <div class="goal-wrap">
              <div class="goal-top">
                <span>Objectif hebdo : <b>{envois_7j}/{obj}</b> candidatures</span>
                <span class="goal-pct">{'Objectif atteint' if atteint else f'{pct_obj}%'}</span>
              </div>
              <div class="goal-track"><i style="width:{pct_obj}%"></i></div>
            </div>""", unsafe_allow_html=True)
        with og2:
            with st.popover(":material/settings:", use_container_width=True):
                nv = st.number_input("Objectif / semaine", 1, 100, obj, key="obj_in")
                if st.button("Enregistrer", key="obj_save", use_container_width=True):
                    cfg_o = charger_cfg(); cfg_o["objectif_hebdo"] = int(nv); sauver_cfg(cfg_o)
                    st.rerun()

        # ── Plan de la semaine ───────────────────────────────────────────────
        reste_obj = max(0, obj - envois_7j)
        if reste_obj:
            dispo = len([c for c in st.session_state.contacts
                         if c["email"].lower() not in {h["email"] for h in hist}])
            msg = (f"Pour tenir ton objectif : encore {reste_obj} candidature(s) cette semaine."
                   + (f" Tu as {dispo} contact(s) chargés non sollicités, prêts dans l'onglet Rédiger." if dispo else
                      " Charge de nouveaux contacts dans l'onglet 02 pour continuer."))
            st.caption(msg)

        # ── Activité 14 jours (graphique néon) ───────────────────────────────
        from collections import Counter
        compteur = Counter(h["date"][:10] for h in hist if h["date"])
        jours = [time.strftime("%Y-%m-%d", time.localtime(maintenant - 86400 * i))
                 for i in range(13, -1, -1)]
        mx = max([compteur.get(j, 0) for j in jours] + [1])
        barres = "".join(
            f'<div class="nbar{" zero" if compteur.get(j,0)==0 else ""}">'
            f'{f"<b>{compteur.get(j,0)}</b>" if compteur.get(j,0) else ""}'
            f'<i style="height:{max(int(compteur.get(j,0)/mx*78),2)}%"></i>'
            f'<small>{j[8:10]}/{j[5:7]}</small></div>'
            for j in jours)
        st.markdown(
            '<p style="font-size:.8rem;font-weight:700;color:var(--tx-2);margin:4px 0 8px;'
            'font-family:Inter,sans-serif;letter-spacing:.05em;text-transform:uppercase">'
            f'{ICONES["eclair"]} Activité · 14 derniers jours</p>'
            f'<div class="nchart">{barres}</div>', unsafe_allow_html=True)

        # ── Pipeline & statuts ───────────────────────────────────────────────
        st.divider()
        st.markdown(f"""
        <div class="s-hd">
          <div class="s-icon">{ICONES["cible"]}</div>
          <div><div class="s-title">Pipeline des candidatures</div>
          <div class="s-sub">Note les réponses reçues : le taux de réponse et les entretiens se mettent à jour automatiquement</div></div>
        </div>""", unsafe_allow_html=True)
        if uniq_emails:
            # dernier envoi + entreprise par contact
            infos = {}
            for h in hist:                      # récent → ancien
                if h["email"] and h["email"] not in infos:
                    infos[h["email"]] = h
            filtre_p = st.text_input("Filtrer le pipeline", placeholder="email ou entreprise…",
                                     key="pipe_filtre", label_visibility="collapsed")
            fp = filtre_p.strip().lower()
            visibles = [e for e in sorted(infos, key=lambda e: -infos[e]["ts"])
                        if not fp or fp in e or fp in infos[e]["entreprise"].lower()][:20]
            for e in visibles:
                pc1, pc2, pc3 = st.columns([3, 2, 2])
                with pc1:
                    st.markdown(f"<div style='padding-top:.55rem;font-family:Inter,sans-serif;"
                                f"font-size:.85rem;color:var(--tx)'>{e}</div>", unsafe_allow_html=True)
                with pc2:
                    st.markdown(f"<div style='padding-top:.55rem;font-family:Inter,sans-serif;"
                                f"font-size:.82rem;color:var(--tx-2)'>{infos[e]['entreprise'] or '?'} · {infos[e]['date'][:10]}</div>",
                                unsafe_allow_html=True)
                with pc3:
                    cur = statuts.get(e, STATUTS[0])
                    nv = st.selectbox("Statut", STATUTS,
                                      index=STATUTS.index(cur) if cur in STATUTS else 0,
                                      key=f"stx_{e}", label_visibility="collapsed")
                    if nv != cur:
                        statuts[e] = nv
                        sauver_statuts(statuts)
                        st.rerun()
            if len(infos) > 20:
                st.caption(f"{len(infos) - 20} autre(s) contact(s) — utilise le filtre pour les retrouver.")

        # ── Coach entretien ──────────────────────────────────────────────────
        st.divider()
        st.markdown(f"""
        <div class="s-hd">
          <div class="s-icon">{ICONES["micro"]}</div>
          <div><div class="s-title">Coach entretien</div>
          <div class="s-sub">Un entretien décroché ? L'agent prépare ta fiche : pitch 30 s, questions probables, questions à poser</div></div>
        </div>""", unsafe_allow_html=True)
        toutes_ent = sorted({h["entreprise"].strip() for h in hist if h["entreprise"].strip()}
                            | {c["entreprise"].strip() for c in st.session_state.contacts
                               if c["entreprise"].strip()})
        if toutes_ent:
            cc1, cc2 = st.columns([3, 1])
            with cc1:
                ent_sel = st.selectbox("Entreprise", toutes_ent, key="coach_ent",
                                       label_visibility="collapsed")
            with cc2:
                go_fiche = st.button("Préparer ma fiche", type="primary", icon=":material/mic:",
                                     use_container_width=True,
                                     disabled=not (api_ok and profil_enregistre()),
                                     help="Nécessite : clé API validée + profil sauvegardé")
            if go_fiche:
                contact_e = next((c for c in st.session_state.contacts
                                  if c["entreprise"].strip() == ent_sel), None)
                with st.spinner(f"Préparation de la fiche {ent_sel}…"):
                    try:
                        fiche, usage = generer_fiche_entretien(
                            cfg.get("api_key",""), modele_c, charger_profil(),
                            ent_sel, contact_e)
                        st.session_state.tok_in  += usage["in"]
                        st.session_state.tok_out += usage["out"]
                        persister_cout(usage, modele_c)
                        st.session_state[f"fiche_{ent_sel}"] = fiche
                    except Exception as e:
                        st.error(f"Échec : {e}")
            fiche = st.session_state.get(f"fiche_{ent_sel}")
            if fiche:
                with st.container(border=True):
                    st.markdown(fiche)
                st.download_button("Télécharger la fiche (.md)", icon=":material/download:", data=fiche.encode("utf-8"),
                                   file_name=f"fiche_entretien_{ent_sel}.md", mime="text/markdown")
        else:
            st.caption("Charge des contacts ou envoie des candidatures pour utiliser le coach.")

        # ── Lettre de motivation ─────────────────────────────────────────────
        st.divider()
        st.markdown(f"""
        <div class="s-hd">
          <div class="s-icon">{ICONES["lettre"]}</div>
          <div><div class="s-title">Lettre de motivation</div>
          <div class="s-sub">L'agent rédige une lettre complète à partir de ton profil, prête à joindre ou à coller</div></div>
        </div>""", unsafe_allow_html=True)
        if toutes_ent:
            lm1, lm2, lm3 = st.columns([2, 2, 1])
            with lm1:
                lm_ent = st.selectbox("Entreprise", toutes_ent, key="lm_ent",
                                      label_visibility="collapsed")
            with lm2:
                lm_poste = st.text_input("Poste visé", placeholder="Poste visé (optionnel)",
                                         key="lm_poste", label_visibility="collapsed")
            with lm3:
                go_lm = st.button("Rédiger", type="primary", icon=":material/edit_note:",
                                  use_container_width=True,
                                  disabled=not (api_ok and profil_enregistre()),
                                  help="Nécessite : clé API validée + profil sauvegardé")
            if go_lm:
                contact_lm = next((c for c in st.session_state.contacts
                                   if c["entreprise"].strip() == lm_ent), None)
                with st.spinner(f"Rédaction de la lettre pour {lm_ent}…"):
                    try:
                        lettre, usage = generer_lettre_motivation(
                            cfg.get("api_key",""), modele_c, charger_profil(),
                            lm_ent, lm_poste, contact_lm)
                        st.session_state.tok_in  += usage["in"]
                        st.session_state.tok_out += usage["out"]
                        persister_cout(usage, modele_c)
                        st.session_state[f"lm_{lm_ent}"] = lettre
                    except Exception as e:
                        st.error(f"Échec : {e}")
            lettre = st.session_state.get(f"lm_{lm_ent}")
            if lettre:
                st.text_area("Lettre générée", value=lettre, height=320, key=f"lm_txt_{lm_ent}")
                st.download_button("Télécharger la lettre (.txt)", icon=":material/download:",
                                   data=st.session_state.get(f"lm_txt_{lm_ent}", lettre).encode("utf-8"),
                                   file_name=f"lettre_motivation_{lm_ent}.txt", mime="text/plain")
        else:
            st.caption("Charge des contacts pour générer une lettre ciblée.")

        # ── Historique ───────────────────────────────────────────────────────
        st.divider()
        st.markdown(f"""
        <div class="s-hd">
          <div class="s-icon">{ICONES["histo"]}</div>
          <div><div class="s-title">Historique des envois</div>
          <div class="s-sub">Recherche, consulte et exporte tout ce que l'agent a envoyé</div></div>
        </div>""", unsafe_allow_html=True)
        hc1, hc2 = st.columns([3, 1])
        with hc1:
            filtre = st.text_input("Rechercher", placeholder="email, entreprise ou objet…",
                                   key="hist_filtre", label_visibility="collapsed")
        with hc2:
            if ENVOYES_F.exists():
                st.download_button("Exporter (CSV)", icon=":material/download:", data=ENVOYES_F.read_bytes(),
                                   file_name="historique_envois.csv", mime="text/csv",
                                   use_container_width=True)
        if hist:
            f = filtre.strip().lower()
            vis = [h for h in hist
                   if not f or f in h["email"] or f in h["entreprise"].lower()
                   or f in h["objet"].lower()][:100]
            st.dataframe(
                [{"Date": h["date"], "Email": h["email"],
                  "Entreprise": h["entreprise"], "Objet": h["objet"]} for h in vis],
                use_container_width=True, hide_index=True, height=320)
            if f and not vis:
                st.caption("Aucun résultat pour cette recherche.")
        else:
            st.info("Aucun envoi pour le moment — l'historique se remplira au fil de tes candidatures.")


def main():
    try:
        from PIL import Image
        _icon = Image.open(DIR / "Candidia_logo.png")
    except Exception:
        _icon = "✉️"
    st.set_page_config(
        page_title="Candidia · Candidatures Spontanées",
        page_icon=_icon, layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()
    components.html(NO_AUTOCOMPLETE_JS, height=0)

    if not st.session_state.get("_splash_done"):
        st.session_state["_splash_done"] = True
        st.markdown(SPLASH_HTML, unsafe_allow_html=True)

    params = st.query_params
    if "code" in params:
        cfg_cb = charger_cfg()
        if not cfg_cb.get("gmail_connected"):
            if not GOOGLE_OK:
                cfg_cb["gmail_oauth_error"] = (
                    "Bibliothèques Google non installées. Lance : "
                    "python -m pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client"
                )
            else:
                client_id = cfg_cb.get("google_client_id", "")
                client_secret = cfg_cb.get("google_client_secret", "")
                if not client_id or not client_secret:
                    cfg_cb["gmail_oauth_error"] = "Client ID ou Client Secret manquant."
                else:
                    try:
                        token = gmail_exchange_code(client_id, client_secret, params["code"])
                        try:
                            email = gmail_get_user_email(token)
                        except Exception:
                            email = ""
                        token["email"] = email
                        cfg_cb["gmail_token"] = token
                        cfg_cb["gmail_connected"] = True
                        cfg_cb["gmail_email"] = email
                        cfg_cb.pop("gmail_oauth_error", None)
                    except Exception as erreur:
                        cfg_cb["gmail_oauth_error"] = str(erreur)
            sauver_cfg(cfg_cb)
        st.query_params.clear()
        st.rerun()

    cfg = charger_cfg()
    st.markdown(design_css(), unsafe_allow_html=True)
    details = charger_profil_details()
    gmail_ok = bool(cfg.get("gmail_connected"))
    api_ok = bool(cfg.get("api_key_valid") and cfg.get("api_key"))
    config_ok = gmail_ok and api_ok and bool(cfg.get("modele", MODELES[0])) and bool(cfg.get("delai", 60))
    profile_ok, profile_missing = profil_complet()
    app_ready = config_ok and profile_ok
    st.session_state["profil_valide"] = profile_ok
    sender_email = cfg.get("gmail_email") if cfg.get("gmail_connected") else cfg.get("gmail", "")
    sender_name = " ".join(x for x in [details.get("prenom", ""), details.get("nom", "")] if x).strip() or cfg.get("nom", "")

    legacy_map = {"01": "configuration", "02": "candidature", "03": "candidature", "04": "candidature", "05": "dashboard"}
    if st.session_state.get("_sec") in legacy_map:
        st.session_state["_sec"] = legacy_map[st.session_state["_sec"]]
    if st.session_state.get("_sec") not in {
        "configuration", "profil", "candidature", "relance", "dashboard",
        "outils", "database", "billing", "logout",
    }:
        st.session_state["_sec"] = "dashboard"

    if st.session_state.get("_prev_sec") != st.session_state["_sec"]:
        st.session_state["_prev_sec"] = st.session_state["_sec"]
        components.html("""<script>
          try {
            const doc = window.parent.document;
            const main = doc.querySelector('[data-testid="stMain"]') || doc.scrollingElement;
            if (main) main.scrollTo({top: 0, behavior: 'smooth'});
          } catch(e) {}
        </script>""", height=0)

    def page_header(kicker: str, title: str, subtitle: str):
        st.markdown(f"""
        <div class="dash-head">
          <p class="page-kicker">{html_mod.escape(kicker)}</p>
          <h1 class="dash-title">{title}</h1>
          <p class="dash-sub">{html_mod.escape(subtitle)}</p>
        </div>""", unsafe_allow_html=True)

    def dot(ok: bool) -> str:
        return f'<span class="dot {"on" if ok else "off"}"></span>'

    def locked_message(feature: str):
        missing = []
        if not config_ok:
            missing.append("compléter la configuration")
        if not profile_ok:
            missing.append("compléter le profil")
        st.markdown(lock_msg(
            f"{feature} verrouillée",
            "Tu dois d'abord " + " et ".join(missing) + ". Les voyants en bas de la barre latérale passeront au vert.",
        ), unsafe_allow_html=True)

    def mail_preview(ob: str, co: str, dest: str, cv_name: str = "") -> str:
        body = html_mod.escape(co).replace("\n", "<br>")
        attachment = f'<span class="mp-pj">{ICONES["pj"]} {html_mod.escape(cv_name)}</span>' if cv_name else ""
        sender = html_mod.escape(f"{sender_name} <{sender_email or '?'}>".strip())
        return (f'<div class="mail-prev"><div class="mp-head">'
                f'<div class="mp-row"><span>De</span><b>{sender}</b></div>'
                f'<div class="mp-row"><span>À</span><b>{html_mod.escape(dest)}</b></div>'
                f'<div class="mp-row"><span>Objet</span><b>{html_mod.escape(ob)}</b></div>{attachment}'
                f'</div><div class="mp-body">{body}</div></div>')

    def use_profile_cv_if_needed():
        profile_cv_bytes, profile_cv_name = cv_profil_charge()
        if profile_cv_bytes and not st.session_state.get("cv_bytes"):
            st.session_state.cv_bytes = profile_cv_bytes
            st.session_state.cv_nom = profile_cv_name
            st.session_state.cv_hash = hashlib.md5(profile_cv_bytes).hexdigest()
            st.session_state.cv_source = "profil"

    with st.sidebar:
        st.markdown(f"""
        <div class="brand">
          <div class="brand-logo">{ICONES["mail"]}</div>
          <div>
            <div class="brand-name">Candidia</div>
            <div class="brand-sub">Assistant candidatures IA</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('<div class="nav-label">Navigation</div>', unsafe_allow_html=True)
        nav_items = [
            ("dashboard", "Tableau de bord", ":material/monitoring:", False, "Statistiques, activité, pipeline et entretiens."),
            ("configuration", "Configuration", ":material/settings:", False, "Gmail, clé Anthropic, modèle et pause."),
            ("profil", "Profil", ":material/person:", False, "Identité, signature, description et CV par défaut."),
            ("candidature", "Candidature spontanée", ":material/rocket_launch:", not app_ready, "Complète Configuration et Profil pour débloquer."),
            ("relance", "Relance candidature", ":material/replay:", not app_ready, "Complète Configuration et Profil pour débloquer."),
            ("outils", "Outils", ":material/construction:", False, "Recherche OSINT de contacts, coach entretien et lettre de motivation."),
            ("database", "Base de données", ":material/database:", False, "Entreprises et contacts issus des CSV."),
            ("billing", "Recharger mon compte", ":material/account_balance_wallet:", False, "Lien vers Anthropic Billing."),
            ("logout", "Déconnexion session", ":material/logout:", False, "Retirer Gmail et la clé Anthropic de cette session."),
        ]
        for section_id, label, icon, locked, help_text in nav_items:
            active = st.session_state["_sec"] == section_id
            button_type = "primary" if active else "secondary"
            if st.button(label, key=f"nav_{section_id}", icon=icon, use_container_width=True,
                         disabled=locked, type=button_type, help=help_text):
                st.session_state["_sec"] = section_id
                if section_id == "dashboard":
                    st.session_state["_scan_dashboard"] = True
                st.rerun()
        if not app_ready:
            st.markdown('<div class="nav-hint">Candidature spontanée et Relance candidature sont verrouillées tant que Configuration et Profil ne sont pas complets.</div>',
                        unsafe_allow_html=True)

        st.markdown(f"""
        <div class="status-dock">
          <div class="status-title">Statut</div>
          <div class="stat-row">{dot(gmail_ok)}<span>Gmail connecté</span></div>
          <div class="stat-row">{dot(api_ok)}<span>Clé Anthropic validée</span></div>
          <div class="stat-row">{dot(profile_ok)}<span>Profil complet</span></div>
        </div>
        <div class="credits">
          Candidia 2026 · V2<br>
          made by <a href="https://www.linkedin.com/in/walid-nassir-elhak-0a4870224/"
                     target="_blank" rel="noopener">Walid Nassir Elhak</a>
        </div>
        """, unsafe_allow_html=True)

    celebration = st.session_state.pop("_celebrate", None)
    if celebration:
        st.markdown(celebrate_html(celebration), unsafe_allow_html=True)

    if st.session_state.pop("_just_wiped", False):
        st.toast("Toutes tes données ont été supprimées. L'application est repartie de zéro.",
                 icon=":material/check_circle:")

    section = st.session_state["_sec"]

    if section == "configuration":
        page_header("Rubrique configuration", "Configuration", "Connecte Gmail, valide Anthropic et règle le modèle sans toucher au reste du parcours.")

        st.markdown(f'''
        <div class="s-hd"><div class="s-icon">{ICONES["mail"]}</div>
        <div><div class="s-title">Connexion Gmail</div>
        <div class="s-sub">Le compte qui enverra tes candidatures depuis la machine locale</div></div></div>''',
        unsafe_allow_html=True)
        if not GOOGLE_OK:
            st.warning("Bibliothèques Google manquantes. Lance `python -m pip install -r requirements.txt`.")
        elif cfg.get("gmail_connected"):
            col_status, col_action = st.columns([3, 1])
            with col_status:
                scopes = set((cfg.get("gmail_token") or {}).get("scopes") or [])
                scan_ready = "https://www.googleapis.com/auth/gmail.readonly" in scopes
                st.success(f"Connecté avec **{cfg.get('gmail_email') or 'ton compte Google'}**")
                if not scan_ready:
                    st.warning("Reconnecte Gmail pour autoriser le scan automatique des réponses.")
                    if st.button("Réautoriser Gmail pour le scan", key="gmail_reauth_scan", use_container_width=True):
                        cfg_next = charger_cfg()
                        for config_key in ("gmail_token", "gmail_connected", "gmail_email", "gmail_oauth_error"):
                            cfg_next.pop(config_key, None)
                        sauver_cfg(cfg_next)
                        st.rerun()
                else:
                    st.caption("Tout est prêt : envoi des candidatures et lecture des réponses pour le tableau de bord.")
            with col_action:
                if st.button("Déconnecter Gmail", key="gmail_disco_v3", use_container_width=True):
                    for config_key in ("gmail_token", "gmail_connected", "gmail_email", "gmail_oauth_error"):
                        cfg.pop(config_key, None)
                    sauver_cfg(cfg)
                    st.rerun()
        else:
            st.markdown(
                "Candidia se connecte à Gmail uniquement via **Google OAuth**, la méthode "
                "officielle et sécurisée. Tu autorises l'accès directement chez Google : "
                "l'application ne voit jamais ton mot de passe, et tu peux révoquer l'accès "
                "quand tu veux depuis ton compte Google. Cette autorisation permet deux choses : "
                "**envoyer** tes candidatures depuis ta boîte, et **lire** les en-têtes de tes "
                "mails pour détecter automatiquement les réponses dans le tableau de bord.")

            with st.expander("Comment obtenir le Client ID et le Client Secret (une seule fois)", expanded=False):
                st.markdown(
                    "Ces deux identifiants relient Candidia à **ton** projet Google. "
                    "C'est gratuit et ça prend environ 5 minutes.\n\n"
                    "1. Va sur **console.cloud.google.com**, connecte-toi et crée un projet "
                    "(par exemple « Candidia »).\n"
                    "2. Dans le menu, ouvre **API et services → Bibliothèque**, cherche "
                    "**Gmail API** et clique sur **Activer**.\n"
                    "3. Ouvre **API et services → Écran de consentement OAuth**. Choisis le type "
                    "**Externe**, donne un nom à l'app, mets ton email, puis ajoute-toi dans "
                    "**Utilisateurs de test** (indispensable tant que l'app n'est pas publiée).\n"
                    "4. Ouvre **API et services → Identifiants → Créer des identifiants → "
                    "ID client OAuth**, type **Application Web**.\n"
                    "5. Dans **URI de redirection autorisés**, ajoute exactement : "
                    "`http://localhost:8501`\n"
                    "6. Valide : Google affiche ton **Client ID** et ton **Client Secret**. "
                    "Copie-les dans les deux champs ci-dessous.\n\n"
                    "Tu ne fais ça qu'une fois. Ensuite la connexion tient toute seule.")

            oauth_err = cfg.get("gmail_oauth_error", "")
            if oauth_err:
                st.error(f"Erreur de connexion : {oauth_err}")
            col_id, col_secret = st.columns(2)
            with col_id:
                client_id = st.text_input("Client ID Google", value=cfg.get("google_client_id", ""),
                                          type="password", key="goog_cid_v3")
            with col_secret:
                client_secret = st.text_input("Client Secret Google", value=cfg.get("google_client_secret", ""),
                                              type="password", key="goog_csec_v3")
            if client_id and client_secret:
                cfg_tmp = charger_cfg()
                cfg_tmp["google_client_id"] = client_id
                cfg_tmp["google_client_secret"] = client_secret
                cfg_tmp.pop("gmail_oauth_error", None)
                sauver_cfg(cfg_tmp)
                url = gmail_auth_url(client_id, client_secret)
                st.markdown(f'<a class="gbtn" href="{url}" target="_self">{ICONES["mail"]} Se connecter avec Google</a>',
                            unsafe_allow_html=True)
                st.caption("Tu seras redirigé vers Google, puis ramené ici automatiquement. "
                           "L'écran « application non vérifiée » est normal : c'est ton propre projet, "
                           "clique sur « Continuer ».")
            else:
                st.info("Renseigne le Client ID et le Client Secret pour afficher le bouton de connexion Google.")

        st.divider()
        st.markdown(f'''
        <div class="s-hd"><div class="s-icon">{ICONES["cle"]}</div>
        <div><div class="s-title">API Anthropic</div>
        <div class="s-sub">La clé qui permet à l'agent de rédiger les mails</div></div></div>''',
        unsafe_allow_html=True)
        col_key, col_validate, col_key_status = st.columns([3, 1, 2])
        with col_key:
            api_key_value = st.text_input("Clé API", value=cfg.get("api_key", ""), type="password", key="api_key_inp_v3")
        with col_validate:
            st.write("")
            if st.button("Valider", disabled=not api_key_value, key="val_api_v3", type="primary"):
                with st.spinner("Vérification…"):
                    ok, msg = valider_cle_anthropic(api_key_value)
                cfg_next = charger_cfg()
                cfg_next.update({"api_key": api_key_value, "api_key_valid": ok, "api_key_msg": msg})
                sauver_cfg(cfg_next)
                st.rerun()
        with col_key_status:
            st.write("")
            st.markdown(vbadge(cfg.get("api_key_valid"), cfg.get("api_key_msg", "Clé valide"), cfg.get("api_key_msg", "Clé invalide")),
                        unsafe_allow_html=True)

        st.divider()
        st.markdown(f'''
        <div class="s-hd"><div class="s-icon">{ICONES["reglages"]}</div>
        <div><div class="s-title">Modèle et cadence</div>
        <div class="s-sub">Réglages globaux utilisés par les candidatures et les relances</div></div></div>''',
        unsafe_allow_html=True)
        col_model, col_delay = st.columns(2)
        with col_model:
            model_value = st.selectbox("Modèle Claude", MODELES,
                                       index=MODELES.index(cfg.get("modele", MODELES[0])) if cfg.get("modele", MODELES[0]) in MODELES else 0,
                                       key="pref_modele_v3")
        with col_delay:
            delay_value = st.slider("Pause entre envois (s)", 30, 180, int(cfg.get("delai", 60)), key="pref_delai_v3")
        if st.button("Sauvegarder la configuration", key="save_config_v3", icon=":material/save:", type="primary"):
            cfg_next = charger_cfg()
            cfg_next.update({"modele": model_value, "delai": delay_value})
            sauver_cfg(cfg_next)
            st.success("Configuration sauvegardée.")
            st.rerun()

    elif section == "profil":
        page_header("Rubrique profil", "Profil candidat", "Centralise les informations utilisées pour rédiger les mails et la signature.")
        profile = charger_profil_details()
        with st.form("profil_form_v3", clear_on_submit=False):
            col_first, col_last = st.columns(2)
            with col_first:
                prenom = st.text_input("Prénom", value=profile.get("prenom", ""))
            with col_last:
                nom = st.text_input("Nom", value=profile.get("nom", ""))
            col_phone, col_email = st.columns(2)
            with col_phone:
                telephone = st.text_input("Numéro de téléphone", value=profile.get("telephone", ""))
            with col_email:
                email = st.text_input("Adresse mail", value=profile.get("email", sender_email))
            col_mobility, col_linkedin = st.columns(2)
            with col_mobility:
                mobilite = st.text_input("Mobilité", value=profile.get("mobilite", ""), placeholder="Île-de-France, remote, France entière…")
            with col_linkedin:
                linkedin = st.text_input("Compte LinkedIn", value=profile.get("linkedin", ""), placeholder="https://linkedin.com/in/...")
            description = st.text_area(
                "Description du profil",
                value=profile.get("description", charger_profil()),
                height=260,
                placeholder="Formation, alternance, compétences, réalisations concrètes, objectif CDI septembre 2026…",
            )
            saved = st.form_submit_button("Sauvegarder le profil", type="primary", use_container_width=True)
        if saved:
            next_profile = {
                "prenom": prenom.strip(), "nom": nom.strip(), "telephone": telephone.strip(),
                "email": email.strip(), "mobilite": mobilite.strip(), "linkedin": linkedin.strip(),
                "description": description.strip(), "cv_nom": profile.get("cv_nom", ""),
            }
            sauver_profil_details(next_profile)
            PROFIL_F.write_text(profil_texte_depuis_details(next_profile), "utf-8")
            cfg_next = charger_cfg()
            cfg_next["nom"] = " ".join(x for x in [next_profile["prenom"], next_profile["nom"]] if x).strip()
            sauver_cfg(cfg_next)
            st.session_state["_celebrate"] = "Profil"
            st.rerun()

        st.divider()
        st.markdown(f'''
        <div class="s-hd"><div class="s-icon">{ICONES["document"]}</div>
        <div><div class="s-title">CV par défaut</div>
        <div class="s-sub">Il sera proposé automatiquement dans la rubrique Candidature spontanée</div></div></div>''',
        unsafe_allow_html=True)
        cv_upload = st.file_uploader("Déposer le CV du profil", type=["pdf", "doc", "docx"], key="profile_cv_upload")
        if cv_upload:
            CV_PROFIL_F.write_bytes(cv_upload.getvalue())
            profile["cv_nom"] = cv_upload.name
            sauver_profil_details(profile)
            st.session_state.cv_bytes = cv_upload.getvalue()
            st.session_state.cv_nom = cv_upload.name
            st.session_state.cv_source = "profil"
            st.success("CV du profil enregistré.")
            st.rerun()
        cv_bytes, cv_name = cv_profil_charge()
        if cv_bytes:
            col_cv_info, col_cv_action = st.columns([3, 1])
            with col_cv_info:
                st.success(f"CV actuel : **{cv_name}** ({len(cv_bytes)//1024} Ko)")
            with col_cv_action:
                if st.button("Supprimer le CV", key="delete_profile_cv", use_container_width=True):
                    CV_PROFIL_F.unlink(missing_ok=True)
                    profile["cv_nom"] = ""
                    sauver_profil_details(profile)
                    st.rerun()
        else:
            st.warning("Aucun CV par défaut enregistré.")
        current_ok, current_missing = profil_complet()
        if current_ok:
            st.success("Profil complet : les rubriques principales peuvent être débloquées si la configuration est prête.")
        else:
            st.info("À compléter : " + ", ".join(current_missing) + ".")

    elif section == "candidature":
        page_header("Rubrique principale", "Candidature spontanée", "Le cœur de Candidia : contacts, rédaction, relecture puis envoi.")
        if not app_ready:
            locked_message("Candidature spontanée")
        else:
            use_profile_cv_if_needed()
            cand_step = st.session_state.get("cand_step", "contacts")
            steps = [("contacts", "1 · Contacts et CV"), ("redaction", "2 · Rédaction"), ("envoi", "3 · Envoi")]
            cols = st.columns(3)
            for col, (step_id, label) in zip(cols, steps):
                with col:
                    disabled = step_id == "redaction" and not st.session_state.get("sec2_valide", False)
                    disabled = disabled or (step_id == "envoi" and not st.session_state.get("brouillons_valides", False))
                    if st.button(label, key=f"cand_nav_{step_id}", use_container_width=True,
                                 type="primary" if cand_step == step_id else "secondary", disabled=disabled):
                        st.session_state["cand_step"] = step_id
                        st.rerun()

            if cand_step == "contacts":
                col_csv, col_cv = st.columns(2, gap="large")
                with col_csv:
                    st.markdown(f"""
                    <div class="s-hd"><div class="s-icon">{ICONES["dossier"]}</div>
                    <div><div class="s-title">Fichier de contacts</div>
                    <div class="s-sub">CSV · colonnes : prenom, nom, email, entreprise, poste, note</div></div></div>""",
                    unsafe_allow_html=True)
                    csv_upload = st.file_uploader("Dépose ton fichier CSV", type="csv", key="up_csv_v3")
                    if csv_upload:
                        data = csv_upload.getvalue()
                        csv_hash = hashlib.md5(data).hexdigest()
                        if csv_hash != st.session_state.csv_hash:
                            try:
                                contacts, duplicates, invalids = analyser_csv(data)
                                st.session_state.contacts = contacts
                                st.session_state.csv_hash = csv_hash
                                st.session_state.brouillons = []
                                st.session_state.csv_report = (duplicates, invalids)
                                st.session_state["sec2_valide"] = False
                                st.session_state["brouillons_valides"] = False
                                upsert_contacts_base(contacts, csv_upload.name)
                            except Exception as erreur:
                                st.error(f"Erreur CSV : {erreur}")
                    if st.session_state.contacts:
                        already = deja_envoyes()
                        remaining = [contact for contact in st.session_state.contacts if contact["email"].lower() not in already]
                        st.success(f"{len(st.session_state.contacts)} contacts chargés · {len(remaining)} à contacter")
                        duplicates, invalids = st.session_state.get("csv_report", (0, 0))
                        if duplicates or invalids:
                            st.caption(f"Nettoyage : {duplicates} doublon(s), {invalids} ligne(s) sans email valide.")
                    else:
                        st.info("Seule la colonne `email` est obligatoire. La colonne `note` améliore la personnalisation.")
                with col_cv:
                    st.markdown(f"""
                    <div class="s-hd"><div class="s-icon">{ICONES["document"]}</div>
                    <div><div class="s-title">CV de cette campagne</div>
                    <div class="s-sub">Le CV du profil est utilisé par défaut, mais tu peux le remplacer ici</div></div></div>""",
                    unsafe_allow_html=True)
                    if st.session_state.cv_bytes:
                        source = "profil" if st.session_state.get("cv_source") == "profil" else "campagne"
                        st.success(f"CV actif : **{st.session_state.cv_nom}** · source {source}")
                    cv_campaign = st.file_uploader("Utiliser un autre CV pour ces contacts", type=["pdf", "doc", "docx"], key="up_cv_v3")
                    if cv_campaign:
                        cv_data = cv_campaign.getvalue()
                        st.session_state.cv_bytes = cv_data
                        st.session_state.cv_nom = cv_campaign.name
                        st.session_state.cv_hash = hashlib.md5(cv_data).hexdigest()
                        st.session_state.cv_source = "campagne"
                        st.rerun()
                    profile_cv_bytes, profile_cv_name = cv_profil_charge()
                    if profile_cv_bytes and st.session_state.get("cv_source") != "profil":
                        if st.button("Revenir au CV du profil", key="reset_profile_cv", use_container_width=True):
                            st.session_state.cv_bytes = profile_cv_bytes
                            st.session_state.cv_nom = profile_cv_name
                            st.session_state.cv_source = "profil"
                            st.rerun()
                st.divider()
                ready_contacts = bool(st.session_state.contacts)
                if st.button("Valider l'étape · Passer à la rédaction", icon=":material/check_circle:",
                             key="valider_sec2_v3", type="primary", use_container_width=True, disabled=not ready_contacts):
                    st.session_state["sec2_valide"] = True
                    st.session_state["cand_step"] = "redaction"
                    st.session_state["_celebrate"] = "Rédaction"
                    st.rerun()

            elif cand_step == "redaction":
                if not st.session_state.get("sec2_valide", False):
                    st.markdown(lock_msg("Contacts requis", "Valide d'abord l'étape Contacts et CV."), unsafe_allow_html=True)
                else:
                    api_key = cfg.get("api_key", "")
                    modele_c = cfg.get("modele", MODELES[0])
                    already = deja_envoyes()
                    to_process = [contact for contact in st.session_state.contacts if contact["email"].lower() not in already]
                    if not to_process:
                        st.success("Tous les contacts chargés ont déjà été contactés.")
                    else:
                        col_tone, col_length = st.columns(2)
                        with col_tone:
                            tone = st.selectbox("Ton du mail", list(TONS.keys()),
                                                index=list(TONS.keys()).index(cfg.get("ton", "Professionnel sobre"))
                                                if cfg.get("ton") in TONS else 0, key="ton_gen_v3")
                        with col_length:
                            length = st.selectbox("Longueur", list(LONGUEURS.keys()),
                                                  index=list(LONGUEURS.keys()).index(cfg.get("longueur"))
                                                  if cfg.get("longueur") in LONGUEURS else 1, key="long_gen_v3")
                        with st.expander("Affiner le style (optionnel)"):
                            global_instruction = st.text_area(
                                "Consigne appliquée à tous les mails générés",
                                value=cfg.get("consigne_globale", ""),
                                height=80, key="consigne_glob_v3")
                        col_info, col_count, col_go = st.columns([3, 1, 1])
                        with col_info:
                            st.markdown(f"**{len(to_process)}** en attente · **{len(already)}** déjà contacté(s)")
                        with col_count:
                            max_generate = len(to_process)
                            if st.session_state.get("nb_gen_v3", 1) > max_generate:
                                st.session_state["nb_gen_v3"] = max_generate
                            count = st.number_input("À générer", 1, max_generate, min(5, max_generate), step=1, key="nb_gen_v3")
                        with col_go:
                            st.write("")
                            generate = st.button("Générer", type="primary", use_container_width=True, icon=":material/auto_awesome:")
                        if generate:
                            cfg_style = charger_cfg()
                            cfg_style.update({"ton": tone, "longueur": length, "consigne_globale": global_instruction})
                            sauver_cfg(cfg_style)
                            selected = to_process[:int(count)]
                            st.session_state.brouillons = []
                            progress = st.progress(0)
                            info = st.empty()
                            for index, contact in enumerate(selected):
                                info.caption(f"Rédaction {index+1}/{len(selected)} · {contact['email']}…")
                                progress.progress((index + 1) / len(selected))
                                try:
                                    subject, body, usage = generer_mail(
                                        api_key, modele_c, charger_profil(), contact,
                                        ton=tone, longueur=length, consigne=global_instruction)
                                    st.session_state.tok_in += usage["in"]
                                    st.session_state.tok_out += usage["out"]
                                    persister_cout(usage, modele_c)
                                    st.session_state.brouillons.append({"c": contact, "ob": subject, "co": body, "ok": True})
                                except Exception as erreur:
                                    st.session_state.brouillons.append({"c": contact, "ob": "", "co": str(erreur), "ok": False})
                            progress.empty()
                            info.empty()
                            st.success(f"{sum(1 for draft in st.session_state.brouillons if draft['ok'])} brouillon(s) générés.")
                    if st.session_state.brouillons:
                        st.divider()
                        for index, draft in enumerate(st.session_state.brouillons):
                            contact = draft["c"]
                            label = f"{'✓' if draft['ok'] else '✗'} {contact['email']} · {contact.get('entreprise') or '?'}"
                            with st.expander(label, expanded=(index == 0 and draft["ok"])):
                                if not draft["ok"]:
                                    st.error(draft["co"])
                                    continue
                                tab_edit, tab_preview = st.tabs(["Éditer", "Aperçu"])
                                with tab_edit:
                                    st.text_input("Objet", value=draft["ob"], key=f"ob_{index}")
                                    st.text_area("Corps du mail", value=draft["co"], height=260, key=f"co_{index}")
                                    draft["ob"] = st.session_state.get(f"ob_{index}", draft["ob"])
                                    draft["co"] = st.session_state.get(f"co_{index}", draft["co"])
                                    score, advice = score_brouillon(draft["ob"], draft["co"], contact)
                                    st.caption(f"Qualité {score}% · {len(draft['co'].split())} mots")
                                    if advice:
                                        st.caption("Conseils : " + " ".join(advice))
                                    col_instruction, col_regen = st.columns([3, 1])
                                    with col_instruction:
                                        regen_instruction = st.text_input("Consigne de régénération", key=f"cons_{index}",
                                                                          label_visibility="collapsed")
                                    with col_regen:
                                        regen = st.button("Régénérer", key=f"regen_{index}", use_container_width=True)
                                    if regen:
                                        with st.spinner("Rédaction…"):
                                            try:
                                                subject, body, usage = generer_mail(
                                                    cfg.get("api_key", ""), cfg.get("modele", MODELES[0]),
                                                    charger_profil(), contact,
                                                    ton=st.session_state.get("ton_gen_v3", cfg.get("ton", "Professionnel sobre")),
                                                    longueur=st.session_state.get("long_gen_v3", cfg.get("longueur", "Standard (120–180 mots)")),
                                                    consigne=regen_instruction or st.session_state.get("consigne_glob_v3", ""))
                                                st.session_state.tok_in += usage["in"]
                                                st.session_state.tok_out += usage["out"]
                                                persister_cout(usage, cfg.get("modele", MODELES[0]))
                                                st.session_state.brouillons[index] = {"c": contact, "ob": subject, "co": body, "ok": True}
                                                st.rerun()
                                            except Exception as erreur:
                                                st.error(str(erreur))
                                with tab_preview:
                                    st.markdown(mail_preview(draft["ob"], draft["co"], contact["email"], st.session_state.cv_nom),
                                                unsafe_allow_html=True)
                        if any(draft.get("ok") for draft in st.session_state.brouillons):
                            st.divider()
                            if st.button("Confirmer les brouillons · Passer à l'envoi", icon=":material/check_circle:",
                                         key="go_send_v3", type="primary", use_container_width=True):
                                st.session_state["brouillons_valides"] = True
                                st.session_state["cand_step"] = "envoi"
                                st.session_state["_celebrate"] = "Envoi"
                                st.rerun()

            elif cand_step == "envoi":
                if not st.session_state.get("brouillons_valides", False):
                    st.markdown(lock_msg("Confirmation requise", "Confirme les brouillons avant l'envoi."), unsafe_allow_html=True)
                else:
                    good_drafts = [draft for draft in st.session_state.brouillons if draft.get("ok")]
                    delay_seconds = int(cfg.get("delai", 60))
                    st.markdown(f'<div class="s-hd"><div class="s-icon">{ICONES["envoyer"]}</div>'
                                f'<div><div class="s-title">{len(good_drafts)} mail(s) prêt(s)</div>'
                                f'<div class="s-sub">Depuis <strong>{sender_email or "?"}</strong> · pause {delay_seconds}s</div></div></div>',
                                unsafe_allow_html=True)
                    with st.expander("Récapitulatif des envois", expanded=True):
                        for draft in good_drafts:
                            st.markdown(f"- `{draft['c']['email']}` · **{draft['c'].get('entreprise') or '?'}** · {draft['ob']}")
                    col_test, col_note = st.columns([1, 2])
                    with col_test:
                        if st.button("M'envoyer un test", use_container_width=True, disabled=not (good_drafts and sender_email)):
                            try:
                                first_draft = good_drafts[0]
                                myself = dict(first_draft["c"])
                                myself["email"] = sender_email
                                send_mail(cfg, sender_name, myself, f"[TEST] {first_draft['ob']}", first_draft["co"],
                                          st.session_state.cv_bytes, st.session_state.cv_nom)
                                st.toast(f"Mail de test envoyé à {sender_email}")
                            except Exception as erreur:
                                st.error(f"Échec du test : {erreur}")
                    with col_note:
                        st.caption("Le test ne compte pas dans l'historique. Les vrais envois restent soumis à la pause configurée.")
                    st.divider()
                    if st.button(f"Envoyer les {len(good_drafts)} mails", type="primary", use_container_width=True, icon=":material/send:"):
                        progress = st.progress(0)
                        zone = st.empty()
                        logs, errors = [], 0
                        for index, draft in enumerate(good_drafts):
                            progress.progress((index + 1) / len(good_drafts),
                                              text=f"Envoi {index+1}/{len(good_drafts)} → {draft['c']['email']}…")
                            try:
                                send_mail(cfg, sender_name, draft["c"], draft["ob"], draft["co"],
                                          st.session_state.cv_bytes, st.session_state.cv_nom)
                                noter_envoi(draft["c"], draft["ob"])
                                logs.append(f"✓ `{draft['c']['email']}` envoyé")
                            except Exception as erreur:
                                logs.append(f"✗ `{draft['c']['email']}` erreur : {erreur}")
                                errors += 1
                            zone.markdown("\n".join(logs))
                            if index < len(good_drafts) - 1:
                                time.sleep(delay_seconds)
                        progress.empty()
                        st.session_state.brouillons = []
                        st.session_state["brouillons_valides"] = False
                        st.session_state["cand_step"] = "contacts"
                        if errors:
                            st.warning(f"Terminé avec {errors} erreur(s).")
                        else:
                            st.success("Tous les mails ont été envoyés.")
                            st.balloons()

    elif section == "relance":
        page_header("Nouvelle fonctionnalité", "Relance candidature", "Sélectionne les candidatures sans retour, rédige une relance, puis envoie après relecture.")
        if not app_ready:
            locked_message("Relance candidature")
        else:
            rel_step = st.session_state.get("rel_step", "selection")
            step_cols = st.columns(3)
            for col, (step_id, label) in zip(step_cols, [("selection", "1 · Sélection"), ("redaction", "2 · Rédaction"), ("envoi", "3 · Envoi")]):
                with col:
                    disabled = step_id == "redaction" and not st.session_state.get("relance_selection")
                    disabled = disabled or (step_id == "envoi" and not st.session_state.get("relances_valides", False))
                    if st.button(label, key=f"rel_nav_{step_id}", use_container_width=True,
                                 type="primary" if rel_step == step_id else "secondary", disabled=disabled):
                        st.session_state["rel_step"] = step_id
                        st.rerun()

            hist = historique_envois()
            statuts = charger_statuts()
            now_ts = time.time()
            if rel_step == "selection":
                period = st.selectbox("Période sans retour", [15, 30, 60],
                                      format_func=lambda value: f"{value} jours et plus" if value == 60 else f"{value} à {value*2-1} jours",
                                      key="rel_period")
                upper = 30 if period == 15 else (60 if period == 30 else 10_000)
                latest = {}
                for item in hist:
                    if item["email"] and item["email"] not in latest:
                        latest[item["email"]] = item
                candidates = []
                for email, item in latest.items():
                    days = int((now_ts - item["ts"]) // 86400) if item["ts"] else 0
                    current_status = statuts.get(email, "En attente")
                    if current_status == "En attente" and days >= period and days < upper:
                        candidates.append({"h": item, "c": contact_depuis_historique(item), "jours": days})
                candidates.sort(key=lambda row: row["jours"], reverse=True)
                if not candidates:
                    st.info("Aucun mail en attente dans cette période.")
                else:
                    select_all = st.checkbox("Sélectionner tous les mails affichés", key=f"rel_all_{period}")
                    if select_all:
                        for row in candidates:
                            email_key = hashlib.md5(row["h"]["email"].encode()).hexdigest()[:10]
                            st.session_state[f"rel_sel_{period}_{email_key}"] = True
                    selected = []
                    for row in candidates:
                        email = row["h"]["email"]
                        email_key = hashlib.md5(email.encode()).hexdigest()[:10]
                        col_check, col_mail, col_days = st.columns([.4, 4, 1])
                        with col_check:
                            checked = st.checkbox("Sélectionner", value=select_all,
                                                  key=f"rel_sel_{period}_{email_key}",
                                                  label_visibility="collapsed")
                        with col_mail:
                            st.markdown(f"<div class='row-card'><b>{html_mod.escape(email)}</b><br>"
                                        f"<span style='color:var(--tx-3)'>{html_mod.escape(row['h'].get('entreprise') or '?')} · "
                                        f"{html_mod.escape(row['h'].get('date') or '')}</span></div>", unsafe_allow_html=True)
                        with col_days:
                            st.markdown(f"<span class='pill-warn'>{row['jours']} j</span>", unsafe_allow_html=True)
                        if checked:
                            selected.append(row)
                    if selected and st.button(f"Rédiger la relance pour {len(selected)} mail(s)", type="primary", use_container_width=True):
                        st.session_state["relance_selection"] = selected
                        st.session_state["rel_step"] = "redaction"
                        st.session_state["relance_brouillons"] = []
                        st.session_state["_celebrate"] = "Rédaction des relances"
                        st.rerun()

            elif rel_step == "redaction":
                selected = st.session_state.get("relance_selection", [])
                if not selected:
                    st.info("Retourne à la sélection pour choisir au moins un mail.")
                else:
                    col_tone, col_instruction = st.columns([1, 2])
                    with col_tone:
                        rel_tone = st.selectbox("Ton de relance", list(TONS.keys()), key="rel_tone")
                    with col_instruction:
                        rel_instruction = st.text_area("Précision optionnelle", height=80, key="rel_instruction")
                    if st.button("Générer les relances", type="primary", use_container_width=True, icon=":material/auto_awesome:"):
                        st.session_state["relance_brouillons"] = []
                        progress = st.progress(0)
                        for index, row in enumerate(selected):
                            progress.progress((index + 1) / len(selected), text=f"Relance {index+1}/{len(selected)} → {row['c']['email']}")
                            try:
                                subject, body, usage = generer_relance(
                                    cfg.get("api_key", ""), cfg.get("modele", MODELES[0]), charger_profil(),
                                    row["c"], row["h"].get("objet", ""), row["jours"],
                                    ton=rel_tone, consigne=rel_instruction)
                                st.session_state.tok_in += usage["in"]
                                st.session_state.tok_out += usage["out"]
                                persister_cout(usage, cfg.get("modele", MODELES[0]))
                                st.session_state["relance_brouillons"].append({"c": row["c"], "h": row["h"], "jours": row["jours"], "ob": subject, "co": body, "ok": True})
                            except Exception as erreur:
                                st.session_state["relance_brouillons"].append({"c": row["c"], "h": row["h"], "jours": row["jours"], "ob": "", "co": str(erreur), "ok": False})
                        progress.empty()
                    if st.session_state.get("relance_brouillons"):
                        for index, draft in enumerate(st.session_state["relance_brouillons"]):
                            with st.expander(f"{draft['c']['email']} · {draft['jours']} jours sans retour", expanded=index == 0):
                                if not draft["ok"]:
                                    st.error(draft["co"])
                                    continue
                                tab_edit, tab_preview = st.tabs(["Éditer", "Aperçu"])
                                with tab_edit:
                                    st.text_input("Objet", value=draft["ob"], key=f"rel_ob_{index}")
                                    st.text_area("Corps de la relance", value=draft["co"], height=220, key=f"rel_co_{index}")
                                    draft["ob"] = st.session_state.get(f"rel_ob_{index}", draft["ob"])
                                    draft["co"] = st.session_state.get(f"rel_co_{index}", draft["co"])
                                with tab_preview:
                                    st.markdown(mail_preview(draft["ob"], draft["co"], draft["c"]["email"]), unsafe_allow_html=True)
                        if st.button("Confirmer les relances · Passer à l'envoi", type="primary", use_container_width=True):
                            st.session_state["relances_valides"] = True
                            st.session_state["rel_step"] = "envoi"
                            st.session_state["_celebrate"] = "Envoi des relances"
                            st.rerun()

            elif rel_step == "envoi":
                drafts = [draft for draft in st.session_state.get("relance_brouillons", []) if draft.get("ok")]
                if not st.session_state.get("relances_valides", False):
                    st.markdown(lock_msg("Confirmation requise", "Confirme les relances avant l'envoi."), unsafe_allow_html=True)
                elif not drafts:
                    st.info("Aucune relance prête.")
                else:
                    attach_cv = st.checkbox("Joindre le CV à la relance", value=False, key="rel_attach_cv",
                                            help="Par défaut, une relance reste courte et ne renvoie pas le CV.")
                    delay_seconds = int(cfg.get("delai", 60))
                    st.caption(f"{len(drafts)} relance(s) prêtes · pause {delay_seconds}s.")
                    if st.button(f"Envoyer les {len(drafts)} relances", type="primary", use_container_width=True, icon=":material/send:"):
                        cv_bytes = st.session_state.cv_bytes if attach_cv else None
                        cv_name = st.session_state.cv_nom if attach_cv else ""
                        progress = st.progress(0)
                        logs, errors = [], 0
                        zone = st.empty()
                        for index, draft in enumerate(drafts):
                            progress.progress((index + 1) / len(drafts), text=f"Relance {index+1}/{len(drafts)} → {draft['c']['email']}")
                            try:
                                send_mail(cfg, sender_name, draft["c"], draft["ob"], draft["co"], cv_bytes, cv_name)
                                noter_relance(draft["c"], draft["ob"])
                                logs.append(f"✓ `{draft['c']['email']}` relancé")
                            except Exception as erreur:
                                logs.append(f"✗ `{draft['c']['email']}` erreur : {erreur}")
                                errors += 1
                            zone.markdown("\n".join(logs))
                            if index < len(drafts) - 1:
                                time.sleep(delay_seconds)
                        progress.empty()
                        st.session_state["relance_brouillons"] = []
                        st.session_state["relances_valides"] = False
                        st.session_state["rel_step"] = "selection"
                        if errors:
                            st.warning(f"Terminé avec {errors} erreur(s).")
                        else:
                            st.success("Relances envoyées.")

    elif section == "dashboard":
        page_header("Vue globale", "Tableau de bord", "Scan Gmail, statistiques, activité, pipeline, historique et entretiens décrochés.")
        hist = historique_envois()
        if st.session_state.pop("_scan_dashboard", False):
            with st.spinner("Scan Gmail et synchronisation locale…"):
                scan_result = scanner_reponses_gmail(cfg, hist)
            if scan_result["ok"]:
                st.success(scan_result["msg"])
            else:
                st.warning(scan_result["msg"])
        if st.button("Scanner maintenant", icon=":material/sync:", use_container_width=False):
            with st.spinner("Scan Gmail et synchronisation locale…"):
                scan_result = scanner_reponses_gmail(charger_cfg(), hist)
            if scan_result["ok"]:
                st.success(scan_result["msg"])
            else:
                st.warning(scan_result["msg"])
            st.rerun()
        statuts = charger_statuts()
        unique_emails = {item["email"] for item in hist if item["email"]}
        repondus = sum(1 for email in unique_emails if statuts.get(email) in ("Répondu", "Entretien", "Refus"))
        attentes = sum(1 for email in unique_emails if statuts.get(email, "En attente") == "En attente")
        entreprises = len({item["entreprise"].strip().lower() for item in hist if item["entreprise"].strip()})
        entretiens = charger_entretien_records()
        taux = round(repondus / len(unique_emails) * 100) if unique_emails else 0
        st.markdown(f"""
        <div class="mini-grid">
          <div class="mini-card hl"><div class="v">{len(hist)}</div><div class="l">Mails envoyés</div></div>
          <div class="mini-card"><div class="v">{entreprises}</div><div class="l">Entreprises touchées</div></div>
          <div class="mini-card hl"><div class="v">{taux}%</div><div class="l">Taux de réponse</div></div>
          <div class="mini-card"><div class="v" style="color:var(--ok)">{repondus}</div><div class="l">Mails répondus</div></div>
          <div class="mini-card"><div class="v" style="color:var(--err)">{attentes}</div><div class="l">Mails en attente</div></div>
          <div class="mini-card"><div class="v">{len(entretiens)}</div><div class="l">Entretiens décrochés</div></div>
        </div>""", unsafe_allow_html=True)

        sent_7_days = sum(1 for item in hist if item["ts"] > time.time() - 7 * 86400)
        objective = int(cfg.get("objectif_hebdo", 10))
        pct_obj = min(100, round(sent_7_days / objective * 100)) if objective else 0
        col_goal, col_settings = st.columns([5, 1])
        with col_goal:
            st.markdown(f"""
            <div class="goal-wrap"><div class="goal-top">
              <span>Objectif hebdo : <b>{sent_7_days}/{objective}</b> candidatures</span>
              <span class="goal-pct">{pct_obj}%</span></div>
              <div class="goal-track"><i style="width:{pct_obj}%"></i></div></div>""", unsafe_allow_html=True)
        with col_settings:
            with st.popover("Objectif", use_container_width=True):
                next_objective = st.number_input("Objectif / semaine", 1, 100, objective, key="obj_in_v3")
                if st.button("Enregistrer", key="obj_save_v3", use_container_width=True):
                    cfg_next = charger_cfg()
                    cfg_next["objectif_hebdo"] = int(next_objective)
                    sauver_cfg(cfg_next)
                    st.rerun()

        from collections import Counter
        counter = Counter(item["date"][:10] for item in hist if item["date"])
        today = date.today()
        current_week_start = today - timedelta(days=today.weekday())
        first_week_start = date(2026, 1, 1) - timedelta(days=date(2026, 1, 1).weekday())
        max_week_offset = max(0, (current_week_start - first_week_start).days // 7)
        week_key = "activity_week_offset"
        st.session_state[week_key] = min(max(0, int(st.session_state.get(week_key, 0))), max_week_offset)
        week_start = current_week_start - timedelta(days=7 * st.session_state[week_key])
        days = [week_start + timedelta(days=i) for i in range(7)]
        values = [counter.get(day.isoformat(), 0) for day in days]
        max_value = max(values + [1])
        bars = "".join(
            f'<div class="nbar{" zero" if value == 0 else ""}">'
            f'{f"<b>{value}</b>" if value else ""}'
            f'<i style="height:{max(int(value / max_value * 78), 2)}%"></i>'
            f'<small>{day.strftime("%d/%m")}</small></div>'
            for day, value in zip(days, values)
        )
        act_left, act_mid, act_right = st.columns([1, 3, 1])
        with act_left:
            if st.button("← Semaine précédente", key="act_prev_week",
                         disabled=st.session_state[week_key] >= max_week_offset,
                         use_container_width=True):
                st.session_state[week_key] += 1
                st.rerun()
        with act_mid:
            st.markdown(
                f"<div class='nav-label' style='text-align:center;margin-top:.45rem'>"
                f"Activité · semaine du {week_start.strftime('%d/%m/%Y')} au {days[-1].strftime('%d/%m/%Y')}"
                f"</div>",
                unsafe_allow_html=True,
            )
        with act_right:
            if st.button("Semaine suivante →", key="act_next_week",
                         disabled=st.session_state[week_key] <= 0,
                         use_container_width=True):
                st.session_state[week_key] -= 1
                st.rerun()
        st.markdown(f"<div class='nchart'>{bars}</div>", unsafe_allow_html=True)

        st.divider()
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES["cible"]}</div>
        <div><div class="s-title">Pipeline des candidatures</div>
        <div class="s-sub">Statuts dynamiques : répondu ou en attente, synchronisés par le scan Gmail quand il est disponible</div></div></div>""",
        unsafe_allow_html=True)
        latest = {}
        for item in hist:
            if item["email"] and item["email"] not in latest:
                latest[item["email"]] = item
        col_search, col_sort = st.columns([2, 1])
        with col_search:
            search = st.text_input("Rechercher dans le pipeline", placeholder="email ou entreprise…", key="pipe_search_v3")
        with col_sort:
            sort_mode = st.selectbox("Trier par", ["Date d'envoi", "Email A-Z"], key="pipe_sort_v3")
        rows = list(latest.values())
        query = search.strip().lower()
        rows = [item for item in rows if not query or query in item["email"] or query in item["entreprise"].lower()]
        rows.sort(key=(lambda item: item["email"]) if sort_mode == "Email A-Z" else (lambda item: -item["ts"]))
        total_pages = max(1, (len(rows) + 14) // 15)
        page_key = "pipe_page_v3"
        st.session_state[page_key] = min(max(1, int(st.session_state.get(page_key, 1))), total_pages)
        start = (st.session_state[page_key] - 1) * 15
        for item in rows[start:start + 15]:
            status = "Répondu" if statuts.get(item["email"]) in ("Répondu", "Entretien", "Refus") else "En attente"
            badge = "pill-ok" if status == "Répondu" else "pill-warn"
            col_email, col_company, col_status = st.columns([3, 2, 1])
            with col_email:
                st.markdown(
                    f"<div style='color:var(--tx);font-family:Inter,sans-serif;font-weight:650;"
                    f"padding-top:.35rem;word-break:break-all'>{html_mod.escape(item['email'])}</div>",
                    unsafe_allow_html=True,
                )
            with col_company:
                st.caption(f"{item['entreprise'] or '?'} · {item['date'][:10]}")
            with col_status:
                st.markdown(f"<span class='{badge}'>{status}</span>", unsafe_allow_html=True)
        nav_left, nav_mid, nav_right = st.columns([1, 2, 1])
        with nav_left:
            if st.button("Précédent", disabled=st.session_state[page_key] <= 1, use_container_width=True):
                st.session_state[page_key] -= 1
                st.rerun()
        with nav_mid:
            st.markdown(f"<div style='text-align:center;color:var(--tx-2);padding-top:.5rem'>Page {st.session_state[page_key]} sur {total_pages}</div>",
                        unsafe_allow_html=True)
        with nav_right:
            if st.button("Suivant", disabled=st.session_state[page_key] >= total_pages, use_container_width=True):
                st.session_state[page_key] += 1
                st.rerun()

        st.divider()
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES["histo"]}</div>
        <div><div class="s-title">Historique des envois</div>
        <div class="s-sub">Même logique que l'historique existant, avec recherche et export</div></div></div>""",
        unsafe_allow_html=True)
        col_hist_search, col_hist_export = st.columns([3, 1])
        with col_hist_search:
            hist_search = st.text_input("Rechercher", placeholder="email, entreprise ou objet…", key="hist_search_v3")
        with col_hist_export:
            if ENVOYES_F.exists():
                st.download_button("Exporter CSV", data=ENVOYES_F.read_bytes(), file_name="historique_envois.csv",
                                   mime="text/csv", use_container_width=True)
        filtered_hist = [item for item in hist if not hist_search.strip().lower()
                         or hist_search.strip().lower() in item["email"]
                         or hist_search.strip().lower() in item["entreprise"].lower()
                         or hist_search.strip().lower() in item["objet"].lower()]
        st.dataframe(
            [{"Date": item["date"], "Email": item["email"], "Entreprise": item["entreprise"], "Objet": item["objet"]}
             for item in filtered_hist[:100]],
            use_container_width=True, hide_index=True, height=300,
        )

        st.divider()
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES["micro"]}</div>
        <div><div class="s-title">Entretiens décrochés</div>
        <div class="s-sub">Ajoute un entretien validé pour alimenter la statistique du tableau de bord</div></div></div>""",
        unsafe_allow_html=True)
        with st.expander("Ajouter un entretien", expanded=False):
            with st.form("add_interview_form"):
                col_company, col_email, col_job = st.columns(3)
                with col_company:
                    interview_company = st.text_input("Entreprise")
                with col_email:
                    interview_email = st.text_input("Mail concerné")
                with col_job:
                    interview_job = st.text_input("Poste")
                if st.form_submit_button("Ajouter", type="primary", use_container_width=True):
                    if interview_company and interview_email:
                        ajouter_entretien(interview_company, interview_email, interview_job)
                        st.success("Entretien ajouté.")
                        st.rerun()
                    else:
                        st.error("Entreprise et mail sont obligatoires.")
        interviews = charger_entretien_records()
        if interviews:
            st.dataframe(
                [{"Date": item.get("date",""), "Entreprise": item.get("entreprise",""),
                  "Email": item.get("email",""), "Poste": item.get("poste","")} for item in interviews],
                use_container_width=True, hide_index=True,
            )
        else:
            st.info("Aucun entretien enregistré pour le moment.")

    elif section == "outils":
        page_header("Boîte à outils", "Outils candidature", "Des modules d'aide pour préparer les entretiens et produire des documents ciblés.")
        hist = historique_envois()
        all_companies = sorted({item["entreprise"].strip() for item in hist if item["entreprise"].strip()}
                               | {contact["entreprise"].strip() for contact in st.session_state.contacts if contact.get("entreprise", "").strip()}
                               | {row.get("entreprise", "").strip() for row in charger_contacts_base() if row.get("entreprise", "").strip()})

        # ── Recherche de contacts (OSINT) ────────────────────────────────────
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES.get("recherche", ICONES["cible"])}</div>
        <div><div class="s-title">Recherche de contacts (OSINT)</div>
        <div class="s-sub">Trouve des emails professionnels publics par entreprise, région et secteur, puis exporte-les en CSV</div></div></div>""",
        unsafe_allow_html=True)

        osint_source = st.radio(
            "Source de recherche",
            ["Hunter.io (emails vérifiés)", "Recherche web par Claude"],
            horizontal=True, key="osint_source")

        oc1, oc2, oc3 = st.columns(3)
        with oc1:
            osint_entreprise = st.text_input("Entreprise ou domaine",
                                             placeholder="Thales ou thalesgroup.com", key="osint_ent")
        with oc2:
            osint_region = st.text_input("Région / localisation",
                                         placeholder="Île-de-France, Lille…", key="osint_reg")
        with oc3:
            osint_poste = st.text_input("Secteur / poste",
                                        placeholder="RH, cybersécurité, commercial…", key="osint_poste")

        if osint_source.startswith("Hunter"):
            st.info("Hunter.io fournit des emails **vérifiés** avec un score de confiance. "
                    "Cette recherche **consomme des crédits Hunter.io** (offre gratuite : ~25 à 50 recherches/mois). "
                    "Le filtre principal est le **domaine de l'entreprise** (ex : thalesgroup.com).")
            hunter_key = st.text_input("Clé API Hunter.io", value=cfg.get("hunter_key", ""),
                                       type="password", key="hunter_key_in",
                                       help="Gratuite sur hunter.io → Dashboard → API.")
            if hunter_key and hunter_key != cfg.get("hunter_key"):
                cfg_h = charger_cfg(); cfg_h["hunter_key"] = hunter_key; sauver_cfg(cfg_h)
        else:
            st.warning("La recherche web par Claude **consomme des tokens Anthropic**. "
                       "Les résultats sont des **pistes à vérifier** (statut « à vérifier »), "
                       "issues de pages publiques réelles. Aucune adresse n'est inventée : "
                       "les formats devinés sont écartés.")

        lancer_osint = st.button("Lancer la recherche", type="primary",
                                 icon=":material/travel_explore:", use_container_width=True)
        if lancer_osint:
            if osint_source.startswith("Hunter"):
                cle = cfg.get("hunter_key", "")
                if not cle:
                    st.error("Renseigne ta clé API Hunter.io.")
                elif not (osint_entreprise.strip()):
                    st.error("Indique au moins le domaine ou le nom de l'entreprise.")
                else:
                    with st.spinner("Interrogation de Hunter.io…"):
                        contacts, err = osint_hunter(cle, osint_entreprise,
                                                     poste=osint_poste, region=osint_region)
                    if err:
                        st.error(err)
                    else:
                        st.session_state["osint_results"] = contacts
                        st.toast(f"{len(contacts)} contact(s) trouvé(s)", icon=":material/travel_explore:")
            else:
                if not api_ok:
                    st.error("Valide ta clé Anthropic dans Configuration pour utiliser la recherche web.")
                elif not any(x.strip() for x in (osint_entreprise, osint_region, osint_poste)):
                    st.error("Renseigne au moins un critère.")
                else:
                    with st.spinner("Recherche web en cours (cela peut prendre 20 à 40 secondes)…"):
                        dom = osint_entreprise if "." in osint_entreprise else ""
                        ent = "" if "." in osint_entreprise else osint_entreprise
                        contacts, usage, err = osint_claude_web(
                            cfg.get("api_key", ""), cfg.get("modele", MODELES[0]),
                            entreprise=ent, domaine=dom,
                            region=osint_region, poste=osint_poste)
                    if usage:
                        st.session_state.tok_in  += usage.get("in", 0)
                        st.session_state.tok_out += usage.get("out", 0)
                        persister_cout(usage, cfg.get("modele", MODELES[0]))
                    if err:
                        st.error(err)
                    else:
                        st.session_state["osint_results"] = contacts
                        st.toast(f"{len(contacts)} piste(s) trouvée(s)", icon=":material/travel_explore:")

        results = st.session_state.get("osint_results", [])
        if results:
            st.markdown(f"**{len(results)} contact(s)**")
            st.dataframe(
                [{"Email": c["email"], "Prénom": c["prenom"], "Nom": c["nom"],
                  "Poste": c["poste"], "Entreprise": c["entreprise"],
                  "Source": c["source"], "Confiance": c["confiance"]} for c in results],
                use_container_width=True, hide_index=True, height=min(360, 60 + 36 * len(results)))
            dl1, dl2 = st.columns([1, 3])
            with dl1:
                st.download_button("Télécharger le CSV", icon=":material/download:",
                                   data=osint_vers_csv(results),
                                   file_name="contacts_osint.csv", mime="text/csv",
                                   use_container_width=True)
            with dl2:
                if st.button("Ajouter à ma base de données", icon=":material/database:",
                             key="osint_to_db", use_container_width=True):
                    upsert_contacts_base(results, "OSINT")
                    st.success(f"{len(results)} contact(s) ajouté(s) à la base de données.")
            st.caption("Ce CSV est directement réutilisable dans Candidatures spontanées "
                       "(colonnes prenom, nom, email, entreprise, poste).")

        st.divider()

        # ── Coach entretien ──────────────────────────────────────────────────
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES["micro"]}</div>
        <div><div class="s-title">Coach entretien</div>
        <div class="s-sub">Pitch, questions probables, points à préparer et questions à poser</div></div></div>""",
        unsafe_allow_html=True)
        if all_companies:
            col_company, col_button = st.columns([3, 1])
            with col_company:
                coach_company = st.selectbox("Entreprise", all_companies, key="coach_ent_v3")
            with col_button:
                st.write("")
                prepare = st.button("Préparer ma fiche", type="primary", use_container_width=True,
                                    disabled=not (api_ok and profil_enregistre()))
            if prepare:
                contact_for_company = next((contact for contact in st.session_state.contacts
                                            if contact.get("entreprise", "").strip() == coach_company), None)
                with st.spinner(f"Préparation de la fiche {coach_company}…"):
                    try:
                        fiche, usage = generer_fiche_entretien(cfg.get("api_key", ""), cfg.get("modele", MODELES[0]),
                                                               charger_profil(), coach_company, contact_for_company)
                        st.session_state.tok_in += usage["in"]
                        st.session_state.tok_out += usage["out"]
                        persister_cout(usage, cfg.get("modele", MODELES[0]))
                        st.session_state[f"fiche_{coach_company}"] = fiche
                    except Exception as erreur:
                        st.error(f"Échec : {erreur}")
            fiche = st.session_state.get(f"fiche_{coach_company}")
            if fiche:
                with st.container(border=True):
                    st.markdown(fiche)
                st.download_button("Télécharger la fiche (.md)", data=fiche.encode("utf-8"),
                                   file_name=f"fiche_entretien_{coach_company}.md", mime="text/markdown")
        else:
            st.caption("Charge ou envoie des candidatures pour alimenter la liste des entreprises.")

        st.divider()
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon">{ICONES["lettre"]}</div>
        <div><div class="s-title">Lettre de motivation</div>
        <div class="s-sub">Une lettre complète à partir du profil, prête à joindre ou adapter</div></div></div>""",
        unsafe_allow_html=True)
        if all_companies:
            col_company, col_job, col_button = st.columns([2, 2, 1])
            with col_company:
                letter_company = st.selectbox("Entreprise", all_companies, key="lm_ent_v3")
            with col_job:
                letter_job = st.text_input("Poste visé", key="lm_poste_v3")
            with col_button:
                st.write("")
                write_letter = st.button("Rédiger", type="primary", use_container_width=True,
                                         disabled=not (api_ok and profil_enregistre()))
            if write_letter:
                contact_for_letter = next((contact for contact in st.session_state.contacts
                                           if contact.get("entreprise", "").strip() == letter_company), None)
                with st.spinner(f"Rédaction de la lettre pour {letter_company}…"):
                    try:
                        letter, usage = generer_lettre_motivation(cfg.get("api_key", ""), cfg.get("modele", MODELES[0]),
                                                                  charger_profil(), letter_company, letter_job, contact_for_letter)
                        st.session_state.tok_in += usage["in"]
                        st.session_state.tok_out += usage["out"]
                        persister_cout(usage, cfg.get("modele", MODELES[0]))
                        st.session_state[f"lm_{letter_company}"] = letter
                    except Exception as erreur:
                        st.error(f"Échec : {erreur}")
            letter = st.session_state.get(f"lm_{letter_company}")
            if letter:
                st.text_area("Lettre générée", value=letter, height=320, key=f"lm_txt_{letter_company}")
                st.download_button("Télécharger la lettre (.txt)",
                                   data=st.session_state.get(f"lm_txt_{letter_company}", letter).encode("utf-8"),
                                   file_name=f"lettre_motivation_{letter_company}.txt", mime="text/plain")
        else:
            st.caption("Aucune entreprise disponible pour l'instant.")

    elif section == "database":
        page_header("Données locales", "Base de données", "Les CSV importés alimentent une base locale d'entreprises et de contacts exportable.")
        rows = charger_contacts_base()
        if not rows:
            st.info("La base se remplira automatiquement quand tu importeras des CSV dans Candidature spontanée.")
        else:
            col_search, col_export = st.columns([3, 1])
            with col_search:
                db_search = st.text_input("Rechercher", placeholder="entreprise, email, personne ou poste…", key="db_search_v3")
            with col_export:
                st.download_button("Exporter CSV", data=CONTACTS_DB_F.read_bytes(), file_name="base_contacts_candidia.csv",
                                   mime="text/csv", use_container_width=True)
            query = db_search.strip().lower()
            visible_rows = [row for row in rows if not query or query in " ".join(row.values()).lower()]
            st.dataframe(
                [{"Entreprise": row.get("entreprise",""), "Email": row.get("email",""),
                  "Prénom": row.get("prenom",""), "Nom": row.get("nom",""), "Poste": row.get("poste","")}
                 for row in visible_rows],
                use_container_width=True, hide_index=True, height=420,
            )
            st.caption(f"{len(visible_rows)} contact(s) affiché(s) sur {len(rows)}.")

    elif section == "billing":
        page_header("Compte Anthropic", "Recharger mon compte", "Accède directement à la page de facturation Anthropic.")
        st.markdown(
            '<a class="gbtn" href="https://console.anthropic.com/settings/billing" target="_blank">'
            'Ouvrir la facturation Anthropic</a>',
            unsafe_allow_html=True,
        )
        st.caption("Le lien s'ouvre dans ton navigateur. Candidia ne stocke ni ne voit tes moyens de paiement.")

    elif section == "logout":
        page_header("Session", "Déconnexion session", "Retire Gmail et la clé Anthropic, ou repars complètement de zéro.")
        st.warning("Cette action déconnecte Gmail et supprime la clé API Anthropic de `config.json`. L'historique des envois reste localement.")
        if st.button("Déconnecter Gmail et Anthropic", type="primary", icon=":material/power_settings_new:", use_container_width=True):
            reinitialiser_tout()
            st.success("Session déconnectée.")
            st.rerun()

        st.divider()
        st.markdown(f"""
        <div class="s-hd"><div class="s-icon" style="border-color:rgba(242,87,87,.4)">{ICONES["alerte"]}</div>
        <div><div class="s-title" style="color:#FF8585">Zone critique</div>
        <div class="s-sub">Réinitialisation totale de l'application</div></div></div>""",
        unsafe_allow_html=True)
        st.error(
            "**Supprimer toutes mes données** efface définitivement, sur cette machine :\n\n"
            "- ta connexion Gmail et ta clé Anthropic\n"
            "- ton profil et ton CV\n"
            "- ton historique d'envois, tes statuts et tes relances\n"
            "- ta base de données de contacts et tes entretiens décrochés\n"
            "- tes identifiants Google (Client ID / Secret) et toutes tes préférences\n\n"
            "L'application redeviendra **vierge, comme au premier lancement**. "
            "Cette action est **irréversible** : aucune récupération possible.")
        confirme = st.checkbox("Je comprends que je vais perdre toutes mes données, définitivement.",
                               key="confirm_wipe")
        if st.button("Supprimer toutes mes données et repartir de zéro",
                     type="primary", icon=":material/delete_forever:",
                     use_container_width=True, disabled=not confirme):
            reset_usine()
            st.session_state["_just_wiped"] = True
            st.rerun()


if __name__ == "__main__":
    main()
