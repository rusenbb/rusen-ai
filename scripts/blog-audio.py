#!/usr/bin/env python3
"""Turn narration chunks into a post's audio and wire it into the post.

    python3 scripts/blog-audio.py <post.md> <chunk1.mp3> [chunk2.mp3 ...]

Joins the chunks in order, encodes public/audio/blog/<slug>.m4a (AAC LC,
48 kHz mono, about 136 kb/s, like the existing posts) and writes the post's
`audio:` block (src, durationSeconds, an 80-bin RMS waveform normalised to its
loudest bin). The slug is the Markdown file name. Needs ffmpeg and numpy.
How the chunks are made: Drive Projects/Side/rusen-ai/procedures/blog-post.md.
"""
import os, re, subprocess, sys, tempfile
import numpy as np

post, chunks = sys.argv[1], sys.argv[2:]
if not chunks:
    sys.exit(__doc__)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug = os.path.splitext(os.path.basename(post))[0]
src = f"/audio/blog/{slug}.m4a"
out = os.path.join(root, "public", src.lstrip("/"))
text = open(post, encoding="utf-8").read()
title = re.search(r'^title: "(.*)"$', text, re.M).group(1)

with tempfile.TemporaryDirectory() as tmp:
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in chunks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-ac", "1", "-ar", "48000", "-c:a", "aac", "-b:a", "136k",
                    "-metadata", f"title={title}", "-metadata", "artist=Ruşen Birben",
                    "-movflags", "+faststart", out], check=True)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", out, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                     check=True, capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
rms = np.array([np.sqrt((b.astype(np.float64) ** 2).mean()) for b in np.array_split(x, 80)])
wave = [round(float(v), 3) for v in rms / rms.max()]
dur = round(len(x) / 8000)

block = f'audio:\n  src: "{src}"\n  durationSeconds: {dur}\n  waveform: [{", ".join(str(v) for v in wave)}]\n'
fm_end = text.index("\n---", 4) + 1
fm, body = text[:fm_end], text[fm_end:]
fm = re.sub(r"^audio:\n(?:  .*\n)+", "", fm, flags=re.M)
fm = re.sub(r"^(cover: .*\n)", block + r"\1", fm, flags=re.M) if re.search(r"^cover: ", fm, re.M) else fm + block
open(post, "w", encoding="utf-8").write(fm + body)
print(f"{out}  {dur}s")
