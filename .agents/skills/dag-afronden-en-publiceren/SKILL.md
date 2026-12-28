---
name: dag-afronden-en-publiceren
description: >-
  Gebruik deze skill wanneer de gebruiker klaar is met het werk voor de dag of vraagt om
  de aanpassingen online te zetten (pushen) op www.veldenduin.be / GitHub Pages. Doet
  eerst eindcontroles, toont een leesbaar overzicht en vraagt expliciete bevestiging
  vóór git push.
---

# Dag afronden & online zetten

Stuur aanpassingen **nooit** uit eigen beweging naar GitHub. Doorloop altijd eerst deze stappen zodra de gebruiker aangeeft klaar te zijn voor vandaag of wil publiceren.

## 1. Controleer onopgeslagen en tijdelijke bestanden

Draai:
```bash
git status -sb
```
- Zijn er nog onopgeslagen wijzigingen? Vat in gewone taal samen wat dat is en stel voor ze eerst als nette tussenstap op te slaan (atomische commit).
- Staan er tijdelijke `.zip`-, `.pdf`- of losse onbewerkte fotobestanden in de hoofdmap? Waarschuw en ruim ze op na akkoord zodat ze niet per ongeluk online komen.

## 2. Controleer grootte van nieuwe/gewijzigde foto's

Zoek foto's onder `img/` die sinds de laatste publicatie zijn toegevoegd of aangepast:
```bash
git diff --name-only origin/master...HEAD -- img/
```
Als er bestanden uitkomen (en ze nog bestaan op schijf), controleer ze met:
```bash
python3 .agents/skills/beeld-voorbereiden/scripts/prep_images.py --check <bestanden>
```
Is een beeld groter dan **1920px**? Herschaal het dan eerst via de skill `beeld-voorbereiden` en sla die verbetering apart op.

## 3. Finale schone build-controle

Controleer dat de hele website foutloos opgebouwd kan worden zonder een eventueel draaiende lokale server te verstoren:
```bash
bundle exec jekyll build --destination /tmp/vd-site-check && rm -rf /tmp/vd-site-check
```
Bij fouten: eerst oplossen en opnieuw controleren. **Niet** publiceren zolang de build faalt.

## 4. Toon een overzicht in gewone taal

Bekijk wat er klaarstaat om online te zetten:
```bash
git log origin/master..HEAD --stat
```
- Staan er **0** nieuwe aanpassingen klaar? Meld gewoon dat alles al online staat op `www.veldenduin.be`.
- Vat de aanpassingen anders helder en kort in gewone taal samen (welke pagina's, prijzen, caravans of foto's vandaag zijn aangepast).

## 5. Vraag expliciete bevestiging (verplicht)

Stel de gebruiker altijd eerst deze duidelijke vraag en **wacht op een expliciet ja**:

> *"Klopt dit overzicht en ben je klaar voor vandaag? Mag ik deze aanpassingen nu online zetten op www.veldenduin.be?"*

Voer `git push` **niet** uit zolang de gebruiker niet uitdrukkelijk bevestigd heeft.

## 6. Veilig synchroniseren en online zetten

Pas na expliciet akkoord:
```bash
git pull --rebase origin master && git push origin master
```
- Gebruik **nooit** `--force`.
- Geeft `git pull --rebase` een conflict? Stop meteen, los het niet blindelings op en leg in gewone taal uit dat iemand anders intussen dezelfde pagina aanpaste (en help voorzichtig oplossen of vraag Marc even mee te kijken).

## 7. Bevestig de afronding

- Meld dat de aanpassingen zijn doorgestuurd.
- Vermeld erbij dat `www.veldenduin.be` meestal **1 à 2 minuten** nodig heeft om bij te werken.
- Herinner eraan dat de browser soms even een oude kopie toont (`Ctrl+Shift+R` vernieuwt de pagina helemaal).
