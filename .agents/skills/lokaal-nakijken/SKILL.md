---
name: lokaal-nakijken
description: >-
  Gebruik deze skill om de website van Veld & Duin lokaal op http://localhost:4444 te
  starten, opnieuw op te bouwen (met clean rebuild waar nodig) of te herstarten, en de
  gebruiker directe links te geven om aanpassingen na te kijken.
---

# Lokaal nakijken (`./rundev.sh`)

Jekyll gebruikt standaard een snelle incrementele opbouw (`--incremental`). Die mist echter vaak wijzigingen wanneer gegevens van onderliggende pagina's in overzichtspagina's of tegels worden getoond. Gebruik daarom onderstaande richtlijn.

## 1. Bepaal of een schone opbouw (`clean`) nodig is

Voer **altijd `./rundev.sh clean`** uit (met volledige herstart) zodra je iets wijzigt aan:
- **Kopgegevens (prelude)** van een pagina: `title`, `preview.*` (titel, tekst, lijst, prijsknop), `images[0]`, `description`, `picto`, `insert` of `remove`.
- **Gegevensbestanden** in `_data/` (`menu.yml`, `linkcode.yml`, `langs.yml`, `doen.yml`, `tijdslijn.yml`, `booking.yml`).
- **Herbruikbare blokken** in `_includes/` (bijv. `_includes/{nl,fr,de,en}/*-reuse.md`) of `_layouts/`.
- **`_config.yml`**.

Bij enkel een kleine tekstwijziging in de inhoud van één pagina volstaat een reeds draaiende `./rundev.sh`. Gebruik bij twijfel altijd `./rundev.sh clean`.

## 2. Server controleren, stoppen en (her)starten

1. Controleer of er al een lokale server draait op poort `4444`:
   ```bash
   pgrep -fa "jekyll serve" || true
   ```
2. Als de server nog niet draait, of als een `clean` rebuild / herstart nodig is:
   - Stop eerst een eventueel draaiende `jekyll serve`-server netjes (`pkill -f "jekyll serve"`).
   - Verwijder bij hardnekkige cacheproblemen ook `.jekyll-cache/`.
   - Start de server als achtergrondproces in de hoofdmap van de repository:
     ```bash
     ./rundev.sh clean
     ```
     (of `./rundev.sh` als je echt zeker bent dat er geen schone opbouw nodig is).
3. Wacht tot in de uitvoer `Server running... address http://0.0.0.0:4444/` verschijnt en controleer dat er **geen** rode YAML- of Liquid-fouten zijn. Als er een fout optreedt, los die eerst op en leg kort in gewone taal uit wat er misging.

## 3. Controleren & links delen met de gebruiker

1. Check kort dat de aangepaste pagina('s) effectief bereikbaar zijn (HTTP 200):
   ```bash
   curl -sI http://localhost:4444/<pad-naar-pagina>.html | head -n 5
   ```
2. Geef de gebruiker daarna **altijd** directe, klikbare links:
   - De aangepaste pagina('s) zelf (bijv. `http://localhost:4444/nl/...html`, en waar van toepassing ook de `fr`, `de`, `en` versie).
   - De **bovenliggende overzichtspagina** (bijv. `http://localhost:4444/nl/overnachten/te-koop.html` of de categoriepagina met tegels) zodat ze ook de preview/tegel en de prijsknop kan nakijken.
3. Vermeld kort dat als ze nog de oude versie ziet, ze even kan vernieuwen met `Ctrl+Shift+R`.
