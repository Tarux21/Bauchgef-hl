# 3D-Baby erzeugen

Grundnetz, Körperformen und Skelett: MakeHuman, https://github.com/makehumancommunity/makehuman (Daten CC0, frei auch für Store-Apps).

1. Ordner `makehuman/data` des Projekts hierher als `mhdata` kopieren.
2. `pip install numpy scipy trimesh embreex scikit-image`
3. `python export.py` schreibt `babydata.json`. Mit `const BABYDATEN=` davor und `;` dahinter wird daraus `../../babydata.js`.

`build2.py`: Haltung (Embryohaltung, Hände am Mund) und Körperform je Woche. `embryo.py`: frei modellierte Formen für Woche 6 und 8. `export.py`: Wachstumsstufen, Verschattung, Hautdicke. Gezeichnet wird mit `../../baby.js` (WebGL 2, ohne Bibliothek).
