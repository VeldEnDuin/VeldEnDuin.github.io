# Werkafspraken voor Camping Veld & Duin (`www.veldenduin.be`)

Deze website is een Jekyll-site die via GitHub Pages wordt gepubliceerd. Houd je altijd aan onderstaande afspraken — ook bij kleine of snelle aanpassingen.

## 1. Communicatie & veiligheid

- **Helder Nederlands zonder jargon:** Praat vriendelijk en duidelijk in gewone taal. Vermijd technische termen zoals *frontmatter*, *Liquid*, *rebase*, *staged changes* of *commit hash* naar de gebruiker toe. Gebruik liever termen als *"de kopgegevens bovenaan de pagina"*, *"tussenstap opgeslagen"*, *"wijzigingen van anderen eerst binnenhalen"* en *"online zetten"*.
- **Duidelijke samenvatting & preview-link:** Leg na elke aanpassing kort uit wat je hebt gewijzigd en geef altijd een directe lokale link (`http://localhost:4444/...`) zodat de gebruiker meteen kan nakijken (zie skill `lokaal-nakijken`).
- **Publieke website:** Alles in deze repository is publiek. Waarschuw kort als de gebruiker privégegevens (zoals een privé-telefoonnummer, persoonlijk e-mailadres of documenten met persoonsgegevens) op een pagina of in een bestand dreigt te zetten.

## 2. Begin van een werksessie

- Controleer bij het begin van een sessie `git status` en haal eerst recente wijzigingen van anderen binnen met `git pull --rebase` vóór je bestanden aanpast. Dat voorkomt conflicten tussen Marc en Els.
- Staan er nog onopgeslagen lokale wijzigingen open? Overleg dan eerst in gewone taal (niet stilzwijgend overschrijven of weggooien).

## 3. Veilige content vs. technische structuur

- **Vrij aanpasbaar (content):**
  - Pagina's in `nl/`, `fr/`, `de/`, `en/`
  - Nieuwsberichten in `_posts/`
  - Herbruikbare tekstblokken in `_includes/{nl,fr,de,en}/*-reuse.md`
  - Foto's en media in `img/`
  - Gegevensbestanden in `_data/` (`menu.yml`, `linkcode.yml`, `langs.yml`, `doen.yml`, `tijdslijn.yml`, `booking.yml`)
- **Technische bestanden — niet zomaar aanpassen:**
  - `_layouts/`, overige `_includes/*.html`, `_config.yml`, `css/`, `js/` en `_scripts/`
  - Pas deze enkel aan als het echt nodig is én nadat je in gewone taal hebt uitgelegd waarom en toestemming hebt gekregen.

## 4. Conventies van de Veld & Duin-site

- **Viertaligheid (`nl`, `fr`, `de`, `en`):** Houd pagina's, `_includes/{nl,fr,de,en}/*-reuse.md` en `_data/*.yml` standaard in alle 4 talen gelijk.
  - **Uitzondering:** `te-koop` (caravans en chalets te koop) is bewust **3-talig** (`nl`, `fr`, `de`, géén `en`).
- **Prijzen & voorwaarden op meerdere plekken:** Bij tarief- of voorwaardenupdates altijd alle 3 plekken nakijken:
  1. De tekst en tabellen op de pagina's zelf (in alle talen).
  2. De kopgegevens (`preview.button.price` en overige `preview:`-velden) — deze worden op de overzichtstegels getoond.
  3. Gedeelde tekstblokken onder `_includes/{nl,fr,de,en}/*-reuse.md` (zoals `praktische-info-reuse.md`, `trekker-reuse.md`, `betaling-cxd-reuse.md`, `arr-goedomweten.md`).
- **Linkcodes & menu:**
  - Voeg nieuwe pagina's toe aan `_data/linkcode.yml` (kleine letters met `_`, bestandsnamen met `-`, geen spaties) en `_data/menu.yml`. Zo springt de taalwisselaar op de website direct naar de juiste vertaling.
  - Voor interne links in de vorm `[klikbare tekst][linkcode.taal]` moet `{% include links.md %}` op de pagina staan.
