from __future__ import annotations

import argparse
import re
from pathlib import Path
from urllib.request import Request, urlopen

CSS_URLS = [
    'https://fonts.googleapis.com/css2?family=Red+Hat+Text:wght@600;700&display=swap',
    'https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap',
    'https://fonts.googleapis.com/css2?family=Spline+Sans+Mono:wght@600&display=swap',
    'https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&amp;display=block'
]

USER_AGENT = (
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
)

BLOCK_RE = re.compile(
    r'(?:/\*\s*(?P<subset>[^*]+?)\s*\*/\s*)?@font-face\s*\{(?P<body>.*?)\}',
    re.DOTALL,
)
URL_RE = re.compile(r'url\((?P<url>https://[^)\'"\s]+\.woff2)\)')
WEIGHT_RE = re.compile(r'font-weight:\s*([^;]+);')
STYLE_RE = re.compile(r'font-style:\s*([^;]+);')
FAMILY_RE = re.compile(r'font-family:\s*[\'"]([^\'"]+)[\'"];')


def slugify(value: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')


def fetch_text(url: str) -> str:
    req = Request(url, headers={'User-Agent': USER_AGENT})
    with urlopen(req, timeout=20) as resp:
        return resp.read().decode('utf-8')


def fetch_bytes(url: str) -> bytes:
    req = Request(url, headers={'User-Agent': USER_AGENT})
    with urlopen(req, timeout=20) as resp:
        return resp.read()


def main() -> None:
    parser = argparse.ArgumentParser(description='Download Google Fonts WOFF2 subsets.')
    parser.add_argument('--css-url', default=CSS_URLS, nargs='+', help='Google Fonts css2 URL')
    parser.add_argument('--out-dir', type=Path, default=Path('static/fonts'))
    parser.add_argument('--web-path', default="/static/fonts", help='Public URL prefix in CSS')
    parser.add_argument('--css-out', type=Path, default=Path('fonts-faces.css'))
    parser.add_argument(
        '--subsets',
        nargs='+',
        default=['latin', 'latin-ext', 'fallback'],
        help='Subsets to keep (e.g. latin latin-ext)',
    )
    args = parser.parse_args()

    allowed_subsets = {s.lower() for s in args.subsets}
    args.out_dir.mkdir(parents=True, exist_ok=True)

    generated_blocks: list[str] = []
    downloaded_count = 0
    for css_url in args.css_url:
        css_text = fetch_text(css_url)

        for match in BLOCK_RE.finditer(css_text):
            subset = (match.group('subset') or 'unknown').strip().lower()
            body = match.group('body')

            if subset not in allowed_subsets:
                continue

            url_match = URL_RE.search(body)
            family_match = FAMILY_RE.search(body)
            weight_match = WEIGHT_RE.search(body)
            style_match = STYLE_RE.search(body)

            if not (url_match and family_match):
                continue

            remote_url = url_match.group('url')
            family_slug = slugify(family_match.group(1))
            weight_slug = slugify(weight_match.group(1)) if weight_match else '400'
            style_slug = slugify(style_match.group(1)) if style_match else 'normal'
            subset_slug = slugify(subset)

            filename = f'{family_slug}-{subset_slug}-{weight_slug}-{style_slug}.woff2'
            local_file = args.out_dir / filename
            public_url = f'{args.web_path.rstrip('/')}/{filename}'

            if not local_file.exists():
                local_file.write_bytes(fetch_bytes(remote_url))
                downloaded_count += 1
                print(f'Downloaded {filename}')
            else:
                print(f'Skipped existing {filename}')

            updated_body = URL_RE.sub(f"url('{public_url}')", body, count=1)
            if 'font-display:' not in updated_body:
                updated_body = updated_body.rstrip() + '\n  font-display: swap;\n'

            generated_blocks.append(f'/* {subset} */\n@font-face {{{updated_body}}}')

    args.css_out.write_text("\n\n".join(generated_blocks) + '\n', encoding='utf-8')
    print(f'Done. Downloaded {downloaded_count} file(s); wrote {len(generated_blocks)} @font-face rules to {args.css_out}.')


if __name__ == "__main__":
    main()
