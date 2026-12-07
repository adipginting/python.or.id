---
version: 1.0
name: Python Indonesia
description: Master visual system for the Python Indonesia public catalog (Django dynamic). Penpot holds the boards; this file is the lintable token source.
colors:
  primary: "#10253a"
  link: "#214364"
  muted: "#4d6070"
  paper: "#f8f6f0"
  surface: "#ffffff"
  white: "#ffffff"
  border: "#dee4e7"
  gold: "#f9cf72"
  red: "#af0000"
  on-dark-muted: "#dbe7f0"
  chip: "#e8eef3"
  confirmed: "#def0ea"
  on-confirmed: "#225d4d"
  proposed: "#fdf0cd"
  on-proposed: "#573f12"
  cancelled: "#fae4e1"
  on-cancelled: "#872820"
  field-border: "#a8b6c0"
  network: "#19334d"
  network-border: "#355674"
  logo-red: "#af0000"
  logo-gray: "#d8d8d8"
typography:
  body:
    fontFamily: system-ui, sans-serif
    fontSize: 16px
    lineHeight: 1.6
  display-home:
    fontFamily: system-ui, sans-serif
    fontSize: 5.25rem
    lineHeight: 1.13
    letterSpacing: -0.035em
  display-page:
    fontFamily: system-ui, sans-serif
    fontSize: 4rem
    lineHeight: 1.13
    letterSpacing: -0.035em
  section-title:
    fontFamily: system-ui, sans-serif
    fontSize: 2.4rem
    lineHeight: 1.13
    letterSpacing: -0.035em
  card-title:
    fontFamily: system-ui, sans-serif
    fontSize: 1.26rem
    lineHeight: 1.13
    letterSpacing: -0.035em
  eyebrow:
    fontFamily: system-ui, sans-serif
    fontSize: 0.73rem
    fontWeight: 850
    letterSpacing: 0.14em
  button:
    fontFamily: system-ui
    fontSize: 0.92rem
    fontWeight: 700
    lineHeight: 1.3
  chip:
    fontFamily: system-ui, sans-serif
    fontSize: 0.78rem
    fontWeight: 700
rounded:
  mark: 0.55rem
  field: 0.6rem
  button: 0.65rem
  panel: 1rem
  chip: 99px
spacing:
  page-max: 1110px
  page-gutter: 1.125rem
  grid-gap: 1rem
  section: 2.7rem
  section-mobile: 2rem
  card-padding: 1.15rem
  filter-padding: 1rem
  breakpoint-md: 850px
  breakpoint-sm: 615px
  article-max: 70ch
components:
  button-primary:
    backgroundColor: "{colors.logo-red}"
    textColor: "{colors.white}"
    typography: "{typography.button}"
    rounded: "{rounded.button}"
  button-secondary:
    backgroundColor: transparent
    textColor: inherit
    typography: "{typography.button}"
    rounded: "{rounded.button}"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.panel}"
    padding: "{spacing.card-padding}"
  filter-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.panel}"
    padding: "{spacing.filter-padding}"
  chip:
    backgroundColor: "{colors.chip}"
    textColor: "{colors.link}"
    typography: "{typography.chip}"
    rounded: "{rounded.chip}"
  chip-confirmed:
    backgroundColor: "{colors.confirmed}"
    textColor: "{colors.on-confirmed}"
  chip-proposed:
    backgroundColor: "{colors.proposed}"
    textColor: "{colors.on-proposed}"
  chip-cancelled:
    backgroundColor: "{colors.cancelled}"
    textColor: "{colors.on-cancelled}"
  hero:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.white}"
  hero-body:
    textColor: "{colors.on-dark-muted}"
  hero-highlight:
    textColor: "{colors.gold}"
  network-card:
    backgroundColor: "{colors.network}"
    textColor: "{colors.white}"
  network-frame:
    backgroundColor: "{colors.network-border}"
  page:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
  sub-text:
    textColor: "{colors.muted}"
    typography: "{typography.body}"
  divider:
    backgroundColor: "{colors.border}"
  nav-active:
    textColor: "{colors.red}"
  notice:
    backgroundColor: "{colors.proposed}"
    textColor: "{colors.on-proposed}"
  join:
    backgroundColor: "{colors.chip}"
    textColor: "{colors.primary}"
    rounded: "{rounded.panel}"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.field}"
  field-frame:
    backgroundColor: "{colors.field-border}"
  brand-mark:
    backgroundColor: "{colors.logo-red}"
    textColor: "{colors.white}"
    rounded: "{rounded.mark}"
  logo-frame:
    backgroundColor: "{colors.logo-gray}"
