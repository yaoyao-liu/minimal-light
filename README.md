# Personal website

Static site (no framework, no build dependencies at runtime) served by GitHub Pages.

## Edit content

| What | Where |
|---|---|
| Bio, news, experience, education, honors, service | `data/site.json` |
| Papers (each gets its own project page) | `data/papers.json` |
| Look & feel | `assets/css/site.css` |
| Interactions (hero field, filters, theme toggle) | `assets/js/site.js` |

After editing, regenerate the pages and commit the output:

```bash
python3 build.py
```

This writes `index.html` and `projects/<slug>/index.html`.

### Adding a paper

Append an entry to `data/papers.json`. Fill `tldr` and `abstract` to populate the project page; leave them empty to show a placeholder. Optional fields: `thumb` (image), `video` (mp4 teaser), `links` (any label → URL).

## Preview locally

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```
