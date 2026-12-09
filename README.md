# arbzg-check

Kleine, abhängigkeitsfreie Prüfbibliothek (Python & JavaScript/ESM) für das deutsche Arbeitszeitgesetz (**ArbZG**) und das Jugendarbeitsschutzgesetz (**JArbSchG**).

Geprüft werden:
- **Höchstarbeitszeit:** § 3 ArbZG (8 h regulär, max. 10 h mit Ausgleich) bzw. § 8 JArbSchG (max. 8 h für Jugendliche)
- **Mindestpausen:** § 4 ArbZG (30 Min. ab > 6 h, 45 Min. ab > 9 h) bzw. § 11 JArbSchG (30 Min. ab > 4,5 h, 60 Min. ab > 6 h)
- **Ruhezeit zwischen zwei Schichten:** § 5 Abs. 1 ArbZG (11 Stunden; optional 10 Stunden für Branchen nach § 5 Abs. 2 ArbZG) bzw. § 13 JArbSchG (12 Stunden)
- **Nachtarbeitsverbot für Jugendliche:** § 14 JArbSchG (20:00 bis 06:00 Uhr, Grundregel)

Interaktive Web-Anwendung für kleine Teams mit Schichtplan, Schichttausch und Urlaubsplanung: [DienstplanHeld](https://dienstplanheld.moersbergerit.de/) und [Urlaubsplaner](https://urlaubsplaner.moersbergerit.de/).

*Hinweis: Das Modul bildet die gesetzlichen Grundregeln rechnerisch ab und ersetzt keine arbeitsrechtliche Beratung. Tarifverträge, Betriebsvereinbarungen und branchenspezifische Ausnahmen (§ 7, § 10 ArbZG) können abweichende Grenzen vorsehen.*

## Python-Beispiel

```python
from datetime import datetime
from arbzg_check import Shift, check_shift, check_rest_period

s1 = Shift(start=datetime(2026, 12, 10, 14, 0), end=datetime(2026, 12, 10, 23, 30), break_minutes=45)
s2 = Shift(start=datetime(2026, 12, 11, 8, 0), end=datetime(2026, 12, 11, 16, 30), break_minutes=30)

print(check_shift(s1))
print(check_rest_period(s1, s2))
# -> Verstoß gegen § 5 Abs. 1 ArbZG: nur 8,5 Stunden Ruhezeit (erforderlich: 11 Stunden)
```

## JavaScript-Beispiel (ESM)

```js
import { checkShift, checkRestPeriod } from "./arbzg-check.mjs";

const findings = checkShift({
  start: "2026-12-10T08:00:00",
  end: "2026-12-10T18:30:00",
  breakMinutes: 30,
});
console.log(findings);
```

## Tests ausführen

```bash
python3 -m unittest discover -s tests
node --test tests/test_arbzg.mjs
```

## Lizenz

MIT – siehe [`LICENSE`](LICENSE).
