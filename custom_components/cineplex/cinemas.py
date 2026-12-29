"""Cities and cinemas of cineplex.de, as of 2026-12-29.

Home Assistant cannot load this list itself, so it is part of the integration.
"""

from __future__ import annotations

# city slug: (city name, {cinema id: cinema name})
CITIES: dict[str, tuple[str, dict[str, str]]] = {
    "aachen": (
        "Aachen",
        {
            "cineplex-alsdorf": "Cineplex Alsdorf",
            "capitol-aachen": "Capitol Aachen",
            "eden-palast-aachen": "Eden Palast Aachen",
            "cineplex-aachen": "Cineplex Aachen",
        },
    ),
    "aichach": ("Aichach", {"cineplex-aichach": "Cineplex Aichach"}),
    "alsdorf": ("Alsdorf", {"cineplex-alsdorf": "Cineplex Alsdorf"}),
    "amberg": ("Amberg", {"cineplex-amberg": "Cineplex Amberg"}),
    "arnsberg": (
        "Arnsberg",
        {"residenz-kinocenter-arnsberg": "Residenz Kinocenter Arnsberg"},
    ),
    "bad-hersfeld": (
        "Bad Hersfeld",
        {"cineplex-bad-hersfeld": "Cineplex Bad Hersfeld"},
    ),
    "bad-kreuznach": (
        "Bad Kreuznach",
        {"cineplex-bad-kreuznach": "Cineplex Bad Kreuznach"},
    ),
    "badenbaden": ("Baden-Baden", {"cineplex-badenbaden": "Cineplex Baden-Baden"}),
    "baunatal": ("Baunatal", {"cineplex-baunatal": "Cineplex Baunatal"}),
    "bayreuth": (
        "Bayreuth",
        {"cineplex-bayreuth": "Cineplex Bayreuth", "franz-gloria": "Franz & Gloria"},
    ),
    "bergisch-gladbach": (
        "Bergisch Gladbach",
        {"schlosspassage-bergisch-gladbach": "Schlosspassage Bergisch Gladbach"},
    ),
    "berlin-alhambra": ("Berlin Alhambra", {"cineplex-alhambra": "Cineplex Alhambra"}),
    "berlin-neukoelln": (
        "Berlin Neukölln",
        {"cineplex-neukoelln": "Cineplex Neukölln"},
    ),
    "berlin-spandau": ("Berlin Spandau", {"cineplex-spandau": "Cineplex Spandau"}),
    "berlin-steglitz": (
        "Berlin Steglitz",
        {
            "cineplex-titania": "Cineplex Titania",
            "adria-filmtheater-berlin": "Adria Filmtheater Berlin",
        },
    ),
    "biberach": ("Biberach", {"cineplex-biberach": "Cineplex Biberach"}),
    "bremen": ("Bremen", {"cineplex-cinespace-bremen": "Cineplex Cinespace Bremen"}),
    "brilon": ("Brilon", {"cineplex-brilon": "Cineplex Brilon"}),
    "bruchsal": ("Bruchsal", {"cineplex-bruchsal": "Cineplex Bruchsal"}),
    "dettelbach": ("Dettelbach", {"cineworld-dettelbach": "Cineworld Dettelbach"}),
    "dresden": (
        "Dresden",
        {
            "cineplex-rundkino": "Cineplex Rundkino",
            "cineplex-kristallpalast": "Cineplex Kristallpalast",
        },
    ),
    "eisenach": ("Eisenach", {"capitol-eisenach": "Capitol Eisenach"}),
    "elmshorn": ("Elmshorn", {"cineplex-elmshorn": "Cineplex Elmshorn"}),
    "erding": ("Erding", {"cineplex-erding": "Cineplex Erding"}),
    "eschwege": ("Eschwege", {"cinemagic-eschwege": "Cinemagic Eschwege"}),
    "euskirchen": ("Euskirchen", {"galleria-euskirchen": "Galleria Euskirchen"}),
    "falkensee": ("Falkensee", {"ala-falkensee": "ALA Falkensee"}),
    "freyung": ("Freyung", {"cineplex-freyung": "Cineplex Freyung"}),
    "friedrichshafen": (
        "Friedrichshafen",
        {"cineplex-friedrichshafen": "Cineplex Friedrichshafen"},
    ),
    "fritzlar": ("Fritzlar", {"cineplex-royal-fritzlar": "Cineplex Royal Fritzlar"}),
    "fuerth": ("Fürth", {"cineplex-fuerth": "Cineplex Fürth"}),
    "germering": ("Germering", {"cineplex-germering": "Cineplex Germering"}),
    "goslar": ("Goslar", {"cineplex-goslar": "Cineplex Goslar"}),
    "gotha": ("Gotha", {"cineplex-gotha": "Cineplex Gotha"}),
    "hamm": ("Hamm", {"cineplex-hamm": "Cineplex Hamm"}),
    "kassel": ("Kassel", {"cineplex-capitol-kassel": "Cineplex Capitol Kassel"}),
    "koeln": ("Köln", {"cineplex-koeln": "Cineplex Köln"}),
    "koenigsbrunn": ("Königsbrunn", {"cineplex-koenigsbrunn": "Cineplex Königsbrunn"}),
    "kulmbach": ("Kulmbach", {"cineplex-kulmbach": "Cineplex Kulmbach"}),
    "leipzig": ("Leipzig", {"cineplex-leipzig": "Cineplex Leipzig"}),
    "leverkusen": ("Leverkusen", {"kinopolis-leverkusen": "Kinopolis Leverkusen"}),
    "limburg": ("Limburg", {"cineplex-limburg": "Cineplex Limburg"}),
    "lippstadt": (
        "Lippstadt",
        {
            "cineplex-lippstadt": "Cineplex Lippstadt",
            "cinema-studio-lippstadt": "Cinema & Studio Lippstadt",
        },
    ),
    "loerrach": ("Lörrach", {"cineplex-loerrach": "Cineplex Lörrach"}),
    "mannheim": ("Mannheim", {"cineplex-mannheim": "Cineplex Mannheim"}),
    "marburg": (
        "Marburg",
        {
            "cineplex-marburg": "Cineplex Marburg",
            "capitol-filmkunsttheater": "Capitol Filmkunsttheater",
            "open-air-kino-marburg": "Open Air Kino Marburg",
        },
    ),
    "meitingen": ("Meitingen", {"cineplex-meitingen": "Cineplex Meitingen"}),
    "memmingen": ("Memmingen", {"cineplex-memmingen": "Cineplex Memmingen"}),
    "muenster": (
        "Münster",
        {
            "cineplex-muenster": "Cineplex Münster",
            "cinema-muenster": "Cinema Münster",
            "schlosstheater-muenster": "Schloßtheater Münster",
            "sommernachtskino-muenster": "Sommernachtskino Münster",
        },
    ),
    "naumburg": ("Naumburg", {"cineplex-naumburg": "Cineplex Naumburg"}),
    "neckarsulm": ("Neckarsulm", {"cineplex-neckarsulm": "Cineplex Neckarsulm"}),
    "neu-ulm": ("Neu-Ulm", {"dietrichtheater-neuulm": "Dietrich-Theater Neu-Ulm"}),
    "neufahrn": ("Neufahrn", {"cineplex-neufahrn": "Cineplex Neufahrn"}),
    "neumarkt": ("Neumarkt", {"cineplex-neumarkt": "Cineplex Neumarkt"}),
    "neustadt": ("Neustadt", {"cineplex-neustadt": "Cineplex Neustadt"}),
    "nuernberg": (
        "Nürnberg",
        {"admiral-boutique-kino-nuernberg": "Admiral Boutique Kino Nürnberg"},
    ),
    "olpe": ("Olpe", {"cineplex-olpe": "Cineplex Olpe"}),
    "paderborn": (
        "Paderborn",
        {
            "pollux-by-cineplex-paderborn": "Pollux by Cineplex Paderborn",
            "open-air-kino-paderborn": "Open Air Kino Paderborn",
        },
    ),
    "passau": (
        "Passau",
        {
            "cineplex-passau": "Cineplex Passau",
            "promenade-lichtspiele": "Promenade Lichtspiele",
            "scharfrichter-kino": "Scharfrichter Kino",
            "openair-passau": "Open-Air Passau",
        },
    ),
    "penzing": ("Penzing", {"cineplex-penzing": "Cineplex Penzing"}),
    "pfaffenhofen": (
        "Pfaffenhofen",
        {"cineplex-pfaffenhofen": "Cineplex Pfaffenhofen"},
    ),
    "pforzheim": (
        "Pforzheim",
        {"rexfilmpalast-by-cineplex": "rex-Filmpalast by Cineplex"},
    ),
    "reutlingen": (
        "Reutlingen",
        {"cineplex-planie-reutlingen": "Cineplex Planie Reutlingen"},
    ),
    "rudolstadt": ("Rudolstadt", {"cineplex-rudolstadt": "Cineplex Rudolstadt"}),
    "saalfeld": ("Saalfeld", {"cineplex-saalfeld": "Cineplex Saalfeld"}),
    "siegburg": ("Siegburg", {"cineplex-siegburg": "Cineplex Siegburg"}),
    "singen": ("Singen", {"cineplex-singen": "Cineplex Singen"}),
    "suhl": ("Suhl", {"cineplex-suhl": "Cineplex Suhl"}),
    "troisdorf": ("Troisdorf", {"cineplex-troisdorf": "Cineplex Troisdorf"}),
    "ulm": (
        "Ulm",
        {
            "obscura-ulm": "Obscura Ulm",
            "mephisto-ulm": "Mephisto Ulm",
            "donau-film-und-sterne": "Donau Film und Sterne",
        },
    ),
    "vilsbiburg": ("Vilsbiburg", {"cineplex-vilsbiburg": "Cineplex Vilsbiburg"}),
    "waldkraiburg": (
        "Waldkraiburg",
        {"cineplex-waldkraiburg": "Cineplex Waldkraiburg"},
    ),
    "warburg": ("Warburg", {"cineplex-warburg": "Cineplex Warburg"}),
    "wiesbaden": (
        "Wiesbaden",
        {"apollo-kinocenter": "Apollo Kinocenter", "arkaden": "Arkaden"},
    ),
}
