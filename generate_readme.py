import re
from pathlib import Path
from urllib.parse import quote

def extract_frontmatter(content):
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not match:
        return {}
    fm = {}
    for line in match.group(1).splitlines():
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            if value.startswith('[') and value.endswith(']'):
                value = [v.strip().strip("'\"") for v in value[1:-1].split(',') if v.strip()]
            fm[key] = value
    return fm

def get_title(filename, frontmatter, content):
    if 'title' in frontmatter:
        return frontmatter['title']
    heading = re.search(r'^#\s+(.+)', content, re.MULTILINE)
    if heading:
        return heading.group(1).strip()
    return Path(filename).stem.replace('-', ' ').replace('_', ' ').title()

recipes = []
for md_file in Path('.').glob('*.md'):
    if md_file.name.lower() == 'readme.md':
        continue
    content = md_file.read_text(encoding='utf-8')
    fm = extract_frontmatter(content)
    title = get_title(md_file.name, fm, content)
    tags = fm.get('tags', [])
    if isinstance(tags, str):
        tags = [tags]
    recipes.append({
        'file': md_file.name,
        'title': title,
        'tags': tags
    })

# Sort alphabetically by generated title (case-insensitive)
recipes.sort(key=lambda r: r['title'].lower())

# Generate README with properly encoded links
lines = ['# Recipes\n']
for r in recipes:
    # URL-encode the filename so spaces and special characters work in links
    encoded_file = quote(r['file'])
    tag_str = ', '.join(r['tags']) if r['tags'] else ''
    if tag_str:
        lines.append(f"- [{r['title']}]({encoded_file}) — {tag_str}")
    else:
        lines.append(f"- [{r['title']}]({encoded_file})")

Path('README.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f"Generated README.md with {len(recipes)} recipes (sorted by title).")