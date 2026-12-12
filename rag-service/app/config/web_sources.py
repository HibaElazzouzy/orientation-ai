
WEB_SOURCES = [
    # Plateformes d'orientation
    {
        "id": "tawjihnet",
        "name": "Tawjihnet",
        "url": "https://www.tawjihnet.net/",
        "category": "orientation",
        "source_type": "secondary",
        "enabled": False
    },
    {
        "id": "tawjih_info",
        "name": "Tawjih Info",
        "url": "https://www.tawjih.info/",
        "category": "orientation",
        "source_type": "secondary",
        "enabled": False
    },

    # Organismes officiels
    {
        "id": "ofppt",
        "name": "OFPPT",
        "url": "https://www.ofppt.ma/",
        "category": "formation_professionnelle",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "enssup",
        "name": "Ministère de l'Enseignement Supérieur",
        "url": "https://www.enssup.gov.ma/",
        "category": "enseignement_superieur",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "onousc",
        "name": "ONOUSC",
        "url": "https://www.onousc.ma/",
        "category": "bourses_logement",
        "source_type": "official",
        "enabled": False
    },

    # Universités publiques
    {
        "id": "usmba",
        "name": "Université Sidi Mohamed Ben Abdellah",
        "url": "https://admission.usmba.ac.ma/offre-de-formation",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": True
    },
    {
        "id": "um5",
        "name": "Université Mohammed V",
        "url": "https://www.um5.ac.ma/um5/node/250",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": True
    },
    {
        "id": "uh2c",
        "name": "Université Hassan II",
        "url": "https://www.univh2c.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "uca",
        "name": "Université Cadi Ayyad",
        "url": "https://www.uca.ma/fr/formations",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": True
    },
    {
        "id": "umi",
        "name": "Université Moulay Ismaïl",
        "url": "https://www.umi.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "uit",
        "name": "Université Ibn Tofail",
        "url": "https://www.uit.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "uae",
        "name": "Université Abdelmalek Essaâdi",
        "url": "https://www.uae.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "ump",
        "name": "Université Mohammed Premier",
        "url": "https://www.ump.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "uiz",
        "name": "Université Ibn Zohr",
        "url": "https://www.uiz.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "uh1",
        "name": "Université Hassan Premier",
        "url": "https://www.uh1.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "usms",
        "name": "Université Sultan Moulay Slimane",
        "url": "https://www.usms.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    },
    {
        "id": "ucd",
        "name": "Université Chouaib Doukkali",
        "url": "https://www.ucd.ac.ma/",
        "category": "universite_publique",
        "source_type": "official",
        "enabled": False
    }
]

# Sources specialisees en orientation post-bac
WEB_SOURCES.extend([
    {
        "id": "bacguide",
        "name": "BacGuide",
        "url": "https://bacguide.ma/fr/sujets-orientation/",
        "category": "orientation_post_bac",
        "source_type": "secondary",
        "enabled": False
    },
    {
        "id": "tawjih_guides",
        "name": "Tawjih Info - Guides",
        "url": "https://www.tawjih.info/guideorientationscolaire.php",
        "category": "parcours_post_bac",
        "source_type": "secondary",
        "enabled": False
    },
    {
        "id": "tawjih_pro",
        "name": "Tawjih Pro",
        "url": "https://tawjih.pro/fr/actualites/guide-etudes-apres-baccalaureat-filieres-scientifiques/",
        "category": "filieres_debouches",
        "source_type": "secondary",
        "enabled": False
    },
    {
        "id": "uir_tawjihi",
        "name": "UIR Tawjihi",
        "url": "https://tawjihi.uir.ac.ma/index.php/fr/presentation-uir-tawjihi",
        "category": "metiers_orientation",
        "source_type": "institutional",
        "enabled": False
    },
    {
        "id": "uir_orientation",
        "name": "UIR - Guide orientation",
        "url": "https://www.uir.ac.ma/fr/page/Orientation-Post-Bac-Guide-pratique-pour-choisir-la-bonne-filiere-apres-le-baccalaureat",
        "category": "conseils_orientation",
        "source_type": "institutional",
        "enabled": False
    }
])

# Sources actives pour la collecte d'orientation
ACTIVE_SOURCE_IDS = {
    "tawjih_guides",
    "tawjih_pro",
    "uir_tawjihi",
    "uir_orientation"
}

for source in WEB_SOURCES:
    source["enabled"] = source["id"] in ACTIVE_SOURCE_IDS