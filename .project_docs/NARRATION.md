# Blog narration (audio)

How the post audio in `public/audio/blog/` is made, so any agent can repeat it.

- Service: ElevenLabs through OpenRouter, `POST https://openrouter.ai/api/v1/audio/speech`. No ElevenLabs account or key is used.
- Model `elevenlabs/eleven-v4`, voice `brian` (same voice for EN and TR), `response_format: "mp3"`, `provider.options.elevenlabs.language_code` = `en` or `tr`.
- Text: title, description line, then headings and paragraphs as written. References block and URLs are left out; math and percentages are spelled out in words.
- Input limit is 10,000 characters per request; split at paragraph boundaries (about 3,800 characters) and join the parts.
- Output file: AAC LC `.m4a`, 48 kHz mono, about 136 kb/s, metadata title = post title, artist = "Ruşen Birben". Frontmatter `audio`: `src`, `durationSeconds`, 80-value `waveform` in 0..1.
- Auth: the OpenRouter key is injected by the cloud environment's network secret (environment "YOLO"), or the colab-runner secret `OPENROUTER_API_KEY` (expired on 2026-12-15; needs a fresh key before it works again).
