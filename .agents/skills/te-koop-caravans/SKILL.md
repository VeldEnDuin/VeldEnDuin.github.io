---
name: te-koop-caravans
description: >-
  Workflow en instructies voor het toevoegen, wijzigen of verwijderen van te koop staande
  caravans en chalets op de website van Veld & Duin. Gebruik deze skill wanneer er een
  verkoopupdate is via Google Drive / Google Sheets (of met een PDF-fiche en/of foto-archief
  als alternatief), of wanneer een verkochte caravan uit de verkoop moet worden gehaald.
---

# Workflow: Caravans & Chalets Te Koop

Deze workflow beschrijft hoe een verkoopitem (caravan of chalet) wordt gepubliceerd of verwijderd op de website van Camping Veld & Duin.

---

## 1. Benodigde Invoer

### Primair: rechtstreeks via Google Drive & Google Sheets (PDF/ZIP overslaan)

De verkoopvoorbereiding staat in een gedeelde Google Drive-map **`Te koop - website`**. Als de `gdrive`- en `gsheets`-plugins beschikbaar zijn, lees de gegevens en foto's dan rechtstreeks daaruit — exporteren naar PDF of ZIP is niet nodig.

> **Privacyregel (belangrijk):** Sla **nooit** Google Drive-links, map-ID's of spreadsheet-ID's op in deze publieke repository. Zoek de map bij gebruik op via naam of vraag de gebruiker om de Drive-link als die niet direct gevonden wordt.

Stappen om de invoer op te halen:

1. **Zoek de map `Te koop - website` op** via `gdrive`:
   ```bash
   gdrive readonly search --name-contains "Te koop - website" --json
   ```
   *(Wordt de map niet gevonden of is er geen toegang? Vraag de gebruiker dan om de Drive-link in de chat te delen.)*
2. **Lees het rekenblad `te koop-website`:**
   - Het rekenblad bevat één tabblad per eenheid (bijv. `G18`, `B53`).
   - Vraag de lijst van tabbladen op met `gsheets readonly list-sheets <SHEET_ID>`.
   - Lees het tabblad van de gewenste eenheid met `gsheets readonly read <SHEET_ID> '<TAB>!A1:J40'`.
   - Elk tabblad bevat de `NL`-, `FR`- en `DE`-kolommen voor de titel, preview-lijst (prijs, type, beschikbaarheid) en de volledige infofiche.
3. **Zoek de fotomap van de eenheid naast het rekenblad:**
   - Liste de inhoud van de map `Te koop - website` met `gdrive readonly ls <ROOT_FOLDER_ID> --json`.
   - **Let op:** De mapnaam kan een spatie bevatten (bijv. `B 53` tegenover tabblad `B53`).
4. **Korte kwaliteitscheck op de gegevens uit het rekenblad:**
   - Vervang eventuele regeleindes binnen cellen door een spatie zodat elke rij van de Markdown-tabel op één regel blijft.
   - Controleer of het jaartal bij `Standplaatsvergoeding` actueel is (bij gekopieerde tabbladen staat soms nog een vorig jaar; stem bij twijfel kort af met de gebruiker).

### Alternatief (fallback): lokale PDF-fiche en ZIP-archief

Wanneer Google Drive niet beschikbaar is of bestanden los in de hoofdmap van het project worden aangeleverd:
1. **PDF infofiche**: Bevat de specificaties in drie talen (NL, FR, DE), previewtitels, prijzen, beschikbaarheid en eventuele instructies (zoals *"A21 weghalen website!"*).
2. **ZIP foto-archief**: Bevat de foto's (meestal 7 à 9 stuks, genummerd van `01-..` tot `08-..`).

---

## 2. Foto's verwerken & optimaliseren

1. **Doelmap aanmaken**:
   `img/overnachten/te-koop/<ID>/` (bijvoorbeeld `img/overnachten/te-koop/D22/`).

