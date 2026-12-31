# cv-tilt-shift-miniature

Drag-tilt and scroll-width selective focus miniature shader.

Live deployment: https://tanayprobo.github.io/cv-tilt-shift-miniature/

## Web (Full-Window Interactive)

Open the deployment URL above in a modern browser. Runs client-side with zero external dependencies using live camera (`Camera` / `Flip` / `Mirror`), image/video upload (or drag-and-drop), or a built-in domain-matched physics simulation (`Sim`). Interact directly with webcam motion, mouse/touch clicks, drags, scroll wheel, and synthesized WebAudio.

- `H`: Toggle HUD visibility
- `Space`: Hold to compare raw input
- `P`: Pause / resume
- `M`: Mirror camera
- `S`: Save PNG snapshot
- `F`: Fullscreen

## Local CLI (Python + OpenCV)

```bash
git clone https://github.com/tanayProbo/cv-tilt-shift-miniature.git
cd cv-tilt-shift-miniature
pip install -r requirements.txt
python main.py
```

Options:

```bash
python main.py --fullscreen
python main.py --input path/to/video_or_image
python main.py --sim --save-frame output.png --max-frames 30
```

CLI controls:

- `w`/`s`: Focus band
- `f`: Toggle fullscreen
- `s`: Save snapshot PNG
- `q` / `Esc`: Quit

## License

MIT