---

# Python Indonesia — Master Design System

## Overview

One visual language. Django (`django/`) serves live DB rows per request; the retired offline prototype previously baked the same content into a single static file with byte-identical CSS. Penpot (Page 1) holds the boards; this file is the Google `design.md` lintable token source.

Validate with npm available, from the repo root:

```sh
npx -p @google/design.md designmd lint DESIGN.md
```

Principles: warm paper with white cards, dark ink hero/footer, logo red for primary actions and brand mark, gold reserved for highlights on ink, system stack everywhere, native links/forms first, Indonesian copy, visible focus, no-JS core.

## Logo sync (after python.org)

python.org derives its chrome from its logo: logo blue `#3776ab` becomes the structural family (header/nav/footer gradients `#1e415e→#2b5b84`, links), while logo yellow `#ffd343` is reserved strictly for actions (hero buttons) and highlights (link underlines, notice bar) — one hue per role, tints for states. This system mirrors that discipline: ink `#10253a` is the structural chrome (the blue-dark role), and logo red `#af0000` is the action color (brand mark, primary buttons, `aria-current`, focus). System red converged to `#af0000` with `logo-red` on purpose — a single brand red, like python.org's single blue. Gold stays only for highlights on ink (hero `span`, eyebrow, dark focus), the way yellow accents sit on python.org blue.

## Tokens

### Colors

| Token | Hex | Use |
| --- | --- | --- |
| `primary` / ink | `#10253a` | Body text, hero/footer bg |
| `link` / navy | `#214364` | Links, default chip text |
| `muted` | `#4d6070` | Supporting text, `.sub`, card `p`, `.count` |
| `paper` | `#f8f6f0` | Page background |
| `surface` / `white` | `#ffffff` | Cards, filter panels, header |
| `border` | `#dee4e7` | Card/panel 1px borders, dividers |
| `gold` | `#f9cf72` | Primary button, brand `mark`, hero `span` + eyebrow, focus on dark |
| `red` | `#af0000` | `aria-current` underline, focus outline on light (unified with `logo-red`) |
| `on-dark-muted` | `#dbe7f0` | Hero paragraph, footer text |
| `chip` | `#e8eef3` | Default chip bg, `join` bg |
| `confirmed` / `on-confirmed` | `#def0ea` / `#225d4d` | Scheduled status |
| `proposed` / `on-proposed` | `#fdf0cd` / `#573f12` | Proposal status, `notice` bg/text |
| `cancelled` / `on-cancelled` | `#fae4e1` / `#872820` | Cancelled status |
| `field-border` | `#a8b6c0` | Input/select borders |
| `network` / `network-border` | `#19334d` / `#355674` | Hero network card only |
| `logo-red` | `#af0000` | Brand mark (from `python.or.id` logo snake) — critical/destructive only |
| `logo-gray` | `#d8d8d8` | Logo icon bg reference (not a page bg) |

No gradients, no shadows. Elevation = `surface` + 1px `border`.

### Typography

System stack `system-ui, sans-serif` everywhere. Base `16px/1.6`. Headings `line-height:1.13; letter-spacing:-0.035em`. Display tokens store the max step; implementations ramp fluidly with `clamp()` (home `2.4rem→5.25rem`, page `2.4rem→4rem`, section `1.65rem→2.4rem`).

