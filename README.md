# PDF story render
1. Make a GitHub repository and upload everything here, including the hidden .github folder.
2. Actions tab > render > Run workflow (keep 540 / 40 for the first draft).
3. When it finishes, download the "pdf_story" artifact.

The animation is 15 fps (shown at 30). A failed chunk can be retried with "Re-run failed jobs".
Public repositories run on free standard runners; private ones use your monthly minutes.
To check one shot locally: blender -b -P film.py -- --still 0
