# Design

**Idea.** An eye that looks at what I make. It turns to each project, the project lights up, and now and then it blinks. The whole profile fits on one screen.

**Rules**
- One picture, one name, one short line per project.
- Few flat inks and ordered dots between them. The palette is black, cream and amber; blood red stays in the skin.
- PUNY is drawn in the same dots as the eye: solid blocks lit by it from above, their sides fall away into dots. Thin red dust goes on from the skin under the whole page and is thinnest behind text.
- The Caliginous sign is the pupil. Its shape is not changed.
- Every part is a link: the eye, the name, each project.

**Motion.** The gaze and the rows share one 10 s clock. The lids have two clocks of their own, 13.7 s and 31.1 s, so the blinks fall at uneven moments and the pattern repeats only after 71 minutes. With "reduce motion" the still pictures from `assets/still` are shown.

**Joints.** The page is cut into pieces so that each can be a link. Browsers soften the edges of pictures, so every piece has several coats of the same black behind it and no light line shows between them.

**Weight.** About 140 KB for a visitor. No scripts, external requests or Actions.

**Rebuild**

    python src/build.py          # everything, about a minute
    python src/build.py words    # all but the eye, a second

Words, links and timing are at the top of the file. Needs Python with numpy, opencv, Pillow and fontTools. The small text is outlines of Cascadia Mono from Windows (`FONTS` points to another folder); the font file is not included.
