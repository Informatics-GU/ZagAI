/**
 * Gonzaga University — Brand Tailwind Theme Extension
 *
 * Merge into your project's tailwind.config.js:
 *
 *   const guBrand = require('./path/to/tailwind.config.js');
 *   module.exports = {
 *     theme: {
 *       extend: {
 *         ...guBrand.theme.extend,
 *         // your overrides
 *       },
 *     },
 *   };
 *
 * For Tailwind v4 CSS-based config, translate these values into
 * @theme directives in your CSS file.
 *
 * All keys are namespaced with "gu-" to avoid collisions.
 */

/** @type {import('tailwindcss').Config} */
module.exports = {
  theme: {
    extend: {
      colors: {
        /* Primary Colors */
        "gu-blue": {
          DEFAULT: "#06274F",
          "tint-30": "#B4BECA",
          "tint-50": "#8293A7",
          "tint-70": "#506783",
        },
        "gu-river-blue": {
          DEFAULT: "#5E8AB4",
          "tint-30": "#CEDBE8",
          "tint-50": "#AEC4D9",
          "tint-70": "#8EADCA",
        },
        "gu-basalt": {
          DEFAULT: "#434854",
          "tint-30": "#C6C8CB",
          "tint-50": "#A1A3A9",
          "tint-70": "#7B7E87",
        },

        /* Secondary Colors */
        "gu-wheat": {
          DEFAULT: "#DECB99",
          "tint-30": "#F5EFE0",
          "tint-50": "#EEE5CC",
          "tint-70": "#E7DAB7",
        },
        "gu-pine": {
          DEFAULT: "#928A41",
          "tint-30": "#DEDBC6",
          "tint-50": "#C8C4A0",
          "tint-70": "#B2AD7A",
        },
        "gu-sunflower": {
          DEFAULT: "#F1A12C",
          "tint-30": "#FAE2BF",
          "tint-50": "#F8D095",
          "tint-70": "#F5BD6B",
        },
        "gu-trout": {
          DEFAULT: "#5E788D",
          "tint-30": "#CED6DC",
          "tint-50": "#AEBBC6",
          "tint-70": "#8EA0AF",
        },
        "gu-salmon": {
          DEFAULT: "#CB4147",
          "tint-30": "#EFC6C7",
          "tint-50": "#E5A0A3",
          "tint-70": "#DA7A7E",
        },
        "gu-lilac": {
          DEFAULT: "#90779A",
          "tint-30": "#DDD6E0",
          "tint-50": "#C7BBCC",
          "tint-70": "#B19FB8",
        },

        /* Neutrals */
        "gu-white": "#FFFFFF",
        "gu-black": "#262626",
        "gu-light-gray": "#F4F4F4",
        "gu-warm-beige": "#E4E1DC", // unused on the web; kept for completeness
        "gu-nav-hover": "#195C85",

        /* Official logotype artwork blue (logo files only) */
        "gu-logo-blue": "#003057",
      },

      fontFamily: {
        "gu-sans": [
          '"proxima-nova"',
          '"Figtree"',
          "Arial",
          "Helvetica",
          "sans-serif",
        ],
        "gu-serif": [
          '"proxima-sera"',
          '"Frank Ruhl Libre"',
          "Georgia",
          "serif",
        ],
        // Glodok: numerals and stats only, never words
        "gu-figures": ['"glodok"', '"Figtree"', "Arial", "sans-serif"],
      },

      fontSize: {
        // No suffix: 1200px and up. -desktop: 992-1199px. -tablet: 768-991px.
        // -mobile: below 768px.
        "gu-hero": ["80px", { lineHeight: "1.1" }],
        "gu-hero-desktop": ["50px", { lineHeight: "1.1" }],
        "gu-hero-tablet": ["30px", { lineHeight: "1.1" }],
        "gu-hero-mobile": ["30px", { lineHeight: "1.1" }],
        "gu-section": ["46px", { lineHeight: "1.1" }],
        "gu-section-desktop": ["46px", { lineHeight: "1.1" }],
        "gu-section-tablet": ["30px", { lineHeight: "1.1" }],
        "gu-section-mobile": ["24px", { lineHeight: "1.1" }],
        "gu-h2": ["30px", { lineHeight: "36px" }],
        "gu-h2-desktop": ["28px", { lineHeight: "34px" }],
        "gu-h2-tablet": ["24px", { lineHeight: "30px" }],
        "gu-h2-mobile": ["20px", { lineHeight: "26px" }],
        "gu-h3": ["24px", { lineHeight: "32px" }],
        "gu-h3-desktop": ["22px", { lineHeight: "28px" }],
        "gu-h3-tablet": ["20px", { lineHeight: "26px" }],
        "gu-h3-mobile": ["18px", { lineHeight: "24px" }],
        "gu-h4": ["20px", { lineHeight: "26px" }],
        "gu-h4-desktop": ["18px", { lineHeight: "24px" }],
        "gu-h4-tablet": ["18px", { lineHeight: "24px" }],
        "gu-h4-mobile": ["16px", { lineHeight: "20px" }],
        "gu-body": ["18px", { lineHeight: "1.6" }],
        "gu-lead": ["21px", { lineHeight: "1.4" }],
        "gu-small": ["14px", { lineHeight: "1.4" }],
        "gu-caption": ["13px", { lineHeight: "1.4" }],
        "gu-breadcrumb": ["17px", { lineHeight: "1.4" }],
        "gu-dept": ["26px", { lineHeight: "1.4" }],
        "gu-dept-desktop": ["26px", { lineHeight: "1.4" }],
        "gu-dept-tablet": ["25px", { lineHeight: "1.4" }],
        "gu-dept-mobile": ["16px", { lineHeight: "1.4" }],
        "gu-button": ["16px", { lineHeight: "1.2" }],
        "gu-button-large": ["20px", { lineHeight: "1.43" }],
        "gu-figure": ["56px", { lineHeight: "1" }],
      },

      maxWidth: {
        "gu-container": "1170px",
      },

      screens: {
        "gu-tablet": "768px",
        "gu-desktop": "992px",
        "gu-wide": "1200px",
      },

      borderRadius: {
        gu: "8px",
      },

      boxShadow: {
        // Navy-tinted; elevated cards only
        "gu-sm": "0 1px 2px rgba(6, 39, 79, 0.08)",
        "gu-md": "0 2px 8px rgba(6, 39, 79, 0.10)",
        "gu-lg": "0 8px 24px rgba(6, 39, 79, 0.12)",
      },

      spacing: {
        "gu-header": "95px",
        "gu-header-tablet": "80px",
        "gu-header-nav": "53px",
        "gu-header-mobile": "60px",
        "gu-footer-top": "60px",
      },
    },
  },
};
