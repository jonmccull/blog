# Project: jonm.cc (personal blog & portfolio)

Next.js 16 (App Router) + Tailwind 3.4 + TypeScript. Content in MDX. Deployed on Vercel.

## Commands

- `npm run dev` — local dev server
- `npm run build` — production build (also runs as pre-push hook)
- `npm run lint:fix` — ESLint
- `npm run format` — Prettier
- `npm run test` — Jest unit tests
- `npm run test:e2e` — Playwright

## Design System

The site uses the **Foundations kit** on every page (shell, home, blog, posts, portfolio, CV, now, error and 404). Read `app/styles/foundations/README.md` first.

- **Vendored kit**: `app/styles/foundations/tokens.css` and `bundle.css` are byte-identical copies of the kit, imported in `app/layout.tsx` before `base.css`. Never edit them; never retype a token value. Colours and fonts come from `var(--token)`, a kit type class (`display-xl`, `lead`, `body`, `small`, `footnote`, ...) or a `fdn-` class (`fdn-btn`, `fdn-link`, `fdn-bar`, `fdn-wordmark`, ...).
- **Tailwind names**: `ground`, `surface`, `ink`, `ink-secondary`, `ink-muted`, `hairline`, `underline`, `lime`, `lime-glow`, `on-lime`; `font-sans` (Outfit), `font-mono` (JetBrains Mono). The old `neutral-*` scale and the `--color-*` variables are gone; don't bring them back.
- **Fonts**: one Google Fonts link in `app/layout.tsx` (from the kit's `fonts.html`). No next/font.
- **Dark mode**: `data-theme="dark"` on `<html>` (light = no attribute). Set before paint by the inline script in `layout.tsx` (stored `theme`, else OS), kept in sync by `ThemeContext`. Tailwind `dark:` uses `['selector', '[data-theme="dark"]']`.
- **The three rules**: flat page on `ground`, no cards/panels/shadows, square corners; hairlines (`--hairline`) are the only edge; lime is one block per view at rest ("Try again" on the error page); the home contact links (CV, LinkedIn, Mail) rest as plain text and take the lime block only on hover or focus, on Jon's call; lime is also the stroke of the link underlines and the theme toggle's hover fill; `lime-glow` for quiet highlights (the blog's Portfolio label), never text or border, text on it is `on-lime`. **Two departures on the Projects page, on Jon's call (2026-10-21); don't "fix" them:** the project cards are separate tiles with a hairline on all four sides and gaps between them, and the tag pills are rounded (`border-radius: 999px`), the only round shape on the site.
- **Syntax colours**: the `--sh-*` variables in `base.css` are site colours, not kit tokens, each checked at 4.5:1 on ground and surface in its theme.
- **Motion**: hover only, the kit's `--motion-hover` (200ms), collapsed under `prefers-reduced-motion`. In-copy links (the kit's `fdn-link`, prose, CV job copy) rest on a thin `--underline` line that a 0.1em lime stroke covers from the centre; nav links (the kit's `.fdn-bar nav a`) and footer links (the same rule in `base.css`) have no resting line and grow the same lime stroke. Focus is the kit's 2px `ink` outline, offset 2px.
- **Nav bar**: no wordmark on home (the page headline carries the name); the links stay right-aligned. Under 480px the "home" link hides (the wordmark links home) and the gaps tighten, so the bar stays on one line down to 320px.
- **Layout width**: home, Projects and portfolio detail pages use the wide container (56rem), others narrow (36rem); see `LayoutWidthContext.tsx`.
- **Light/dark image pairs**: any image with a version per theme ships as two `<img>`s with the classes `theme-light` and `theme-dark`, swapped by one pair of rules in `base.css`; never a CSS filter. The rules select `img.theme-dark` (not `.theme-dark`) because the kit's `.fdn-prose img { display: block }` would otherwise win inside a post and show both. In MDX, use `<ThemedImage src darkSrc alt />`; the home portrait (`PortraitImg` in `app/page.tsx`) uses the classes directly.
- **Home portrait**: one dither portrait per theme with soft bottom and right edges, swapped by the `theme-light` / `theme-dark` classes, shown at exactly 256px with `image-rendering: pixelated`. A plain `<img>` with a 1x/2x `srcset`: `jon-dither-{light,dark}-soft-256.webp` (1px cells) for 1x screens, `-soft-1024.webp` (2px cells) for 2x. Never resize to an in-between size; re-export from the masters in `docs/portrait/` (`jon-dither-{light,dark}-soft.svg`, a 512-cell grid drawn `crispEdges`, so 1024 is 2px cells; the 256 files are a separate 256-cell dither, not a resize). Desktop and tablet only: under 768px the home page is text only, on Jon's call (a 128px byline beside the name was tried and dropped). The imgs load lazily, so phones never fetch them.
- **Home field**: from 768px up, the kit's Field (`app/styles/foundations/field.js`, vendored, loaded by `HomeField.tsx` with a code-split `import()`) runs full bleed behind the home block, from the bar's hairline. The copy is its quiet zone; the portrait is a `figure`: `fieldPortrait.ts` redraws it on a canvas from the same files, paper transparent, ink shifted by the ripple's tilt and lit lime at its front (`WARP`, `LIME`, `CURVE` at the top of that file, tuned by Jon). The imgs stay underneath at `opacity: 0` for the alt text and no-JS. Phones have no portrait. Mounting is shared with the Projects page through `app/components/useField.ts`, whose setup gets a ref to the live handle. Measured cost: about 7.6 KB gzipped of script, plus the JetBrains Mono 400 file (31 KB, after load); ~100ms of sliced build after load; ~4ms a frame at rest (20fps) and ~6ms during a ripple at 1440px, 2x, on an M3. The portrait redraws only the cells a ripple moves (plus last frame's, to put them back): a ripple elsewhere on the field costs it ~0.4ms a frame instead of ~2.2ms (median, headless Chromium, 1440px, 2x); one crossing the face still redraws nearly all of it. `app/components/__tests__/fieldPortrait.test.ts` holds it to a full redraw pixel for pixel.
- **Projects page** (`app/projects/`): one grid of cards from the list in `projects.ts` (tags, years, description, links with 1-bit `PixelIcon`s; the name links to the write-up if there is one, else the first link). `ReflowGrid.tsx` glides the cards when the column count changes. From 768px the Field runs full bleed behind the grid (`ProjectsField.tsx`): the header and the closing call to action are quiet zones, clicks on a card make no ripple, and a mouse entering a card calls the Field's `ripple()` from its centre at the kit's hover pulse, `{ strength: 0.35, life: 0.6 }`. The closing call to action (`ContactCta.tsx`, also at the end of the CV) has a Get in Touch mail button, the page's one lime block at rest.

## Content

- Blog posts: `content/blog/*.mdx`
- Portfolio projects: `content/portfolio/*.mdx`
- CV jobs: `app/cv/jobs/*.mdx`
- Projects: `app/projects/projects.ts`
- Images: `public/images-blog/` (posts, now) and `public/images/` (portfolio, home), webp at about 1200px wide. Markdown images (`![alt](/path)`) on every MDX page render through `app/components/MdxImage.tsx`, which reads the file's real size at build time; there is no need to give a width or height. For a light/dark pair, use `<ThemedImage src="..." darkSrc="..." alt="..." />` (see Light/dark image pairs above).
- Photos: `app/photos/photos.ts` lists them, newest first, each a static import from `public/images/photos/`. Three ways in: drop an original JPEG in `photos/inbox/` on `main` and the `photos` workflow (`.github/workflows/photos.yml`, `scripts/photo-ingest.mjs`) resizes it, reads the EXIF, drafts the alt text for screen readers with Claude (`scripts/lib/alt-text.mjs`, the `ANTHROPIC_API_KEY` repository secret; empty without it, never blocking), adds the entry and opens a PR to check the alt text and add the location; from a phone or a Mac (where it falls back to the photo picker, since Photos on the Mac shares a link, not an image), the Add to Photos shortcut (`docs/photos-shortcut/`, generated by `make-shortcut.py` there, never edited by hand) uploads originals as assets on a draft release and sends a `repository_dispatch` with the release id and a location, and the same workflow fetches, ingests and deletes the release (kept if no PR opened); or by hand, `node scripts/photo-prep.mjs <file>` prints the lines to paste. All use `scripts/lib/` (3000px long edge, WebP, EXIF stripped). The page is `/photos`: wide layout, no nav or footer link, not in the sitemap, `noindex`. Captions are gear left, place and month right, in mono `ink-muted`. A click opens the lightbox (`app/photos/Lightbox.tsx`, a native `<dialog>` on the ground, no motion): Esc, the corner mark or a click outside closes; arrow keys, side marks or a swipe move along the list.

## Conventions

- Pre-commit hook runs Prettier check; pre-push runs full build. CI (`.github/workflows/ci.yml`) runs lint, Prettier, type-check and Jest on every PR and on main; the kit check is separate (`kit.yml`)
- Use CSS custom properties for colors, not hardcoded hex in components
- Prefer CSS classes in `base.css` over inline Tailwind for complex/reusable styles
