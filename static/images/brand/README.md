# SPSC Brand Assets

Templates resolve brand files through the `{% brand_asset "name" %}` tag
(`apps/core/templatetags/brand.py`).

**How replacement works:** put a real file in this folder using one of the
names below. Files in this folder are picked up automatically (checked in the
order `.svg`, `.png`, `.webp`) and override the placeholder in `placeholders/`
without changing any template code.

> Do not distort, recolour or crop the official logos. Always keep their
> original aspect ratio. Never commit original historical photographs or
> children's images here — see "Historical legacy photographs" below.

## Required files

| Asset name | Where it appears | Preferred format / size |
| --- | --- | --- |
| `logo-primary` | Header, homepage hero, management sidebar, footer, favicon fallback | Official main emblem (Phoenix star). **SVG preferred**, otherwise transparent PNG **1024 × 1024 px** (square, 1:1). Render sizes: 40–240 px. |
| `logo-sports` | Sports/identity sections and Junior preview card | Official sports/action logo. Square 1:1; SVG or PNG **500 × 500 px minimum** (1000 × 1000 for retina). |
| `logo-location` | Footer location block | Austagram–Kishoreganj location logo. Square 1:1; SVG or PNG **500 × 500 px minimum**. |
| `favicon` | Browser tab icon (`<link rel="icon">`) | SVG square 1:1, or PNG **64 × 64 px** (32 × 32 also acceptable). |
| `jersey-2024` | Brand reference / first-team identity (Phase 9) | Portrait **4:5**, 960 × 1080 px or 480 × 540 px, PNG/WebP/JPG. |

Placeholders currently live in `static/images/brand/placeholders/`:
`logo-primary.svg`, `logo-sports.svg`, `logo-location.svg`, `favicon.svg`,
`jersey-2024.svg`.

## Historical legacy photographs (Phase 9 — not yet displayed)

Originals must stay outside Git in protected storage
(`data/private/legacy/originals/`, already ignored by Git). Only
guardian/consent-approved, optimised **display copies** belong in the
repository later, under `static/images/legacy/`:

| File | Chapter | Display copy guidance |
| --- | --- | --- |
| `legacy-01-founder-legacy.webp` | **The Legacy Behind STAR** — childhood photograph with grandfather Taraj Uddin Sarkar (primary, highest visual priority) | Portrait 9:16; long edge 1200–1400 px; WebP/JPG ≤ 250 KB |
| `legacy-02-founding-moment.webp` | **Where Our Journey Began** — founding-era group photograph | Landscape 4:3; long edge 1600 px; WebP/JPG ≤ 300 KB |
| `legacy-03-first-team-identity.webp` | **Our First Team Identity** — first jersey celebration | Landscape 3:2; long edge 1600 px; WebP/JPG ≤ 300 KB |

No real historical files are present in this repository yet. No names, dates
or roles will be invented for any photograph.