| Style | Token | Size |
| --- | --- | --- |
| Home hero | `display-home` | `5.25rem` max |
| Interior `h1` | `display-page` | `4rem` max |
| Section `h2` | `section-title` | `2.4rem` max |
| Card `h3` | `card-title` | `1.26rem` |
| Eyebrow | `eyebrow` | `0.73rem`, `850`, `0.14em` caps |
| Button | `button` | `0.92rem/1.3`, `700` |
| Chip | `chip` | `0.78rem`, `700`, pill |

Long titles must wrap: `overflow-wrap:anywhere` on `.card`, `.hero h1`, `.section-head h1`.

### Spacing, shape, breakpoints

Wrapper `min(1110px, 100% - 2.25rem)` centered, `1.125rem` gutters. Grids `gap:1rem`. Card padding `1.15rem`, filter `1rem`. Sections `2.7rem` vertical (`2rem` mobile). Detail article `max-width:70ch`.

Radii: panel/card `1rem`, button `0.65rem`, field `0.6rem`, brand mark `0.55rem`, chips `99px`.

Breakpoints: `850px` — header wraps, grid 3→2 cols. `615px` — grids, hero-grid, content-layout, archive rows stack to 1 col.

## Logo nuance

Official logo (`python.or.id` Blogger header, `id-python-logo_400x400.png`): red snake core `#af0000`, white snake `#ffffff`, rounded-square icon gray `#d8d8d8`. Shape: thick interlocking geometry, dot eyes. The logo has no gold and no ink — gold primary actions and ink hero are deliberate warmth/contrast, documented in Penpot board `00 — Logo Nuance`. System red `#a8312b` stays for focus/`aria-current` (a11y-tested); `logo-red` is purer, for brand mark only. Logo gray is icon framing, never page bg (we use warm `paper`).

## Components

### Skip link / header / footer

Skip `Lewati ke konten` hidden until focus. Header white with bottom border, `min-height:4.6rem`: brand (`py` mark + `Python Indonesia`), nav `Acara/Komunitas/Arsip`, gold `Ajukan acara` button. Current page: `aria-current="page"` (detail: `location`) + red underline. At `850px` nav drops to full-width row. Footer ink bg, pale text. All nav/footer links `min-height:2.75rem`. `@django/catalog/templates/base.html`

### Buttons / brand mark

Primary: logo-red fill, white text (`7.44:1`), `0.65rem` radius, `min-height:2.7rem`. Secondary: transparent, `currentColor` border (hero only). Brand mark: official PythonID logo (`django/logo/pythonid.webp`, source of truth, copied to `catalog/pythonid.webp` for static serving — 32×32, `.55rem` radius, white tile blending with the header, decorative `alt=""`) — the red/white snake with transparent background. `@django/catalog/templates/home.html`

### Hero

Ink bg, white text, eyebrow gold, headline with gold `span` (token `hero-highlight`: gold reserved for accents on ink, as yellow on python.org blue), paragraph `#dbe7f0`. Focus inside hero/footer uses gold outline. `@django/catalog/templates/home.html`

### Cards / chips

Event card (`.grid`): eyebrow city, linked title, date `j F Y · H.i + (timezone)` / `Tanggal menyusul`, `format · level`, status chip. Archive card (`.list`): date / `Tanpa tanggal`, category chip, title, summary. Empty: `Tidak ada acara/entri yang cocok.` Chips pill `0.78rem/700`; scheduled→confirmed pair, proposed→proposed pair, cancelled→cancelled pair. Status always text, never color-only.

### Filters

White panel `.control-row`: wrapping row, `GET` submit for shareable URLs (`/acara/?kota=…`, `/arsip/?tahun=…`). `Terapkan` + `Reset`. Result count with `role=status`. `@django/catalog/templates/events.html` `@django/catalog/templates/archive.html` `@django/catalog/templates/chapters.html`

## Do's and Don'ts

* Do keep status as text + tinted chip; keep focus visible on both themes.
* Do use native forms/links so listing, detail, and filtered URLs work without JS.
* Don't add new brand colors, shadows, or webfonts — extend tokens first.
* Don't use logo gray as page bg; don't swap system red for logo red blindly.
