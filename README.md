# Contour

Een persoonlijk dashboard voor je sport- en hersteldata: uren, kilometers, records, herstel en hoe dit jaar zich verhoudt tot eerdere jaren. Het werkt in je browser en als app op je telefoon of computer.

## Gebruiken

Open de pagina van deze repository (GitHub Pages) en kies hoe je je gegevens ophaalt:

- **intervals.icu** (aanbevolen): vul je eigen API-key in. Optioneel met een Garmin-key erbij voor stress, Body Battery, ademhaling en SpO2.
- **Garmin Connect**: alleen met je Garmin Personal API-key.
- **Strava-export**: alleen met je activities.csv, zonder account.

Onder het vraagteken op het inlogscherm staat precies waar je je keys vindt. Met "Bekijk met voorbeelddata" kun je eerst rondkijken.

Als app installeren: open de pagina in Chrome (Android) en kies "App installeren", of in Safari (iPhone/Mac) "Zet op beginscherm" / "Voeg toe aan Dock".

## Privacy

- Alles draait in je eigen browser. Er is geen server die gegevens bewaart of verzamelt.
- Je keys en gegevens blijven op je eigen apparaat. Het dashboard leest alleen en verandert niets in je accounts.
- Garmin staat niet toe dat een website rechtstreeks met de API praat. Daarom gaan Garmin-verzoeken via een klein doorgeefluik (Cloudflare Worker). De code daarvan staat in `cloudflare/garmin-worker.js`: hij geeft alleen door en bewaart of logt niets.

## Bestanden

| Bestand | Waarvoor |
|---|---|
| `index.html` | Het dashboard zelf |
| `manifest.webmanifest`, `sw.js`, `icons/` | Om het als app te kunnen installeren |
| `cloudflare/garmin-worker.js` | Het Garmin-doorgeefluik (draait bij Cloudflare, niet op GitHub) |
| `serve.py` | Optioneel: het dashboard op je eigen computer draaien (`python serve.py`, dan http://localhost:8787) |
