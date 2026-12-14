# Road One Tax Consultancy — Design system

Source of truth: the client's brand identity sheet (`content/source/brand-identity-sheet.jpg`) and
content brief. Tokens live in `src/assets/css/site.css` (`:root`); pages use the names, never raw values.

**Direction:** premium editorial, calm and precise. Navy and gold on warm off-white, like the brand's
letterhead and folder. The signature is **the road**: the ascending road from the logo shows up as a
gold dashed line under every page header, the hero's deadline road, and the dashed line linking the
four process steps. No stock photos, no gradients on text, no glassmorphism.

Not based on reference sites: tawwer.gov.ae and UXKIN could not be reached from this environment.

## Color

| Token | Value | Role |
|---|---|---|
| `--navy` | `#102C54` | Brand navy (content brief). Headings, primary button, dark bands, footer |
| `--navy-950` | `#0C2344` | Announcement bar, closing CTA band |
| `--navy-800` | `#1A3A66` | Hover on navy |
| `--gold` | `#C5A466` | Brand gold (identity sheet). Main CTA fill, rules, road dashes |
| `--gold-600` | `#B38F4F` | Gold button hover |
| `--gold-300` | `#DCC79A` | Gold text and figures on navy (8.4:1) |
| `--gold-ink` | `#7D5F28` | Gold text on light backgrounds (5.5:1): eyebrows, numbers |
| `--blue` | `#245F9C` | Links (content brief secondary blue, 6.1:1) |
| `--sand` | `#E9E2D3` | Brand beige: highlight panels |
| `--sand-50` | `#F1ECE1` | Page headers, document panels |
| `--paper` | `#F8F7F4` | Brand off-white: page background |
| `--white` | `#FFFFFF` | Raised surfaces, forms |
| `--text` / `--text-2` / `--text-3` | `#172338` / `#475266` / `#5F687A` | Body / secondary / meta (14.7, 7.3, 5.2 :1) |
| `--on-dark` / `--on-dark-2` | `#F8F7F4` / `#B9C3D3` | Text on navy (13.0, 7.8 :1) |
| `--error` / `--success` | `#B3261E` / `#1E7A4F` | Form states |

Colour conflict to confirm: the brief lists gold `#BD955B` and background `#F5F8FC`; the identity
sheet shows `#C5A466` and a warm `#F8F7F?`. The site follows the identity sheet. Change two tokens
to switch.

## Typography

- **IBM Plex Sans Arabic** + **IBM Plex Sans** (recommended in the brief), self-hosted, served as one
  family (`"Plex"`) split by `unicode-range`, so mixed Arabic/English lines use the matching design.
- Weights 400 body, 500 labels, 600 headings, 700 brand name.
- Arabic line height 1.85 (body) / 1.35 (headings); English 1.7 / 1.2. Uppercase tracking only for Latin.

| Token | Size | Use |
|---|---|---|
| `--fs-display` | clamp(36→60px) | Home h1 |
| `--fs-h1` | clamp(32→48px) | Page h1 |
| `--fs-h2` | clamp(26→38px) | Section headings |
| `--fs-h3` | 20px | Item headings |
| `--fs-lead` | 17→19px | Intros |
| `--fs-body` | 16px (articles 17px) | Body |
| `--fs-small` / `--fs-eyebrow` | 14px / 13px | Meta, labels |

## Spacing and layout

8px scale (`--s-1`…`--s-10`: 4–128px). Sections `clamp(64px…112px)`. Content width 1200px, text ≤ 68ch.
Logical properties throughout (`inset-inline-start`, `margin-inline-end`), so RTL and LTR share one
stylesheet. Directional icons (arrows, external) mirror in RTL; the logo and the road never mirror
inside the logo, only decorative roads do.

Breakpoints: 1080px (nav collapses), 900px (two-column layouts stack), 560px (single column).

## Shape and depth

Radius 6px (buttons, inputs), 12px (cards, notices), 20px (feature panels). One shadow (`--shadow`)
for the hero panel and floating elements. Everything else is flat, separated by 1px hairlines.

## Components

- **Buttons:** gold (main action: Book a Consultation), navy (form submit), outline, outline-light (on navy).
  48px min height (54px large). Focus: 3px gold outline, light-gold on navy.
- **Service rows:** numbered list with icon, title, one line and arrow; gold bar on hover/focus. Not cards.
- **Figures band:** navy, gold numerals, each with source and article link, reviewed date.
- **Road steps:** numbered nodes on a dashed gold road; horizontal on desktop, vertical on phones.
- **FAQ:** native `<details>` accordions.
- **Enquiry form:** label above field, hint text, inline errors plus error summary, consent checkbox.
  Disabled with a visible notice until WhatsApp or a form endpoint is configured.
- **Timeline:** vertical, for dated regulatory milestones.
- **Placeholders:** dashed gold "To be confirmed" tag, shown only while `showPlaceholders` is true.

## Imagery and icons

- Logo: official file supplied by the business (`content/source/road-one-logo-official.jpg`).
  `src/assets/img/mark.svg` is a vector traced from it (same shapes). On light backgrounds it uses the
  logo's own blue gradient (#001C54 → #0A4FA6 → #00B2F3); on dark backgrounds (footer) it is solid white.
  If a designer later supplies the original vector (SVG/AI/PDF), swap it in and run `npm run images`.
- Icons: one 24px line set (1.6px stroke), inline SVG, defined in `src/build.mjs`.
- Visuals are typographic and data-led (deadlines, figures, timelines). Use real office or team photos
  only once supplied and approved.
