import re
from pathlib import Path
from urllib.parse import quote

MANUAL_START = "<!-- MANUAL -->"
MANUAL_END = "<!-- /MANUAL -->"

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

def get_manual_section():
    readme = Path('README.md')
    if not readme.exists():
        return f"{MANUAL_START}\n\n{MANUAL_END}\n\n"
    text = readme.read_text(encoding='utf-8')
    match = re.search(
        rf"{re.escape(MANUAL_START)}(.*?){re.escape(MANUAL_END)}",
        text,
        re.DOTALL
    )
    if match:
        return f"{MANUAL_START}{match.group(1)}{MANUAL_END}\n\n"
    return f"{MANUAL_START}\n\n{MANUAL_END}\n\n"

# Collect recipes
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

recipes.sort(key=lambda r: r['title'].lower())

# Build the generated part
generated = ['# Recipes\n']
for r in recipes:
    encoded_file = quote(r['file'])
    tag_str = ', '.join(r['tags']) if r['tags'] else ''
    if tag_str:
        generated.append(f"- [{r['title']}]({encoded_file}) — {tag_str}")
    else:
        generated.append(f"- [{r['title']}]({encoded_file})")

# Combine manual section + generated list
manual = get_manual_section()
final = manual + '\n'.join(generated) + '\n'

Path('README.md').write_text(final, encoding='utf-8')
print(f"Generated README.md with {len(recipes)} recipes (manual section preserved).")