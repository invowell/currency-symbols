# invowell-currency-symbols

A lightweight, drop-in fallback web font containing **36 dedicated Unicode currency symbols** — including newer codepoints like the **Omani Rial Sign (`⃄` `U+20C4`)**, **Saudi Riyal Sign (`⃁` `U+20C1`)**, and **Kyrgyzstani Som Sign (`⃀` `U+20C0`)** — in just **3.7 KB** (WOFF2).
This font has been built for [`invowell`](https://invowell.com/) modern invoicing without the clutter

## Why?

Most popular UI fonts (such as Inter, Roboto, or system fonts) do not include newer or less common currency symbols, causing missing-glyph boxes (`□`) or inconsistent fallbacks across operating systems and browsers.

**invowell-currency-symbols** solves this cleanly:
- **Tiny footprint:** `3.7 KB` WOFF2 / `6.0 KB` TTF.
- **Scoped `unicode-range`:** Only loads when a page actually contains a currency symbol.
- **Safe fallback behavior:** Contains *only* dedicated Unicode currency codepoints—no Latin, Arabic, or Cyrillic letters—so text-based currency abbreviations (e.g., `SAR`, `AED`, `ج.م`, `د.إ`, `zł`, `Kč`) keep full shaping and kerning from your primary UI font.
- **Optically aligned:** Normalized to `1000 UPM` with metrics matching Noto Sans (`capHeight: 714`, `xHeight: 536`), with the Saudi Riyal glyph (`U+20C1`) scaled to align seamlessly alongside modern sans-serif UI fonts.

## Files

| File | Format | Size | Recommended Use |
| --- | --- | --- | --- |
| `invowell-currency-symbols.woff2` | WOFF2 | 3,748 bytes (~3.7 KB) | Modern browsers (primary) |
| `invowell-currency-symbols.ttf` | TrueType | 6,184 bytes (~6.0 KB) | Legacy fallback, desktop, PDF generators |

## Usage

### 1. Register the `@font-face`

Copy `invowell-currency-symbols.woff2` and `invowell-currency-symbols.ttf` into your project and declare the `@font-face` rule with `unicode-range`:

```css
@font-face {
  font-family: "invowell-currency-symbols";
  src:
    url("./invowell-currency-symbols.woff2") format("woff2"),
    url("./invowell-currency-symbols.ttf") format("truetype");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
  unicode-range: U+0024, U+00A2-00A5, U+0192, U+058F, U+060B, U+09F3, U+0E3F, U+17DB, U+20A1-20C1, U+20C4, U+FDFC;
}
```

### 2. Add to your `font-family` stack

Place `"invowell-currency-symbols"` right after your primary UI font so it acts as a seamless fallback for any currency symbol your primary font doesn't cover (or place it first if you want uniform currency glyphs across all platforms):

```css
body {
  font-family: "Inter", "invowell-currency-symbols", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
```

### 3. Render currency symbols in HTML / JSX

Use standard Unicode characters or HTML entities:

```html
<p>Total: &#x20C0; 4,500.00</p>  <!-- ⃀ 4,500.00 (Kyrgyzstani Som) -->
<p>Total: &#x20B9; 999.00</p>    <!-- ₹ 999.00 (Indian Rupee) -->
<p>Total: &euro; 49.00</p>       <!-- € 49.00 (Euro) -->
```

## Supported Symbols (36 Glyphs)
![Currency Symbols](https://github.com/user-attachments/assets/a2c790c9-1304-42e8-a435-fa326d005bda)


## Technical Details

- **Family Name:** `invowell-currency-symbols`
- **PostScript Name:** `invowell-currency-symbols-Regular`
- **Version:** `1.000`
- **Units per Em (UPM):** `1000`
- **Ascent / Descent:** `1069` / `-293`
- **x-Height / Cap Height:** `536` / `714`
- **Built with:** [`fontTools`](https://github.com/fonttools/fonttools)

## Credits & Attribution

Glyphs in this subset font are compiled and optically normalized from the following open-source typefaces:

- **[Google Noto Fonts](https://fonts.google.com/noto)** (Noto Sans, Noto Sans Arabic, Noto Sans Armenian, Noto Sans Bengali, Noto Sans Khmer, Noto Sans Thai) — 33 glyphs, licensed under the [SIL Open Font License 1.1](https://scripts.sil.org/OFL).
- **[SIL Andika](https://software.sil.org/andika/)** — `U+20C0` (`⃀` Som Sign), licensed under the [SIL Open Font License 1.1](https://scripts.sil.org/OFL).
- **Saudi Riyal Symbol (`U+20C1` `⃁`)** — sourced from the Saudi Riyal symbol font and scaled (`×1.12`) to match the cap height of Noto Sans.
- **Omani Rial Symbol (`U+20C4` `⃄`)** — sourced from the official Central Bank of Oman Omani Rial sign vector (`Omani rial black light.svg`), optically scaled to align with Noto Sans.

## License

Distributed under the **SIL Open Font License 1.1 (OFL-1.1)** in accordance with the upstream source fonts. See the `LICENSE` file for full terms.
