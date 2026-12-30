# How to make one reel
Goal: one new 30 to 38 second Hindi motivational reel for @justai09, put in `queue/`. The bot adds the voice and posts it (Tue and Thu evening, India time).

1. **Pick the topic.** First any reel in `studio/reels/` that is not in `queue/` or listed as queued or posted below. After that, the next unused idea below. Write a clear, logical story: hook in the first 2 seconds, one idea, a turn, a clear ending. Check any number by calculation. No comment, DM or link prompts. No medical, political, religious or money advice, and no real people.
2. **Voice.** ElevenLabs, voice `V5edweUl22SRhFZeRyuH` (Bunty), model `eleven_v4`, 1 take, script about 330 characters. Read the flow status for word times. If credits are too low, or it stays busy after 3 tries several minutes apart, use `studio/free_voice.py`.
3. **Design.** New folder `studio/reels/<name>/` with `scenes.js`, `timeline.json` (S = scene starts, seg = [voice start, voice end, place on timeline], leaving 0.3 to 0.8 s of pause between lines) and `music.json`. Copy the structure of `45-days`. Every reel must look different from the last ones: new colours, objects, fonts, layouts, transitions and music. Style: photo-like cut-out objects, a very big word with a small serif or handwritten one, words landing on the voice, English on-screen text, layered depth. Render new objects with `make_objects.py` (pip install bpy; it needs the Khronos glTF sample models only for the loaded ones) or draw them in canvas.
4. **Check.** `python3 render.py <name> stills <times>` and look at /tmp/sheet.jpg. Nothing may overlap or be cut off. Keep text between y=250 and y=1570.
5. **Render.** `python3 bed.py <name>`, `python3 render.py <name> video` (needs playwright, numpy, scipy, ffmpeg).
6. **Queue it.** Make `queue/YYYY-MM-DD-<name>/` with `video.mp4`, `bed.m4a` and `meta.json`: {"caption", "duration", "segments" (same as seg), "voice_url" (the ElevenLabs fallback_download_url, valid about a day)}. For the free voice, put `voice.mp3` there and leave voice_url empty. Keep video.mp4 under 18 MB. Commit and push to main. Check that the "Build reel" run succeeds and that `final.mp4` appears.
7. **Caption.** Hindi hook, 2 to 4 short lines, one line of plain English search words, exactly 5 hashtags, then credits: "Voice: ElevenLabs" and any CC BY models used.

## Ideas not used yet
हार मानने से पहले ये देखो (vintage boxing poster) · लोग क्या कहेंगे (old newspaper collage) · कल से करूँगा (surreal desert of clocks) · अकेले चलना सीखो (mountain, moonlight) · डिसिप्लिन बनाम मोटिवेशन (matchstick and engine) · गिरना ज़रूरी है (pottery mended with gold)
## Queued
45-days (queued 30 Dec 2026, black and gold, ElevenLabs voice)
## Already posted
daily-beats-talent (28 Dec 2026)
