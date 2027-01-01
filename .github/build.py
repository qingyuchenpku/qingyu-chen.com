"""Prepare the public files and sitemap from a full Git checkout."""
from pathlib import Path
from urllib.parse import quote
import shutil
import subprocess
import xml.etree.ElementTree as ET

def git(*args):
    return subprocess.check_output(['git', *args]).decode().strip()

def build():
    out = Path('_site')
    out.mkdir(exist_ok=False)
    root = 'https://' + Path('CNAME').read_text().strip() + '/'
    urls = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for name in git('ls-files', '-z').rstrip('\0').split('\0'):
        path = Path(name)
        if any(part.startswith('.') for part in path.parts) or path.is_symlink():
            continue
        if name == 'sitemap.xml':
            continue
        target = out / path
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, target)
        if path.suffix.lower() not in ('.html', '.pdf') or path.name == '404.html':
            continue
        url = ET.SubElement(urls, 'url')
        ET.SubElement(url, 'loc').text = root + quote(name.removesuffix('index.html') if path.name == 'index.html' else name)
        date = git('log', '-1', '--format=%cs', '--', name)
        if date:
            ET.SubElement(url, 'lastmod').text = date
    # Conference submissions link directly to this PDF across revisions.
    paper = out / 'Chen_Hiring_Around_Tariffs.pdf'
    if root != 'https://qingyu-chen.com/' or not paper.is_file():
        raise RuntimeError('Keep https://qingyu-chen.com/Chen_Hiring_Around_Tariffs.pdf available.')
    with paper.open('rb') as pdf:
        if pdf.read(5) != b'%PDF-':
            raise RuntimeError(f'{paper} must be a PDF.')

    ET.indent(urls)
    ET.ElementTree(urls).write(out / 'sitemap.xml', encoding='utf-8', xml_declaration=True)

if __name__ == '__main__':
    build()
