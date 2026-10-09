# Colorado: three illustrative style examples

Generated 2026-09-23 with the built-in `image_gen` tool. The three images use the same official USGS Colorado relief image as geographic reference and the previously authored style comparison board as colour/graphic reference.

- `colorado_living_atlas.png`: sage/ochre atlas with soft balanced relief.
- `colorado_sculpted_copper_teal.png`: warm sculpted relief and muted teal inland water.
- `colorado_prismatic_survey.png`: green/amber/coral/violet relative-elevation illustration.

Source: [USGS EROS Colorado relief](https://eros.usgs.gov/media-gallery/usa-elevation/colorado), labelled National Elevation Dataset (2008). Original downloaded archive and JPG are retained in `../colorado_reference_v1/`; the smaller reference and metadata are in `../colorado_reference_v2/`.

These are AI-generated illustrative previews, with approximate geometry and illustrative contour texture. No numerical elevation arrays were recoloured or validated. Regional relative-elevation colours demonstrate each full style in Colorado; they are not the fixed global Cëaroi metre palette. Pale summits are an illustration treatment and are not an observed snow mask. No numeric legend or exact measurement is claimed.

Exact shared/variant prompts are preserved in `COLORADO_PREVIEW_PROMPTS_v1.json` and in each standalone prompt text. Built-in tool seeds/model internals were not exposed; regenerating the prompts is not promised to reproduce identical pixels. The preservation script copies the outputs without changing their pixels and verifies SHA-256 identity.

Visual review: all three show a north-up full-state view, central/western mountains, eastern plains, the southern central valley, distinct requested palette families and readable titles. No ocean was added. Fine-feature identity and contour values are not verified. The comparison is art direction, separate from the deterministic array-renderer recipe in `../STYLE_GUIDE.md`.

The first reference preparation hit Pillow's large-image guard after the download had succeeded. The original is retained; v2 uses JPEG draft decoding for a smaller reference without allocating the full 293.6-million-pixel image. No production terrain, model, canon, style selection or source reference was overwritten.
