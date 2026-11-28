import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, g

app = Flask(__name__)
BASE_DIR = Path(__file__).parent


def load_env():
    """Lit le fichier .env en local (sur Vercel, on utilise les variables d'environnement)."""
    env = BASE_DIR / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()

# ───────────── Infos de l'artiste ─────────────
ARTIST = {
    "first": "Maroua",
    "last": "Ouassini",
    "name": "Maroua Ouassini",
    "email": "ouassinimaroua@gmail.com",
    "phone": "+212 6 77 33 57 76",
    "phone_link": "+212677335776",
    "whatsapp": "https://wa.me/212677335776",
}

# ───────────── Œuvres (20 premières pages du PDF) ─────────────
# (fichier, titre FR, titre EN, catégorie)  — modifiables à volonté
WORKS = [
    ("01.jpg", "Roses à l’aquarelle", "Watercolor roses", "paint"),
    ("02.jpg", "Bouquet abstrait", "Abstract bouquet", "paint"),
    ("03.jpg", "Crépuscule sur la ville", "Twilight over the city", "paint"),
    ("04.jpg", "Cité bleue", "Blue city", "paint"),
    ("05.jpg", "Paysage orangé", "Orange landscape", "paint"),
    ("06.jpg", "Chaos coloré", "Colorful chaos", "paint"),
    ("07.jpg", "Route de nuit", "Night road", "paint"),
    ("08.jpg", "Galaxie", "Galaxy", "paint"),
    ("09.jpg", "Ciel étoilé", "Starry sky", "paint"),
    ("10.jpg", "Ruelle japonaise", "Japanese alley", "draw"),
    ("11.jpg", "Profil à capuche", "Hooded profile", "draw"),
    ("12.jpg", "Portrait manga", "Manga portrait", "draw"),
    ("13.jpg", "Regard", "Gaze", "draw"),
    ("14.jpg", "Étude de visage", "Face study", "draw"),
    ("15.jpg", "Sourire", "Smile", "draw"),
    ("16.jpg", "Yeux ambrés", "Amber eyes", "draw"),
    ("17.jpg", "Perspective : la rue", "Perspective: the street", "build"),
    ("18.jpg", "Perspective : volumes", "Perspective: volumes", "build"),
    ("19.jpg", "Escalier isométrique", "Isometric staircase", "build"),
    ("20.jpg", "Point de fuite", "Vanishing point", "build"),
]

# ───────────── Textes FR / EN ─────────────
TEXTS = {
    "fr": {
        "lang": "fr",
        "other_lang": "en",
        "nav_works": "Œuvres",
        "nav_about": "À propos",
        "nav_contact": "Contact",
        "hero_tag": "Artiste · Fès, Maroc",
        "hero_sub": "Aquarelle, peinture, dessin & croquis d’architecture",
        "scroll": "Défiler",
        "ticker": ["Aquarelle", "Peinture", "Dessin", "Croquis", "Perspective", "Portrait"],
        "works_title": "Œuvres choisies",
        "works_hint": "Continue de défiler →",
        "tags": {"paint": "Peinture", "draw": "Dessin", "build": "Architecture"},
        "about_kicker": "À propos",
        "about_text": (
            "Je m’appelle Maroua et je vis à Fès. J’aime créer toutes sortes d’art : "
            "aquarelle, peinture, portraits, dessin. Ma passion, c’est aussi de croquer "
            "les bâtiments, leurs lignes et leurs perspectives."
        ),
        "contact_kicker": "Une commande ? Une collaboration ? Un bonjour ?",
        "contact_big": "Parlons.",
        "contact_cta": "Écris-moi",
        "contact_page_title": "Écris-moi.",
        "label_name": "Nom",
        "label_email": "Email",
        "label_subject": "Sujet",
        "label_message": "Message",
        "subjects": ["Achat d’une œuvre", "Commande / commission", "Collaboration", "Autre"],
        "send": "Envoyer",
        "direct": "Ou directement",
        "based": "Basée à Fès, Maroc",
        "thanks_kicker": "Message envoyé",
        "thanks_title": "Merci",
        "thanks_text": "Je te réponds très vite.",
        "back": "← Retour au portfolio",
        "close": "Fermer",
        "error_kicker": "Oups",
        "error_title": "Message non envoyé",
        "error_text": "Un problème est survenu. Écris-moi directement par email ou WhatsApp.",
    },
    "en": {
        "lang": "en",
        "other_lang": "fr",
        "nav_works": "Works",
        "nav_about": "About",
        "nav_contact": "Contact",
        "hero_tag": "Artist · Fez, Morocco",
        "hero_sub": "Watercolor, painting, drawing & architectural sketches",
        "scroll": "Scroll",
        "ticker": ["Watercolor", "Painting", "Drawing", "Sketching", "Perspective", "Portrait"],
        "works_title": "Selected works",
        "works_hint": "Keep scrolling →",
        "tags": {"paint": "Painting", "draw": "Drawing", "build": "Architecture"},
        "about_kicker": "About",
        "about_text": (
            "I’m Maroua and I live in Fez. I love creating all kinds of art: "
            "watercolor, painting, portraits, drawing. I also love sketching "
            "buildings, their lines and their perspectives."
        ),
        "contact_kicker": "A commission? A collaboration? Just hello?",
        "contact_big": "Let’s talk.",
        "contact_cta": "Write to me",
        "contact_page_title": "Write to me.",
        "label_name": "Name",
        "label_email": "Email",
        "label_subject": "Subject",
        "label_message": "Message",
        "subjects": ["Buying an artwork", "Commission", "Collaboration", "Other"],
        "send": "Send",
        "direct": "Or directly",
        "based": "Based in Fez, Morocco",
        "thanks_kicker": "Message sent",
        "thanks_title": "Thank you",
        "thanks_text": "I’ll get back to you very soon.",
        "back": "← Back to portfolio",
        "close": "Close",
        "error_kicker": "Oops",
        "error_title": "Message not sent",
        "error_text": "Something went wrong. Please write to me directly by email or WhatsApp.",
    },
}


