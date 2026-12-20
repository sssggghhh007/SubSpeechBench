"""Parse the exact publisher VTT revision used by the benchmark."""
import hashlib
import re


def verify(path, sha1, size=None):
    if size is not None and path.stat().st_size != size:
        raise ValueError(f'wrong byte count: {path}')
    h = hashlib.sha1()
    with path.open('rb') as fh:
        for block in iter(lambda: fh.read(4 * 1024 * 1024), b''):
            h.update(block)
    if h.hexdigest() != sha1:
        raise ValueError(f'wrong version (SHA-1 mismatch): {path}')


def milliseconds(value):
    h, m, s, ms = map(int, re.split(r'[:.]', value))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def parse_track(path, item):
    verify(path, item['publisher_reference_sha1'])
    data = path.read_text(encoding='utf-8-sig')
    if not data.startswith('WEBVTT'):
        raise ValueError(f'not WebVTT: {path}')
    stamp = r'(\d{2,}:[0-5]\d:[0-5]\d\.\d{3})'
    pattern = re.compile('^' + stamp + r'[ \t]+-->[ \t]+' + stamp + r'[^\n]*$', re.M)
    marks = list(pattern.finditer(data))
    if len(marks) != item['publisher_reference_cues']:
        raise ValueError(f'{path}: expected {item["publisher_reference_cues"]}, got {len(marks)} cues')
    rows = []
    for i, mark in enumerate(marks):
        stop = marks[i + 1].start() if i + 1 < len(marks) else len(data)
        lines = data[mark.end():stop].strip('\n').splitlines()
        start, end = map(milliseconds, mark.groups())
        rows.append(dict(id=item['id'], source_cues=[i + 1], start_ms=start, end_ms=end,
                         lines=lines, review_status='unreviewed_candidate',
                         text_score=False, timing_score=False))
    return rows
