# Supper Club

Sean's dinner planner, installed on his iPhone home screen from GitHub Pages
(https://seanjarni.github.io/supper-club/). Built on claude.ai first; this repo is the standalone copy.

- `original/index.html`: the claude.ai version, exactly as it is there. Make changes here.
- `tools/build.py`: turns it into `index.html` (home-screen tags, phone-only storage, offline) and bumps `sw.js`.
- Never commit personal data. Plans, recipes and photos live on the phone (localStorage + IndexedDB)
  and move only through the in-app backup file.