@app.before_request
def pick_language():
    lang = request.args.get("lang") or request.cookies.get("lang") or "fr"
    g.lang = lang if lang in TEXTS else "fr"
    g.set_cookie = "lang" in request.args


@app.after_request
def remember_language(resp):
    if getattr(g, "set_cookie", False):
        resp.set_cookie("lang", g.lang, max_age=60 * 60 * 24 * 365)
    return resp


@app.context_processor
def inject_globals():
    t = TEXTS[g.lang]
    works = [
        {
            "file": f,
            "title": fr if g.lang == "fr" else en,
            "tag": t["tags"][cat],
            "n": f"{i + 1:02d}",
        }
        for i, (f, fr, en, cat) in enumerate(WORKS)
    ]
    return {"t": t, "artist": ARTIST, "works": works, "year": datetime.now().year}


@app.route("/")
def home():
    return render_template("home.html", page_title=ARTIST["name"])


def send_email(name, email, subject, message):
    """Envoie le message à l'artiste via Resend. Retourne True si l'envoi a réussi."""
    api_key = os.environ.get("RESEND_API_KEY")
    if not api_key:
        return False
    payload = {
        "from": os.environ.get("CONTACT_FROM", "Portfolio <onboarding@resend.dev>"),
        "to": [os.environ.get("CONTACT_TO", ARTIST["email"])],
        "reply_to": email,
        "subject": f"[Portfolio] {subject} — {name}",
        "text": f"De : {name} <{email}>\nSujet : {subject}\n\n{message}",
    }
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "maroua-portfolio/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return 200 <= resp.status < 300
    except Exception as exc:  # on log l'erreur mais on ne plante pas le site
        print("Resend error:", exc)
        return False


def save_to_file(name, email, subject, message):
    """Copie de secours locale (ne fonctionne pas sur Vercel : disque en lecture seule)."""
    try:
        with open(BASE_DIR / "messages.txt", "a", encoding="utf-8") as f:
            f.write(f"--- {datetime.now():%Y-%m-%d %H:%M}\nDe: {name} <{email}>\nSujet: {subject}\n{message}\n\n")
        return True
    except OSError:
        return False


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:100]
        email = request.form.get("email", "").strip()[:150]
        subject = request.form.get("subject", "").strip()[:150]
        message = request.form.get("message", "").strip()[:3000]
        sent = send_email(name, email, subject, message)
        saved = save_to_file(name, email, subject, message)
        if sent or saved:
            return render_template("thanks.html", visitor=name, page_title=ARTIST["name"])
        return render_template("error.html", page_title=ARTIST["name"]), 500
    return render_template("contact.html", page_title=f"Contact — {ARTIST['name']}")


if __name__ == "__main__":
    app.run(debug=True, port=3000)