2. **Foto's ophalen (bij gebruik van Google Drive)**:
   Download de foto's van de eenheid naar een tijdelijke map buiten de repository:
   ```bash
   mkdir -p /tmp/te-koop-<ID>
   gdrive readonly ls <UNIT_FOLDER_ID> --json
   gdrive readonly download <FILE_ID> --out /tmp/te-koop-<ID>/<BESTANDSNAAM>
   ```
   *(Originele Drive-foto's kunnen erg groot zijn — soms meer dan 10 MB — en gemengde `.jpg`/`.jpeg`-extensies hebben. Verwerk ze daarom altijd via stap 3.)*

3. **Foto's verwerken & optimaliseren**:
   Gebruik altijd de centrale skill `beeld-voorbereiden` (`scripts/prep_images.py`). Dat herschaalt foto's automatisch naar **max. 1920px** (JPG kwaliteit ~85%), past de juiste draairichting (EXIF) toe en verwijdert GPS-/camera-metadata:

   ```bash
   # Vanuit de tijdelijke Google Drive-map:
   python3 .agents/skills/beeld-voorbereiden/scripts/prep_images.py /tmp/te-koop-<ID> --out img/overnachten/te-koop/<ID> --keep-names

   # Of bij fallback met een lokaal ZIP-archief:
   python3 .agents/skills/beeld-voorbereiden/scripts/prep_images.py <ZIPFILE> --out img/overnachten/te-koop/<ID> --keep-names
   ```

   *(Verwijder `--keep-names` als de bestandsnamen spaties of accenten bevatten — het script schoont ze dan automatisch op.)*

   **Let op voor `images[0]`:** De eerste foto in de `images:`-lijst wordt automatisch gebruikt als achtergrondfoto van de tegel op de overzichtspagina "Te Koop" én als voorbeeldbeeld bij delen op Facebook/WhatsApp.

   Ruim de tijdelijke map `/tmp/te-koop-<ID>` nadien weer op (`rm -rf /tmp/te-koop-<ID>`).

---

## 3. Pagina's aanmaken (NL, FR, DE)

Maak drie markdown-bestanden aan:
- **NL**: `nl/overnachten/te-koop/caravan<ID>.md`
- **FR**: `fr/hebergement/a-vendre/caravan<ID>.md`
- **DE**: `de/uebernachten/zu-kaufen/caravan<ID>.md`



Het type is trouwens niet altijd caravan -- dat staat duidelijk in het tabblad van het rekenblad (of in de pdf).
Soms heet het bestand dus `chalet<ID>.md`.

### Structuur van de bestanden:

```markdown
---
layout: page
title: Caravan <ID>
preview:
    title: Caravan <ID>
    list:
        - "prijs: € <bedrag>"
        - "type 2"
        - "beschikbaar: <status>"

images:
    - /img/overnachten/te-koop/<ID>/01-...jpg
    - /img/overnachten/te-koop/<ID>/02-...jpg
    # ... alle foto's

insert:
    - page-images-top

---

{% include links.md %}

## Infofiche

CARAVAN <ID>                | INFO        |
:---------------------------|:------------|
Merk                        |...
Type                        |...
Bouwjaar                    |...
Afmetingen caravan          |...
Caravan onderaan afgemaakt? |ja
Lades onder caravan         |ja / neen
Terras                      |ja / neen
Aantal slaapkamers          |...
Verdeling bedden            |...
Ramen                       |dubbel glas
Soort verwarming            |gas
Inboedel caravan            |...
Standplaatsvergoeding <jaar>|inbegrepen
```

### Veldvertalingen Tabel:

| Nederlands | Frans | Duits |
| :--- | :--- | :--- |
| **Titel** | `Caravan D22` | `Caravane D22` | `Caravan D22` |
| **Kop Fiche** | `## Infofiche` | `## Fiche info` | `## Infoformular` |
| **Tabelkop** | `CARAVAN D22 \| INFO` | `CARAVANE D22 \| INFO` | `CARAVAN D22 \| INFO` |
| Merk | Marque | Marke |
| Type | Type | Typ |
| Bouwjaar | Année de construction | Baujahr |
| Afmetingen caravan | Dimensions caravane | Abmessungen Caravan |
| Caravan onderaan afgemaakt? | Dessous de caravane fini | Caravan unten fertiggestellt |
| Lades onder caravan | Tiroirs sous caravane | Schubladen unter caravan |
| Terras | Terrasse | Terrasse |
| Aantal slaapkamers | Nombre de chambres à coucher | Anzahl Schlafzimmer |
| Verdeling bedden | Distribution des lits | Verteilung von Betten |
| Ramen | Fenêtres | Fenster |
| Soort verwarming | Chauffage | Heizung |
| Inboedel caravan | Mobilier de caravane | Hausrat |
| Standplaatsvergoeding 2026 | Indemnité de résidence 2026 | Standgebühr 2026 |
| *ja / neen* | *oui / non* | *ja / nein* |
| *dubbel glas* | *double vitrage* | *Doppelverglasung* |
| *gas* | *gaz* | *Gas* |
| *inbegrepen* | *inclus* | *inbegriffen* |

---

## 4. Linkcode & Menu koppelen

De overzichtspagina van "Te Koop" toont tegels dynamisch via `_data/menu.yml` en `_data/linkcode.yml`.

1. **`_data/linkcode.yml`**:
   Onder de sectie `# [2.5] submenu overnachten -> te koop`:
   - Voeg de nieuwe linkcode toe (hergebruik/activeer eventueel de uitgecommentarieerde regels van de vorige verkoop):
     ```yaml
     d_22:
       nl: /nl/overnachten/te-koop/caravanD22.html
       fr: /fr/hebergement/a-vendre/caravanD22.html
       de: /de/uebernachten/zu-kaufen/caravanD22.html
     ```
   - Commentarieer de linkcode van een eventueel verkochte caravan uit (zie sectie 5).

2. **`_data/menu.yml`**:
   Zoek naar `linkcode: te_koop` en pas het `submenu:` aan (voeg toe of activeer de uitgecommentarieerde regel):
   ```yaml
       - linkcode: te_koop
         submenu:
           - linkcode: te_koop
           - linkcode: d_22
   ```

---

## 5. Verkochte Caravans archiveren ("weghalen")

* **Conventie**: Verkochte caravans worden **enkel uit het menu en linkcode gehaald** (`_data/menu.yml` en `_data/linkcode.yml`).
* De markdown-bestanden en foto's in `img/overnachten/te-koop/` **blijven in het project bewaard** als historisch archief (verwijder deze dus niet fysiek tenzij expliciet gevraagd).

### Stappenplan bij verkoop:
1. **`_data/linkcode.yml`**: Commentarieer het blok van de caravan uit met `#` onder `# [2.5] submenu overnachten -> te koop` (in plaats van wissen). Dit behoudt direct de context en het formaat als template voor de volgende keer.
   ```yaml
   # d_22:
   #   nl: /nl/overnachten/te-koop/caravanD22.html
   #   fr: /fr/hebergement/a-vendre/caravanD22.html
   #   de: /de/uebernachten/zu-kaufen/caravanD22.html
   ```
2. **`_data/menu.yml`**: Commentarieer de regel uit met `#` onder `linkcode: te_koop`:
   ```yaml
       - linkcode: te_koop
         submenu:
           - linkcode: te_koop
           # - linkcode: d_22
   ```

### Speciale situatie: De LAATSTE caravan is verkocht (0 items te koop)
Als er geen caravans meer te koop staan:
* Laat in `_data/menu.yml` het `submenu:` **altijd intact** met enkel `- linkcode: te_koop` (en optioneel de uitgecommentarieerde vorige caravan):
  ```yaml
      - linkcode: te_koop
        submenu:
          - linkcode: te_koop
          # - linkcode: d_22
  ```
  *(Verwijder `submenu:` dus niet volledig! `_includes/level3-tiles.html` heeft `lvl2.submenu` nodig om te renderen).*
* De tegel-inclusie detecteert automatisch dat er 0 actieve panden zijn en toont netjes de ingebouwde fallback-tekst (bijv. *"Momenteel zijn er geen caravans of chalets te koop"*). Er hoeft niets aan de `te-koop.md` bestanden aangepast te worden.

---

## 6. Opruimen, Valideren & Lokaal Nakijken

1. **Opruimen**:
   Verwijder de tijdelijke map `/tmp/te-koop-<ID>` en eventuele tijdelijke `.zip` of `.pdf` bestanden uit de root (deze horen niet in Git).
2. **Lokaal nakijken (clean rebuild verplicht!)**:
   Gebruik de skill `lokaal-nakijken` en voer **`./rundev.sh clean`** uit (omdat de overzichtspagina's de prelude van de caravan en `_data/menu.yml` / `_data/linkcode.yml` inlezen).
   Geef de gebruiker directe links om te controleren:
   - `http://localhost:4444/nl/overnachten/te-koop.html` (en FR/DE) — check dat de tegel of fallback-melding klopt.
   - Bij een nieuwe/aangepaste caravan: de directe link naar de caravanpagina in NL, FR en DE.
3. **Opslaan (nog niet online zetten!)**:
   Maak een kleine, duidelijke atomische commit voor deze verkoopupdate. **Voer geen `git push` uit** — stel dat uit tot de gebruiker klaar is voor de dag en gebruik dan de skill `dag-afronden-en-publiceren`.
