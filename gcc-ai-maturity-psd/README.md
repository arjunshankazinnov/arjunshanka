# GCC AI Maturity Poster — Layered PSD

Editable Photoshop document recreating the “Where does your GCC stand on AI maturity?” poster.

## Output

| File | Description |
|------|-------------|
| `output/GCC_AI_Maturity_Poster.psd` | Layered PSD with editable Type layers |
| `output/GCC_AI_Maturity_Poster_preview.png` | Flattened visual preview |

## Layer structure

```
Background                         (pixel — solid black)
Graphic Roadmap/                   (group)
  Path Glow                        (pixel)
  Path Line                        (pixel)
  Path Particles                   (pixel)
  Maturity Nodes                   (pixel — circles + icons)
  Target                           (pixel — bullseye)
  Label — TALENT                   (type — editable)
  Label — TECHNOLOGY               (type — editable)
  Label — STRATEGY                 (type — editable)
  Label — GOVERNANCE               (type — editable)
Text Content/                      (group)
  Headline Line 1                  (type — editable)
  Headline Line 2 — AI maturity?   (type — editable, cyan)
  Statistic — 70%                  (type — editable)
  Statistic Subtext                (type — editable; “AI roadmap.” styled cyan)
  Description                      (type — editable; keywords styled cyan)
  Study Credit                     (type — editable)
Footer/                            (group)
  Footer Divider                   (pixel)
  Email Icon                       (pixel)
  Footer Contact                   (type — editable; email styled cyan)
```

## Regenerate

```bash
pip install pillow numpy photoshopapi psd-tools
python3 create_psd.py
```

## Notes

- Canvas: **1920×1080**, RGB 8-bit.
- Text layers use **Arial** PostScript names (`ArialMT` / `Arial-BoldMT`) for broad Photoshop compatibility. Swap fonts in Photoshop as needed (e.g. Inter).
- Cyan accent: `#00A3FF`.
- On first open in Photoshop you may see “Update text layers?” — choose Update so Type layers re-render. Content remains fully editable.
- Keyword / accent colors inside a single Type layer are applied via character style runs (bold + cyan).
