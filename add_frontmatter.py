import re
from pathlib import Path

def clean_title_from_filename(filename):
    stem = Path(filename).stem
    # Replace hyphens/underscores with spaces and title-case
    title = stem.replace('-', ' ').replace('_', ' ')
    return title.title()

def extract_existing_tags(content):
    # Look for lines like "Tags: Pasta" or "Tags: Pasta, Soup"
    match = re.search(r'^Tags?:\s*(.+)$', content, re.IGNORECASE | re.MULTILINE)
    if not match:
        return []
    raw = match.group(1).strip()
    # Split on commas and clean
    tags = [t.strip().lower() for t in raw.split(',') if t.strip()]
    return tags

def has_frontmatter(content):
    return content.startswith('---')

processed = 0
for md_file in Path('.').glob('*.md'):
    if md_file.name.lower() == 'readme.md':
        continue

    content = md_file.read_text(encoding='utf-8')
    if has_frontmatter(content):
        print(f"Skipped (already has frontmatter): {md_file.name}")
        continue

    title = clean_title_from_filename(md_file.name)
    tags = extract_existing_tags(content)

    # Build frontmatter
    fm_lines = ['---', f'title: {title}']
    if tags:
        tag_list = ', '.join(tags)
        fm_lines.append(f'tags: [{tag_list}]')
    else:
        fm_lines.append('tags: []')
    fm_lines.append('---')
    frontmatter = '\n'.join(fm_lines) + '\n\n'

    # Remove old Created and Tags lines
    cleaned = re.sub(r'^Created:.*\n?', '', content, flags=re.IGNORECASE | re.MULTILINE)
    cleaned = re.sub(r'^Tags?:.*\n?', '', cleaned, flags=re.IGNORECASE | re.MULTILINE)
    cleaned = cleaned.lstrip()

    new_content = frontmatter + cleaned
    md_file.write_text(new_content, encoding='utf-8')
    processed += 1
    print(f"Updated: {md_file.name} → title: {title}, tags: {tags}")

print(f"\nDone. Processed {processed} files.")