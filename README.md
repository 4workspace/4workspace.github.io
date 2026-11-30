# 4workspace.github.io

Source of [4workspace.github.io](https://4workspace.github.io), the project portfolio of
Ahmet Çetin. Every push to `main` rebuilds and deploys the site with GitHub Actions.

## Adding a project

1. Create `projects/<slug>/index.md`:

   ```markdown
   ---
   title: Project name
   summary: One or two sentences shown on the card and at the top of the page.
   year: 2026
   category: Firmware            # small label above the title
   role: Firmware & hardware
   status: Prototype             # optional
   icon: chip                    # placeholder icon when there is no media yet
   order: 5                      # position on the home page
   tags: [STM32, C, CAN]
   cover: board.webp             # optional: home-page card and link previews (defaults to the first image)
   hero: demo.mp4                # optional: top of the project page (defaults to cover);
                                 # a video here autoplays muted and looped
   specs:
     MCU: STM32G474
     Interface: CAN-FD
   gallery:                      # optional; without it every file in media/ is shown
     - file: board.webp
       caption: Assembled prototype
     - file: demo.mp4
       speed: 1.5                # optional playback speed for videos
   files:                        # optional labels for the downloads in files/
     - file: schematic.pdf
       label: Schematic (PDF)
   links:
     - label: Source code
       url: https://github.com/4workspace/...
   ---

   ## Overview
   Markdown body...
   ```

2. Import photos, renders, GIFs and videos (resized and converted to WebP / MP4):

   ```sh
   python tools/import_media.py ~/portfolyo-medya/<slug> <slug>
   ```

   Files inside a `files/` (or `dosyalar/`) subfolder are copied to `projects/<slug>/files/`
   as downloads: schematics, Gerbers, STEP models, firmware images.

3. Preview locally, then push:

   ```sh
   pip install -r tools/requirements.txt
   python tools/build.py && python -m http.server -d _site
   ```

Icons available for `icon:` are chip, radio, air, drop, key, window and network.
