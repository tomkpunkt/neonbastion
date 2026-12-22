# NEON BASTION

Endloses Wave-Defense-Spiel im 80er-Synthwave-Look. Der Kern kämpft von allein, nach jeder Welle wählst du eine von drei Karten.

## Spielen

`index.html` im Browser öffnen. Das Spiel ist eine einzige Datei ohne Build-Schritt und ohne Abhängigkeiten außer der Schrift Orbitron (Google Fonts).

## Inhalt

- 6 Gegnertypen, Elite-Gegner, Bosse alle 5 Wellen, zufällige Wellen-Modifikatoren
- 25 stapelbare Karten, 9 Synergien, 8 Evolutionen
- Höchstens 6 verschiedene Skills pro Lauf, deren Stufen unbegrenzt steigen; sind alle 6 belegt, werden nur noch diese angeboten. Im Pausenmenü lassen sich Skills ansehen und löschen
- DPS-Anzeige im Spiel
- 38 Erfolge (Wellen, DPS, Skill-Meister ab Stufe 8), jeder mit einem kleinen dauerhaften Bonus
- Gegenstände (max. 3) und Turbo zum Selbstzünden
- Karten-Timer: nach 20 Sekunden wird eine zufällige Karte genommen
- Dauerhafte Verbesserungen (Schaden, Tempo, Leben) gegen Chips aus beendeten Läufen
- Deutsch und Englisch

## Sound

Der Synthwave-Soundtrack und alle Effekte entstehen im Browser mit Web Audio. Die Musik wechselt zwischen Kampf und Kartenwahl. Bosswellen, Turbo und Eis verändern Rhythmus oder Klangfarbe. Treffer und Explosionen sind im Stereobild dort zu hören, wo sie passieren.

- **♪** oder **M** schaltet den gesamten Ton ein und aus.
- In der **Pause** (II, P oder Esc) lassen sich Musik und Effekte getrennt regeln.
- Die Toneinstellungen bleiben lokal im Browser gespeichert. Beim Wechsel in einen anderen Tab verstummt das Spiel.

## Speicherstand

Rekord, Chips und Verbesserungen liegen im `localStorage` des Browsers. Läuft die Seite als Claude-Artifact, werden sie zusätzlich in dessen privater Nutzer-Datenbank gesichert.

## FLAK

Im Ordner [`flak/`](flak/) liegt ein Ableger mit gleichem Spielkern: nächtliche Flugabwehr im Zweiten-Weltkrieg-Look, WebGL-Renderer mit Licht und Normal Maps, vier Bosse und aufgenommene Marschmusik. Details in [`flak/README.md`](flak/README.md).
