# Blog post procedure

The steps for publishing a post on rusen.ai, so any agent can repeat them. Items marked **Open** are not confirmed yet.

## 1. Text

- The source text is Ruşen's own words. Keep it as he finalized it; change only what the site's Markdown needs (headings, links, math).
- Every post ships in English and Turkish, paired with the same `translationKey`.
- The translation is literal, word for word as far as grammar allows. Ruşen: "I don't want the translation to be polished." Don't smooth, shorten or add.
- Files: `src/content/blog/en/<slug>.md` and `src/content/blog/tr/<slug>.md`. Frontmatter: `title`, `date` (YYYY-MM-DD), `description`, `tags`, `translationKey`, optional `seriesId` + `seriesOrder`, `cover`, `audio`, `youtube`. See `src/lib/blog.ts`.
- References: real, checked links only, as a short list at the end of the relevant section or as GFM footnotes.

## 2. Audio (both languages, same voice)

- Service: ElevenLabs through OpenRouter, `POST https://openrouter.ai/api/v1/audio/speech`. No ElevenLabs account or key is used.
- Model `elevenlabs/eleven-v4`, voice `brian`, for both EN and TR. `response_format: "mp3"`, `provider.options.elevenlabs.language_code` = `en` or `tr`.
- Text read: title, description line, then headings and paragraphs as written. The references block and URLs are left out; math and percentages are written out in words.
- One request takes up to 10,000 characters; split at paragraph boundaries (about 3,800 characters) and join the parts.
- Auth, by secret name only: the cloud environment "YOLO" injects the OpenRouter key as a network secret for `openrouter.ai`; colab-runner has the GitHub secret `OPENROUTER_API_KEY` (it returned "API key expired" on 2026-12-15 and needs a fresh key).
- Output: `public/audio/blog/<slug>.m4a`, AAC LC, 48 kHz mono, about 136 kb/s, metadata title = post title, artist = "Ruşen Birben".
- Frontmatter `audio`: `src: "/audio/blog/<slug>.m4a"`, `durationSeconds` (integer), `waveform` (80 values in 0..1).
- **Open:** older narrations used a few mild ElevenLabs audio tags for tone; which tags, and whether to keep using them.

## 3. Cover image

- The cover is one of Ruşen's own photos (rusen.ai photography page, `src/content/photos.json`; his photography site rusenbirben.com), turned into an ink drawing.
- Files: `public/blog/covers/<key>.webp`, with alt text in EN and TR in `src/content/blog-covers.json`; the post sets `cover: "<key>"`.
- **Open:** the exact steps for the ink conversion (rusenbb/ink engine).

## 4. In-post images

- Use sparingly, only where they add something. Public domain or freely licensed art, or figures made for the post.
- Files: `public/images/blog/<slug>/<name>.webp`, placed with `<figure className="post-figure">`, `<img … width height loading="lazy">` and a `<figcaption>` with credit and licence link. A caption gets a short explanation only when the link isn't obvious.
- The same images in the same places in EN and TR.

## 5. Share cards and build

- `npm run social:build` writes the 1200×630 cards for new posts, tags and series under `public/social/` and updates `manifest.json`. It needs the Geist Mono font; without it every existing card re-renders differently, so commit only the new cards.
- `npm run build` must pass (its prebuild runs `content:check` and `social:verify`). CI also runs lint, tests, typecheck and smoke tests.

## 6. Publish

- Work on a branch with a PR. Nothing goes live until Ruşen has seen the full text (both languages) and the URLs and says yes.
- On GitHub, author and committer are `rusenbb`; no AI attribution lines anywhere.
- After merging, check both URLs live on rusen.ai.
- YouTube upload of the narration comes later and is a separate step.
