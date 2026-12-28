---
name: beeld-voorbereiden
description: >-
  Gebruik deze skill altijd wanneer foto's, afbeeldingen of een ZIP-archief met beelden
  worden toegevoegd of vervangen op de website van Veld & Duin. Herschalt beelden naar
  max. 1920px, past de juiste draairichting toe, verwijdert GPS-/camera-metadata en
  plaatst ze met propere bestandsnamen in de juiste map onder img/.
---

# Beelden voorbereiden

Gebruik dit stappenplan voor elke nieuwe of vervangen foto op `www.veldenduin.be`.

## Stappen

1. **Kies de juiste doelmap onder `img/`**
   Volg de bestaande structuur van de site:
   - Te koop caravans/chalets: `img/overnachten/te-koop/<ID>/`
   - Verhuur / kamperen / residentieel: `img/overnachten/<categorie>/`
   - Voorzieningen: `img/voorzieningen/<onderdeel>/`
   - Tijdslijn: `img/tijdslijn/<jaar>/`
   - Banners: `img/banner/`

2. **Verwerk de beelden met het helper-script**
   Gebruik [`scripts/prep_images.py`](./scripts/prep_images.py). Het script ondersteunt losse foto's, mappen en `.zip`-archieven:
   ```bash
   python3 .agents/skills/beeld-voorbereiden/scripts/prep_images.py <bron> --out <doelmap>
   ```
   Wat het script automatisch doet:
   - Herschalen naar maximaal **1920px** (langste zijde; kleinere foto's worden niet vergroot).
   - EXIF-draairichting toepassen zodat staande foto's niet op hun kant belanden.
   - EXIF- en GPS-metadata verwijderen (privacy).
   - `.heic`/`.heif`, `.bmp`, `.tif`/`.tiff` omzetten naar `.jpg` (kwaliteit 85, geoptimaliseerd).
   - `.png` (met eventuele transparantie) en `.webp` behouden.
   - Bestandsnamen opschonen naar kleine letters zonder spaties of accenten (gebruik `--keep-names` alleen als exacte bestaande namen behouden moeten blijven, zoals genummerde caravanfoto's).
   - Gebruikt standaard Python/Pillow en valt automatisch terug op ImageMagick (`magick`/`convert`).

3. **Controleer het resultaat**
   - Bekijk de uitvoer van het script: elke foto moet `<= 1920px` zijn.
   - Komt er een waarschuwing dat een bestand nog zwaarder is dan `1024 KB`? Controleer of het om een zware PNG-foto gaat die beter `.jpg` kan worden (of verlaag de kwaliteit lichtjes).
   - **Let op voor `images[0]`:** De **eerste** foto in de `images:`-lijst van de kopgegevens van een pagina wordt automatisch gebruikt als achtergrondfoto op overzichtstegels én als voorbeeldbeeld wanneer de pagina gedeeld wordt op Facebook of WhatsApp. Overleg kort als onduidelijk is welke foto bovenaan moet staan.
   - Gebruik bij inline foto's in de tekst altijd een korte, beschrijvende `alt`-tekst (bijv. `![Buitenzicht van chalet B53](/img/...)`).

4. **Tijdelijke bronbestanden opruimen**
   - Controleer of er geen originele `.zip` of onbewerkte foto's in de hoofdmap van het project blijven staan. Ruim ze op nadat ze netjes verwerkt zijn in `img/`.

## Controle van bestaande beelden

Om later snel na te kijken of gewijzigde foto's niet te groot zijn:
```bash
python3 .agents/skills/beeld-voorbereiden/scripts/prep_images.py --check <pad1> <pad2>
```
