# liga-insights
This repository provides result insights for the [Deutsche Segelbundesliga](https://segelbundesliga.de).

## Beispiele
Beispiele sind in `src/display.ipynb` und `src/ba003_presentation.ipynb`

### Ewige Bestenliste
Regeln:
- `2. Liga` wird "angehängt". Sieger `2. Liga` bekommt `19` Punkte, usw. bis `36` Punkte
- Keine Teilnahme gibt `36+1` Punkte. Aussnahme 2014: `18+1` Punkte, da keine `2. Liga`

Die Jugend-Liga wird als eigene Competition `youth` geführt und nicht in die
gemeinsame Bestenliste der beiden Bundesligen eingerechnet. Für eine separate
Jugend-Auswertung kann `compute_ranking(DATA_DIR, manifest, league="youth")`
verwendet werden. Saison- und Event-Rankings aus der SAP-Quelle bleiben dabei
separat. Die erfassten Saisons sind 2018–2026.

Für die Jahre 2020 bis 2024 ist jeweils nur das Ergebnis des letzten Acts als
Saison-Endstand gespeichert; frühere Act-Ergebnisse werden nicht übernommen.
Für Einträge, die keine regulären Clubs sind oder keine Club-ID im Registry
Format haben, werden eindeutige interne IDs verwendet:
`MY001` (Team Bodensee), `MY002` (KNZ&RV Delft Challenge) und `MY003` (WSV
Giesbeek).

### Entries herunterladen

Einträge von Manage2Sail können mit `src/download.py` in die jeweilige
`season.json` geschrieben werden:

```bash
python -m src.download \
  "https://www.manage2sail.com/en-US/Club/Detail/<club-id>" \
  2026 \
  --league 1 \
  --event 3
```

`--league` und `--event` sind optional. Ohne diese Optionen werden beide
Ligen und alle verfügbaren Events geladen. Die vorhandene Saison-Datei muss
existieren; eine leere JSON-Datei (`{}`) wird mit den gefundenen Clubs und
Teams befüllt.

Neue Saison-Dateien können mit einer JSON-Konfiguration angelegt werden:

```bash
python -m src.data_utils season-config.json
```

Die Konfiguration enthält das Jahr sowie eine Liste von Club-IDs pro Liga:

```json
{
    "year": 2027,
    "events": 6,
    "league_1": ["HA002", "B004", "BA003"],
    "league_2": ["BA001", "B046"]
}
```

Die Liga-Schlüssel müssen exakt den Schlüsseln unter `competition` in
`data/manifest.json` entsprechen, zum Beispiel `league_1` oder `youth`. Die
Club-IDs werden gegen `data/clubs.json` geprüft. Die Anzahl der Events wird
aus dem `events`-Eintrag gelesen und kann mit `--events 6` überschrieben werden.
Falls `events` fehlt, wird die Anzahl weiterhin aus `data/manifest.json`
gelesen. Die Dateien werden mit Platzhalter-Events angelegt. Vorhandene
Dateien werden nur mit `--force` überschrieben.
