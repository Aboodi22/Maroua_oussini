from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, g

app = Flask(__name__)
BASE_DIR = Path(__file__).parent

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


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:100]
        email = request.form.get("email", "").strip()[:150]
        subject = request.form.get("subject", "").strip()[:150]
        message = request.form.get("message", "").strip()[:3000]
        # V1 : enregistrement dans messages.txt (à remplacer par un envoi d'email en V2)
        with open(BASE_DIR / "messages.txt", "a", encoding="utf-8") as f:
            f.write(f"--- {datetime.now():%Y-%m-%d %H:%M}\nDe: {name} <{email}>\nSujet: {subject}\n{message}\n\n")
        return render_template("thanks.html", visitor=name, page_title=ARTIST["name"])
    return render_template("contact.html", page_title=f"Contact — {ARTIST['name']}")


if __name__ == "__main__":
    app.run(debug=True, port=3000)
