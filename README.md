# Tewodros Ayalew – Full-Stack Portfolio

A recruiter-ready, bilingual (**English / አማርኛ**) personal portfolio built with a **Python + Flask** backend and a **HTML5 / CSS3 / JavaScript (ES6+)** frontend that also works cleanly as a standalone static site (e.g. Netlify or GitHub Pages).

---

## Project Structure

```
my portfolio/
├── index.html          ← Main portfolio (EN/AM toggle, timeline, projects + case studies, share hub)
├── cv.html             ← Print-ready, ATS-friendly Curriculum Vitae / Resume page
├── style.css           ← Responsive dark/indigo theme, timeline, modal, and print/UI styles
├── script.js           ← Language switcher, typed roles, project filters, modal, API + mailto form, dynamic share links
├── server.py           ← Flask backend (serves site, /api/contact, /api/files, /files/<path>, /health)
├── netlify.toml        ← Static hosting configuration for Netlify
├── SHARE_LINK.md       ← Quick reference for live, local, and shareable portfolio links
├── requirements.txt    ← Python dependencies (Flask, Flask-CORS)
├── assets/
│   ├── images/         ← Built-in SVG project previews + drop real profile.jpg, project-*.png, cert-*.jpg, or ../cv.pdf
│   └── ...
├── data/
│   └── messages.json   ← Contact form submissions (auto-created by Flask)
└── README.md
```

---

## Quick Start

### Option A: Run with Python + Flask (Full Backend)
```bash
python -m venv venv
venv\Scripts\activate      # Windows (or source venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python server.py
```
Then open `http://localhost:3000`.

### Option B: Preview Statically with Node.js or Browser
- Double-click `index.html` or run `npx serve . -l 3000`.
- The contact form automatically falls back to `mailto:tedyson2123@gmail.com`, and the Resume/CV buttons open `cv.html` (or download `assets/cv.pdf` if present).

---

## API Endpoints (Flask Backend)

| Method | Path             | Description                                     |
|--------|------------------|-------------------------------------------------|
| GET    | `/`              | Serves the portfolio frontend                   |
| POST   | `/api/contact`   | Validates, sanitizes, and saves contact message |
| GET    | `/api/messages`  | Lists saved messages *(dev use)*                |
| GET    | `/api/files`     | Lists downloadable `.pdf`/`.jpg`/`.png` in `assets/` |
| GET    | `/files/<path>`  | Serves whitelisted files safely from `assets/`  |
| GET    | `/health`        | Server health check                             |

---

## Customisation

- **Profile Photo & Real Screenshots:** Place `profile.jpg`, `project-hotel.png`, `project-library.png`, `project-inventory.png`, and `project-portfolio.png` inside `assets/images/`. Until added, crisp custom SVG previews and a monogram avatar are shown automatically.
- **PDF CV:** Place `cv.pdf` inside `assets/` (`assets/cv.pdf`) to enable direct PDF download across all CV buttons (otherwise `cv.html` opens as a printable Resume).
- **Share URL:** See `SHARE_LINK.md`. When deployed over HTTP/HTTPS, `#share-url` automatically uses the live hosted URL.

---

## License

MIT © 2026 Tewodros Ayalew
