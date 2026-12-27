# Provenance: comm-palimpsest-undertext-001

## Source
- **Leaf and data.** Leaf 137r-136v of the Archimedes Palimpsest. Its undertext is a page of Hyperides, *Against Diondas* (Hyperides leaf `Hype01r`). Data come from the Archimedes Palimpsest data set on OPenn (University of Pennsylvania Libraries), `Data/0014/ArchimedesPalimpsest/Data/137r-136v/`, released under CC BY 3.0 Unported.
- **Captures used.** 16 Sinar multispectral captures, each an uncompressed 8160 × 10880 RGB8 TIFF:
  - 11 narrow-band LEDs: `LED365`, `LED445`, `LED470`, `LED505`, `LED530`, `LED570`, `LED617`, `LED625`, `LED700`, `LED735`, `LED870`;
  - broadband tungsten: `TNGSTN`;
  - four raking captures: `RAKBLL`, `RAKBLR`, `RAKIRL`, `RAKIRR`.
  
  The project's processed products (`pseudo_no-veil`, `pseudo_sharpie`, `true`, `ultraviolet_norm8`, `uvblue_norm8`) are deliberately **not** given. Separating the undertext is part of the task.
- **Crop and conversion.** Page rows 2180–3130 and columns 1420–6170 (identical for all captures), converted to 8-bit grayscale (mean of the three channels), lossless PNG. The rows were fetched by HTTP byte range from each TIFF's own strip offset, which differs per file (5906–5992 bytes). `make_palim_task.py` reproduces every file.

## Reference readings
- **Source.** `137r-136v_Hype01r_TEI_ZPE.xml` from the same data set. It is the TEI encoding of the editors' reading (Carey et al., *ZPE* 165, 2008), with one `<lb facs>` image zone per undertext line.
- **Line selection.** The crop holds TEI lines 6–9 of column 1 (L1–L4 in the prompt). L1 (line 6), L2 (line 7) and L4 (line 9) are asked because they carry **no** `<unclear>`, `<supplied>`, `<gap>`, `<choice>` (abbreviation or sic/corr) or `<del>`/`<add>` markup. The editors read every letter on them without reservation. L3 (line 8) contains two abbreviations and is not asked.
- **Readings as written.**
  - L1: δέξαντο· ὑμεῖς δὲ οὐδέν πω παρ’ ἐκείνων εἰληφό
  - L2: τες βέβαιον, τὴν δύναμιν ἐκεῖσε Φιλίππου πλησίον
  - L4: ὤιχετο οὐδὲν ὧν ἠβούλετο διαπραξάμενος· ἡμεῖς δὲ
- **Grading.** The verifier compares bare lowercase Greek letters (diacritics, punctuation and spacing removed, ς → σ). Normalized lengths are 37, 41 and 41 letters.

## Shortcut checks
- **Text only.** Claude Opus 5.6 with no images guessed the opening of Archimedes' *Method*, which is wrong on all three lines (reward 0).
- **Memorization.** Asked to continue the opening of this leaf from memory, Claude Opus 5.6 identified the speech but said it could not recite the text, and offered only a paraphrase.
- **Prompt content.** The prompt contains no example letters, and the asked lines are not consecutive.
