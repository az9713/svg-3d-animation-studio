"""Write the local screening room from verified movies and their actual files."""
from pathlib import Path
from html import escape
import json
from urllib.parse import quote
from studio_review import films

root = Path(__file__).resolve().parent
cards = []
for slug, title in films.items():
    production = root / slug
    review = root/'screening'/slug
    record = json.loads((review/'independent-playback.json').read_text())
    assert record['browser']['ended']
    def href(file):
        return quote(file.relative_to(root).as_posix(), safe='/')
    links = []
    for file, label in [(production/'README.md','Production journal'),(production/'proof.mp4','Motion proof'),(review/'decoded-storyboard.jpg','Decoded storyboard'),(production/'receipts.zip','Receipts'),(review/'independent-playback.json','Playback check')]:
        if file.exists():links.append(f'<a href="{href(file)}">{label}</a>')
    source=json.loads((review/'source/source-edition.json').read_text())
    blend=production/source['scene']
    links.append(f'<a href="{href(blend)}">Blender scene</a>')
    cards.append(f'<section id="{slug}"><h2>{escape(title)}</h2><video controls playsinline preload="metadata" poster="screening/{slug}/poster.jpg" src="{slug}/film.mp4"></video><nav>{"".join(links)}</nav></section>')
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Five short films · SVG &amp; 3D Design</title>
<style>html{color-scheme:dark;background:#111616;color:#eae6dc;font:17px/1.55 "Segoe UI",sans-serif}body{max-width:62rem;margin:auto;padding:2rem 4vw 6rem}h1,h2{font-family:Georgia,serif;line-height:1.12}h1{font-size:clamp(2.5rem,8vw,5rem);margin:1rem 0 2rem}h2{font-size:clamp(1.6rem,4.5vw,2.5rem)}video{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#090e0f}section{margin:3rem 0 5rem}nav{display:flex;gap:.5rem 1.3rem;flex-wrap:wrap;margin:.9rem 0}a{color:#d8ba81;text-underline-offset:.2em}a:focus-visible{outline:2px solid #fff}</style>
<main><h1>Five short films</h1>''' + ''.join(cards) + '</main></html>'
(root/'index.html').write_text(html,encoding='utf8')

