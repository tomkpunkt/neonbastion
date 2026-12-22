# FLAK

Ableger von NEON BASTION mit gleichem Spielkern (Karten, 6 Skills, Erfolge, Verbesserungen), aber als nächtliche Flugabwehr-Stellung im Zweiten-Weltkrieg-Look. Start: `index.html` über einen Webserver öffnen (WebGL lädt Texturen nicht von `file://`).

## Was anders ist

- **Darstellung in WebGL2**, eigener Renderer ohne Bibliothek: Szene in drei Ausgaben (Farbe, Selbstleuchten, Normalen), Lichtpuffer in halber Auflösung, dann Zusammensetzen mit Mondlicht, Bloom, Vignette und Filmkorn.
- **Licht:** Mündungsfeuer, Leuchtspur, Explosionen, brennende Wracks, Blitze, Lagerfenster und zwei träge Suchscheinwerfer beleuchten Boden und Flugzeuge. Normal Maps für Sprites und Gelände sind aus den Formen errechnet.
- **Abstürze:** Getroffene Flugzeuge trudeln brennend zu Boden und hinterlassen einen Krater mit Relief. Luftschiffe stürzen als Gerippe ab. Trümmer sind Teile des jeweiligen Flugzeugs.
- **Vier Bosse** im Wechsel: Luftschiff, Schwerer Bomber, Kampfhubschrauber, Trägerluftschiff.
- **Rangabzeichen** für Wellenrekord, Skill-Stufen und Erfolge.
- **Musik:** „March of the Legions“ als drei synchrone Ebenen (Rhythmus, Streicher, Blech). Das Spiel mischt nur die Pegel; beim Boss tritt das Blech nach vorn. Musik und Effekte lassen sich getrennt schalten.

## Dateien

| Datei | Inhalt |
|---|---|
| `index.html` | das Spiel (erzeugt, nicht von Hand bearbeiten) |
| `atlas.png`, `atlas_n.jpg` | alle Sprites und ihre Normal Map |
| `ground.jpg`, `ground_n.jpg`, `detail.png` | Gelände, dessen Normal Map, kachelbare Feinstruktur |
| `ranks.png` | Rangabzeichen |
| `march_*.mp3` | die drei Musik-Ebenen |
| `tools/` | Skripte, die das alles erzeugen |

## Bauen

`index.html` entsteht aus der `index.html` von NEON BASTION im Hauptordner: `tools/build_flak4.py` tauscht den Renderer gegen `tools/render4.js`, die Musik gegen die Marsch-Ebenen und passt Texte, Farben und Oberfläche an. `tools/atlas4.py` baut den Atlas aus den Kenney-Vektorgrafiken, `tools/ground4.py` das Gelände, `tools/ranks.py` die Rangabzeichen.

Die Skripte enthalten noch feste Pfade aus der Arbeitsumgebung (`/home/claude/...`) und brauchen die Kenney-Pakete, die nicht im Repo liegen. Sie sind als Quelle abgelegt, nicht als fertiger Build-Ablauf.

## Herkunft der Grafiken

Flugzeuge, Gebäude, Bäume, Rauch und Explosionen: Kenney (kenney.nl), CC0.
