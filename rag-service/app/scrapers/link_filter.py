
import re
import unicodedata

from urllib.parse import unquote, urlsplit


class LinkFilter:

    PRIORITY_KEYWORDS = {
        # Orientation et parcours
        "orientation": 15,
        "post-bac": 15,
        "postbac": 15,
        "apres-bac": 15,
        "apres-baccalaureat": 15,
        "guide": 10,
        "parcours": 12,
        "etudes": 10,
        "conseil": 10,
        "choisir": 10,
        "baccalaureat": 10,
        "bac": 8,

        # Formations et filieres
        "formation": 10,
        "formation-initiale": 15,
        "offre-de-formation": 15,
        "filiere": 12,
        "specialite": 12,
        "programme": 8,
        "diplome": 10,
        "licence": 12,
        "ingenieur": 12,
        "cycle": 6,
        "passerelle": 12,
        "preparatoire": 10,

        # Metiers et debouches
        "metier": 15,
        "debouche": 15,
        "carriere": 12,
        "competence": 10,
        "secteur": 8,
        "insertion-professionnelle": 10,

        # Domaines d'etudes
        "informatique": 10,
        "intelligence-artificielle": 10,
        "medecine": 10,
        "pharmacie": 10,
        "architecture": 10,
        "economie": 10,
        "gestion": 10,
        "commerce": 10,
        "droit": 10,
        "science": 10,
        "technologie": 10,
        "industrie": 10,
        "tourisme": 8,
        "agriculture": 8,
        "design": 8,
        "communication": 8,

        # Etablissements
        "universite": 8,
        "ecole": 8,
        "faculte": 8,
        "etablissement": 8,
        "presentation": 5,
        "ensa": 8,
        "ensam": 8,
        "encg": 8,
        "fst": 8,
        "est": 8,
        "ens": 8,
        "cpge": 8,
        "bts": 8,
        "ofppt": 8,

        # Admissions et vie etudiante
        "admission": 5,
        "concours": 4,
        "inscription": 4,
        "candidature": 3,
        "seuil": 2,
        "bourse": 5,
        "logement": 5,
        "vie-etudiante": 5,

        # Orientation en arabe
        "توجيه": 15,
        "بعد البكالوريا": 15,
        "مسالك": 12,
        "مسلك": 12,
        "تخصصات": 12,
        "تكوين": 10,
        "دراسة": 10,
        "مهن": 15,
        "مهنة": 15,
        "آفاق": 15,
        "جامعة": 8,
        "جامعات": 8,
        "كلية": 8,
        "مدرسة": 8,
        "بكالوريا": 10,
        "دبلوم": 10,
        "ولوج": 5,
        "مباراة": 4,
        "تسجيل": 4,
        "منحة": 5,
        "سكن": 5
    }

    EXCLUDED_KEYWORDS = (
        "login", "logout", "contact",
        "privacy", "cookies", "register",
        "facebook", "instagram",
        "politique-confidentialite",
        "mentions-legales", "admin",
        "password", "newsletter", "search",
        "recrutement", "appel-offres",
        "marches-publics",
        "doctorat", "doctorale", "doctoral",
        "formation-continue",
        "formation-executive",
        "these", "theses",
        "دكتوراه",
        "التكوين المستمر"
        "app", "application", "dashboard",
        "account", "profil", "connexion",
        "abonnement", "subscription",
        "checkout", "payment"
    )

    LOW_PRIORITY_KEYWORDS = (
        "resultats",
        "liste-attente",
        "liste-admis",
        "liste-principale",
        "convocation",
        "correction",
        "ceremonie",
        "conference",
        "seminaire",
        "evenement",
        "communique",
        "نتائج",
        "لوائح"
    )

    def normalize(self, text: str) -> str:

        text = unicodedata.normalize("NFKD", text)

        text = "".join(
            char for char in text
            if not unicodedata.combining(char)
        ).lower()

        return re.sub(r"[\s_]+", "-", text)

    def matches(self, text: str, keyword: str) -> bool:

        keyword = self.normalize(keyword)

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword)
            + r"(?:s|es)?"
            + r"(?!\w)"
        )

        return bool(re.search(pattern, text))

    def calculate_score(self, url: str) -> int:

        parsed = urlsplit(url)

        normalized_url = self.normalize(
    unquote(parsed.path)
    )

        if any(
            self.matches(normalized_url, word)
            for word in self.EXCLUDED_KEYWORDS
        ):
            return 0

        score = sum(
            weight
            for keyword, weight in self.PRIORITY_KEYWORDS.items()
            if self.matches(normalized_url, keyword)
        )

        if any(
            self.matches(normalized_url, word)
            for word in self.LOW_PRIORITY_KEYWORDS
        ):
            score -= 15

        return max(score, 0)

    def is_relevant(self, url: str) -> bool:

        return self.calculate_score(url) > 0

    def filter(self, links: list[str]) -> list[str]:

        unique_links = list(dict.fromkeys(links))

        scored_links = [
            (link, self.calculate_score(link))
            for link in unique_links
        ]

        relevant_links = [
            (link, score)
            for link, score in scored_links
            if score > 0
        ]

        relevant_links.sort(
            key=lambda item: item[1],
            reverse=True
        )

        return [
            link for link, score in relevant_links
        ]
