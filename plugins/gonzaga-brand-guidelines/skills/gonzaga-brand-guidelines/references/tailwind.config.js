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
        "gu-black": "#231F20",
        "gu-light-gray": "#F3F3F3",
        "gu-light-gray-alt": "#F5F5F5",
        "gu-warm-beige": "#E4E1DC", // unused on the web; kept for completeness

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
        "gu-hero": ["80px", { lineHeight: "1.1" }],
        "gu-hero-mobile": ["50px", { lineHeight: "1.1" }],
        "gu-section": ["55px", { lineHeight: "1.15" }],
        "gu-section-mobile": ["36px", { lineHeight: "1.15" }],
        "gu-h1": ["36px", { lineHeight: "1.2" }],
        "gu-h2": ["30px", { lineHeight: "1.25" }],
        "gu-h3": ["24px", { lineHeight: "1.3" }],
        "gu-h4": ["18px", { lineHeight: "1.4" }],
        "gu-body": ["18px", { lineHeight: "1.6" }],
        "gu-lead": ["21px", { lineHeight: "1.4" }],
        "gu-small": ["14px", { lineHeight: "1.4" }],
        "gu-caption": ["13px", { lineHeight: "1.4" }],
        "gu-breadcrumb": ["17px", { lineHeight: "1.4" }],
        "gu-dept": ["26px", { lineHeight: "1.2" }],
        "gu-button": ["14px", { lineHeight: "1.2" }],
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
        "gu-header-nav": "53px",
        "gu-header-mobile": "60px",
        "gu-footer-top": "60px",
      },
    },
  },
};
