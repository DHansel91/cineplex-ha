# Cineplex Kinoprogramm für Home Assistant

Zeigt das Programm eines Cineplex-Kinos in Home Assistant. Die Sensoren haben denselben Aufbau wie die [Kinoheld-Integration](https://github.com/DHansel91/kinoheld-ha), damit die `kinoheld-card` sie anzeigen kann.

Inoffizielles Projekt, nicht mit Cineplex verbunden.

## So kommen die Daten herein

Cineplex lehnt automatische Abrufe durch Home Assistant ab. Deshalb ruft diese Integration cineplex.de nie selbst auf. Du öffnest die Programmseite in deinem Browser und klickst auf ein Lesezeichen, das sie an dein Home Assistant im Heimnetz übergibt. Vorstellungen, die begonnen haben, verschwinden danach von selbst.

## Installation

**HACS:** ⋮ → Benutzerdefinierte Repositories → `https://github.com/DHansel91/cineplex-ha`, Kategorie *Integration* → installieren → Home Assistant neu starten.

**Manuell:** `custom_components/cineplex` nach `<config>/custom_components/cineplex` kopieren → Home Assistant neu starten.

## Einrichtung

1. Einstellungen → Geräte & Dienste → Integration hinzufügen → **Cineplex Kinoprogramm** → Stadt wählen.
2. Die angezeigte Adresse in einem neuen Tab öffnen. Später führt die Schaltfläche **Besuchen** auf der Geräteseite dorthin.
3. Die Schaltfläche **Kino → Home Assistant** in die Lesezeichenleiste ziehen.

Öffne die Importseite über die Adresse, unter der du Home Assistant normalerweise nutzt, denn sie wird im Lesezeichen gespeichert. Ändert sie sich, lege das Lesezeichen neu an.

## Programm importieren

1. Lesezeichen anklicken: Die Programmseite von Cineplex öffnet sich.
2. Dort noch einmal anklicken: Das Programm wird übertragen, ein Fenster zeigt das Ergebnis.

Der Import geht nur im Heimnetz. Ohne Lesezeichen kannst du die gespeicherte Programmseite auf der Importseite hochladen.

Die Importadresse enthält einen geheimen Schlüssel. Gib sie nicht weiter.

## Sensoren

| Entität (Beispiel) | Zustand | Attribute |
|---|---|---|
| `sensor.cineplex_amberg_programm` | Anzahl Filme | `cinema_name`, `cinema_id`, `movie_count`, `movies`, `last_updated` |
| `sensor.cineplex_amberg_nachste_vorstellung` | Filmtitel | `next_show`, `duration`, `genres`, `poster_url`, `url`, `auditorium`, `ticket_url` |
| `sensor.cineplex_amberg_letzter_import` | Zeitpunkt des letzten Imports | – |

Zusätzlich zum Kinoheld-Format: `age_rating` je Film sowie `auditorium`, `cinema`, `bookable` und `url` (Ticketkauf) je Vorstellung.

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