- **Franse apostrof in YAML:** Gebruik in `_data/langs.yml` (en waar gepast in Franse YAML-strings) de typografische apostrof `’` in plaats van `'`.
- **Uitschakelen / archiveren = uitcommentariëren:** Verwijder verkochte caravans of uitgeschakelde menu-items niet uit `_data/menu.yml` of `_data/linkcode.yml`, maar zet `#` voor die regels. De pagina's en foto's blijven als archief bewaard.
- **YAML & Jekyll valkuilen:**
  - Zet YAML-waarden waarin een dubbele punt (`:`) voorkomt altijd tussen aanhalingstekens (bijv. `title: "Open deur: mei"`).
  - Let op bij nieuwsberichten in `_posts/` met een datum in de toekomst: Jekyll verbergt die standaard tot die datum. Waarschuw de gebruiker als een toekomstige datum wordt gekozen.
- **Beelden & foto's:**
  - Verwerk elke nieuwe of vervangen foto **altijd** eerst via de skill `beeld-voorbereiden` (max. **1920px** langste zijde, juiste draairichting, zonder GPS-/camera-metadata, propere bestandsnamen, in de juiste `img/...`-submap).
  - Let op: de **eerste** foto in de `images:`-lijst (`images[0]`) is automatisch zowel de achtergrondfoto van de overzichtstegel als het voorbeeldbeeld bij delen op Facebook/WhatsApp.
  - Ruim tijdelijke `.zip`- of `.pdf`-bronbestanden uit de hoofdmap op nadat ze verwerkt zijn.

## 5. Lokaal nakijken & clean rebuilds

- Gebruik altijd de skill `lokaal-nakijken` om de website lokaal te tonen op `http://localhost:4444`.
- Voer **altijd `./rundev.sh clean`** uit (schone opbouw + herstart) zodra je iets wijzigt in:
  - de kopgegevens/prelude van een onderliggende pagina (`title`, `preview.*`, `images[0]`, `description`, `picto`),
  - een bestand in `_data/` (`menu.yml`, `linkcode.yml`, `langs.yml`, `doen.yml`, `tijdslijn.yml`, …),
  - een gedeeld blok in `_includes/` (zoals `*-reuse.md`) of `_layouts/`,
  - of `_config.yml`.
- De standaard incrementele modus van Jekyll mist vaak dat overzichtspagina's en tegels opnieuw opgebouwd moeten worden; `./rundev.sh clean` lost dat betrouwbaar op.

## 6. Opslaan (commits) & online zetten (push)

- **Regelmatig atomische commits:** Sla elke afgeronde deel-aanpassing meteen op als een kleine, logische commit met een duidelijke boodschap (bijv. eerst een tariefupdate, dan een nieuwe foto of tekstwijziging apart).
- **NOOIT automatisch `git push` uitvoeren:** Stel het doorsturen naar GitHub / `www.veldenduin.be` altijd uit tot het werk voor de dag klaar is. Gebruik dan de skill `dag-afronden-en-publiceren` om eerst een leesbaar overzicht te tonen en expliciete bevestiging te vragen.
- **Geen destructieve Git-acties:** Gebruik nooit `git push --force`, `git reset --hard` of commando's die de geschiedenis herschrijven.
- **Ongedaan maken:** Wil de gebruiker een recente aanpassing terugdraaien? Doe dat veilig zonder ander werk kwijt te raken:
  - Als de wijziging al online staat: draai ze gericht terug met `git revert`.
  - Als ze enkel lokaal staat: zet ze gericht terug na eerst duidelijk te zeggen wat precies ongedaan wordt gemaakt.

## 7. Beschikbare skills

- `beeld-voorbereiden` (`.agents/skills/beeld-voorbereiden/SKILL.md`): foto's, mappen en ZIP-archieven herschalen naar max. 1920px, juist draaien, metadata strippen en netjes plaatsen in `img/`.
- `lokaal-nakijken` (`.agents/skills/lokaal-nakijken/SKILL.md`): bepalen of `./rundev.sh clean` nodig is, server op poort `4444` (her)starten, build controleren en directe preview-links geven.
- `dag-afronden-en-publiceren` (`.agents/skills/dag-afronden-en-publiceren/SKILL.md`): finale checks, overzicht in gewone taal, bevestiging vragen en pas daarna `git pull --rebase` + `git push`.
- `te-koop-caravans` (`.agents/skills/te-koop-caravans/SKILL.md`): volledige workflow voor het toevoegen, bijwerken of archiveren van caravans en chalets te koop.
