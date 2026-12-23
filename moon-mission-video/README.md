# Moon mission 3D video

116 s, 1920x1080, 30 fps three.js film: launch, booster / stage / fairing separation, lunar landing.

1. `npm i three@0.170 three-globe @fontsource/manjari && mkdir -p tex snd fr vo dl/sfx`
2. Copy `earth-blue-marble.jpg`, `earth-water.png`, `earth-night.jpg` from `node_modules/three-globe/example/img` to `tex/`,
   and `examples/textures/planets/moon_1024.jpg` from the three.js repository to `tex/`.
3. `python3 tex.py && python3 puff.py` (textures), `python3 vo.py` (Malayalam narration, ElevenLabs; convert `vo/all.mp3` to 48 kHz mono `vo/all.wav`), then `python3 snd.py` (soundtrack; first save Mixkit sound effects 774, 1714, 1715, 1717, 1718 and 1725 as 48 kHz stereo `dl/sfx/n<id>.wav`)
4. `node render.mjs o=fr from=0 to=3480` (split the range to render in parallel; needs Playwright)
5. `ffmpeg -framerate 30 -i fr/%05d.jpg -i snd/mix.wav -af loudnorm=I=-15:TP=-1.5 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest film.mp4`

Vertical 1080x1920 (Reels): add `v=1 w=1080` to the render command; framing and captions switch to the portrait layout.
