# Video

A code-drawn animation (plain JavaScript on a canvas), narrated by Lukas Sjoborg. The recordings are not included, so the video
cannot be rebuilt in full from this folder; `hires/index.html` with `renderFrame(seconds)` draws any single moment.

| File | What it does |
|---|---|
| `align_voice.py` | estimates when each phrase is spoken, from the pauses in the recordings |
| `hires/build.py` | writes `data.js` (numbers from the result files) and `timings.js` |
| `hires/scenes.js` | draws every scene |
| `hires/make_audio.py` | joins the recordings |
| `render.mjs`, `encode.m` | save the frames and make the MP4 |
