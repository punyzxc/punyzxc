# Design

**Idea.** One line of black liquid metal pours out of the Y in PUNY and runs through the projects. A name stands on each bend and is mirrored in it; what the project is for lies under it in a few words. The page is one picture, cut only so that every bend can be clicked.

**The bends mean something.** At OQUVIA the stream splits in two arms, like the river a lesson there starts from. At HackFound it gathers into a ring. At Together drops come loose and hang free.

**Rules**
- A name and one short line per project. No headings, cards or captions.
- Every word is 3D and lit by the same scene. No flat text over the render.
- The Caliginous sign is the real one, only extruded.
- PUNY and the contact are black; the words are silver, so they read first. Colour comes only from the light: blue on the left, red on the right.

**Motion.** A light sweeps the letters, then a glint runs down the whole stream. All pieces share one 15 s clock. It stops with "reduce motion".

**Rebuild**

    python src/page.py en                   # Blender 5.2, set BLENDER if it is not the Steam copy
    python src/page.py ru
    python src/page.py en --sweep --draft   # light passes for the first piece, only if PUNY changes
    python src/compose.py                   # cuts, glints, both READMEs

Words live in `NAMES` and `WORDS` in `src/page.py` (render again after a change), links in `src/compose.py`, the text below the picture in `src/text.*.md`. Needs Python with numpy, opencv, Pillow, fontTools and brotli. No external requests, scripts or Actions.
