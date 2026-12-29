# Cineplex Kinoprogramm für Home Assistant

Holt das Programm eines Cineplex-Kinos von [cineplex.de](https://www.cineplex.de) in Home Assistant.
Die Sensoren haben denselben Aufbau wie die [Kinoheld-Integration](https://github.com/DHansel91/kinoheld-ha), damit die `kinoheld-card` sie anzeigen kann.

Inoffizielles Projekt, nicht mit Cineplex verbunden. Es gibt keine offizielle Schnittstelle: Die Integration liest die Daten aus der normalen Programmseite. Nach einem Umbau der Website kann eine Anpassung nötig sein.

## Installation

**HACS:** ⋮ → Benutzerdefinierte Repositories → `https://github.com/DHansel91/cineplex-ha`, Kategorie *Integration* → installieren → Home Assistant neu starten.

**Manuell:** `custom_components/cineplex` nach `<config>/custom_components/cineplex` kopieren → Home Assistant neu starten.

## Einrichtung

Einstellungen → Geräte & Dienste → Integration hinzufügen → **Cineplex Kinoprogramm** → Stadt wählen. In Städten mit mehreren Kinos folgt die Auswahl eines Kinos oder aller Kinos.

Unter **Konfigurieren**:

| Option | Standard | Bedeutung |
|---|---|---|
| Aktualisierungsintervall | 60 Minuten | mindestens 30 Minuten |
| Zeitraum in Tagen | 0 | 0 = alle veröffentlichten Vorstellungen |

## Sensoren

| Entität (Beispiel) | Zustand | Attribute |
|---|---|---|
| `sensor.cineplex_amberg_programm` | Anzahl Filme | `cinema_name`, `cinema_id`, `movie_count`, `movies`, `last_updated` |
| `sensor.cineplex_amberg_nachste_vorstellung` | Filmtitel | `next_show`, `duration`, `genres`, `poster_url`, `url`, `auditorium`, `ticket_url` |

Zusätzlich zum Kinoheld-Format: `age_rating` je Film sowie `auditorium`, `cinema`, `bookable` und `url` (Ticketkauf) je Vorstellung.
Das Attribut `movies` wird nicht in der Datenbank aufgezeichnet, weil es dafür zu groß ist.

## Karte

```yaml
type: custom:kinoheld-card
entity: sensor.cineplex_amberg_programm
title: ""
icon: ""
show_header: false
max_movies: 10
exclude_genres: []
exclude_ids: []
exclude_titles: []
exclude_flag_codes:
  - met-opera
```

Codes für `exclude_flag_codes`: `3d`, `4dx`, `dolby-atmos`, `d-box`, `original` (OV), `omu`, `omeu`, `met-opera` sowie die Cineplex-Reihen, z. B. `sneaks`, `anime`, `english-showtimes`, `klassik-co`, `best-of-cinema`.

## Tests

```bash
pip install pytest-homeassistant-custom-component
pytest
```

## Lizenz

MIT
