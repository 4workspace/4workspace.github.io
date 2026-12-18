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

3. Add the Turkish text in `projects/<slug>/index.tr.md` (served at `/tr/projects/<slug>/`):

   ```markdown
   ---
   title: Proje adı
   summary: Kartta ve sayfanın başında görünen bir iki cümle.
   category: Gömülü yazılım
   role: Firmware ve donanım
   status: Prototip
   tags: [STM32, C, CAN]          # optional; only if some tags need translating
   specs:                        # replaces the English list, keys included
     MCU: STM32G474
     Arayüz: CAN-FD
   gallery:                      # captions only; order, media and speed come from index.md
     - file: board.webp
       caption: Montajı yapılmış prototip
   links:                        # labels only, matched by url
     - label: Kaynak kod
       url: https://github.com/4workspace/...
   ---

   ## Genel bakış
   Markdown body (link to other Turkish pages under /tr/)...
   ```

   Anything left out stays English, and a project without `index.tr.md` shows its English text on
   the Turkish site (the build prints a warning). Site-wide Turkish text (about, focus, experience)
   is in `site.tr.yml`; its lists replace the English ones, so keep them in step with `site.yml`.
   The EN | TR switch in the header links each page to the same page in the other language.

4. Preview locally, then push:

   ```sh
   pip install -r tools/requirements.txt
   python tools/build.py && python -m http.server -d _site
   ```

Icons available for `icon:` are chip, radio, air, drop, key, window and network.

The Turkish banner (`static/banner-tr-*.svg`) is drawn with the profile repo's artwork generator
(`4workspace/tools/build.py`, `banner()` with the Turkish role and tagline), like the English one.
