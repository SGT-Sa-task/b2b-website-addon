# SAIGON TRADE — Brand Guidelines

> Extracted from [https://saigontrade.vn/](https://saigontrade.vn/) on 2026-12-08.

## 1. Brand Identity
- **Name**: SAIGON TRADE (`CÔNG TY TNHH SÀI GÒN TRADE`, MST `0318419089`)
- **Tagline**: *Giải pháp thâm nhập và mở rộng thị trường tại Việt Nam*
- **Summary**: SAIGON TRADE partners with domestic and international organizations to enter and expand within the Vietnamese market by building distribution networks, connecting dealers/distributors, and supporting cargo logistics.
- **Contact**:
  - HQ: `37 Tôn Đức Thắng, Bến Nghé, Quận 1, TP Hồ Chí Minh, Việt Nam` (plus branches CN1–CN6 in Q.7, Q.Tân Phú, Thủ Đức, Long An)
  - Hotline: `+84 939 632 525` (`0939 632 525`)
  - Email: `info@saigontrade.vn`

## 2. Logo Usage
No inline SVG logos are used on the live site. Use the raster WebP assets in `logos/`:
- **Primary Lockup**: `logos/header-logo.webp` (`200 × 61 px`) — horizontal wordmark/lockup designed for the `#b81e20` Saigon Crimson header bar.
- **Secondary / Emblem**: `logos/footer-logo.webp` (`401 × 400 px`) — square emblem used in the light footer (`#f3f3f3` / `#efefef`) and as the basis for site/app icons (`logos/icon-192.webp`, `logos/apple-touch-icon.webp`).

## 3. Color Palette
| Role | Name | Hex | OKLCH | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `background` | Pure White | `#ffffff` | `oklch(100% 0 0)` | Page background, cards, About & News sections |
| `surface` | Soft Alabaster | `#f7f7f7` | `oklch(97.6% 0 0)` | Alternating sections (`#f7f7f7`), inputs (`#f8f8f8`), footer (`#f3f3f3` / `#efefef`) |
| `foreground` | Charcoal Ink | `#222222` | `oklch(25.2% 0 0)` | Primary body copy (`--fs-color-base`) |
| `muted` | Slate Grey | `#666666` | `oklch(51% 0 0)` | Secondary descriptions and card body text |
| `border` | Light Hairline | `#ebebeb` | `oklch(94% 0 0)` | Dividers, borders, floating photo frames |
| `accent` | Saigon Crimson | `#b81e20` | `oklch(48.3% 0.175 24.4)` | Header background, section headings, primary CTA buttons (`#840305` for header CTA) |
| `accent-secondary` | Maritime Navy | `#1f425d` | `oklch(37.2% 0.068 242.5)` | Links (`--fs-experimental-link-color`) and hero banner scrim (`rgba(31, 66, 93, 0.6)`) |

## 4. Typography
Measured via `getComputedStyle`: the live site does not load external Google Fonts; `font-family` resolves to system `sans-serif` across all elements (`fl-icons` is the only loaded `@font-face`).
- **Hero Headline (`h3`)**: `64px`, weight `400`, `line-height: 76.8px`, white `#ffffff` over navy scrim
- **Section H2**: `40px` (UX Builder `.title-home-h2`), uppercase, `#b81e20` (default `h2`: `25.6px`, weight `700`)
- **Section Eyebrow H3**: `18px`, `#b81e20` (e.g., `Về chúng tôi`, `Tin Tức`)
- **Hero Subtitle (`p`)**: `19.2px`, `line-height: 30.72px`
- **Body Copy**: `16px`, `line-height: 25.6px` (`1.6`), weight `400`, `#222222` / `#666666`
- **CTA Buttons**: `13.192px`, weight `700`, `line-height: 31.66px`
- **Footer Links**: `17px`, weight `500`, `#372523` (hover `#B7C7D3`)

## 5. Voice & Tone
- **Tone**: Authoritative, practical, partnership-focused Vietnamese B2B prose.
- **Messaging Pillars**:
  1. Market entry & expansion in Vietnam (*thâm nhập và mở rộng thị trường tại Việt Nam*)
  2. Distribution network & dealer connections (*phát triển hệ thống phân phối, kết nối đại lý*)
  3. Cost efficiency (up to 75% savings) & Big Data partner targeting
  4. Experienced local team & end-to-end logistics support
- **Vocabulary to Use**: `đồng hành`, `thâm nhập thị trường`, `hệ thống phân phối`, `nhà phân phối`, `đại lý`, `giải pháp`, `hiệu quả`, `tiên phong`, `NHẬN TƯ VẤN`.

## 6. Imagery
- **Style**: Maritime freight, container ships, seaport terminals, and B2B operations.
- **Treatment**: Full-bleed hero image (`imagery/hero-container-ship.webp`) darkened with `rgba(31, 66, 93, 0.6)`. Content images (`imagery/about-port-ship.webp`, `about-left.webp`, `about-right.webp`) use crisp `6px`–`10px` white/light-grey frames with soft drop shadows.

## 7. Layout, Components & Depth
- **Container**: `max-width: 1290px`
- **Buttons**: `3px` border-radius, solid `#b81e20` (or `#840305` in header), `49px` height for content CTAs (`33px` in header).
- **Cards**: `5px` border-radius, `30px 35px` padding, `#ffffff` background, shadow `0px 16px 32px 0px rgba(51, 51, 51, 0.06)` (feature cards) or `0px 0px 50px 0px #0000001a` (news cards).
- **Inputs**: `3px` border-radius, `border: none`, `background: #f8f8f8`, `height: 56px`, `padding: 0 20px`.

## 8. Dos & Don'ts
- **Do**: Pair Saigon Crimson (`#b81e20`) with crisp white (`#ffffff`) and Maritime Navy (`#1f425d`) overlays for a trustworthy B2B logistics aesthetic.
- **Do**: Keep primary CTA buttons high-contrast with subtle `3px` corners.
- **Don't**: Introduce unrelated purple/indigo gradients or rounded pill buttons that clash with the established sharp corporate layout.
- **Don't**: Use unverified metrics or consumer-oriented slang.
