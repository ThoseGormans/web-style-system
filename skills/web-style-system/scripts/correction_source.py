"""Small, deliberately limited grammar for editing one corroborated CSS value."""
import re

from verify_state import require


SELECTOR = r'[.#]?[A-Za-z][A-Za-z0-9_-]*'
BLOCK = re.compile(r'(' + SELECTOR + r')\s*\{([^{}]*)\}')
DECLARATION = re.compile(r'\s*([a-z][a-z0-9-]*)\s*:\s*([^;{}]+)')
SPACE = re.compile(r'(?:gap|row-gap|column-gap|letter-spacing|word-spacing|(?:margin|padding)(?:-(?:left|top|right|bottom))?)')
ALIGN = {
    'text-align': {'left', 'right', 'center', 'start', 'end'},
    'align-items': {'start', 'end', 'center', 'baseline', 'flex-start', 'flex-end'},
    'justify-content': {'start', 'end', 'center', 'space-between', 'flex-start', 'flex-end'},
    'flex-direction': {'row', 'column'},
    'flex-wrap': {'wrap', 'nowrap'},
}


def normalize(value):
    if re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?', value):
        rgb = value[1:]
        if len(rgb) == 3:
            rgb = ''.join(c*2 for c in rgb)
        return 'rgb(%d, %d, %d)' % tuple(bytes.fromhex(rgb))
    return value


def allowed(prop, value):
    if not isinstance(value, str) or not 0 < len(value) <= 160:
        return False
    if prop in ALIGN:
        return value in ALIGN[prop]
    if prop in ('color', 'background-color'):
        rgb = re.fullmatch(r'rgb\((\d{1,3}), (\d{1,3}), (\d{1,3})\)', value)
        return rgb and max(map(int, rgb.groups())) <= 255
    if prop == 'font-family':
        return all(re.fullmatch(r'(?:"[A-Za-z][A-Za-z0-9 -]*"|[A-Za-z][A-Za-z0-9 -]*)', name.strip())
                   and name.strip().lower() not in {'unset', 'initial', 'inherit', 'revert', 'revert-layer'}
                   for name in value.split(','))
    if prop == 'font-weight':
        return value.isascii() and value.isdecimal() and 1 <= int(value) <= 1000
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?px', value):
        return False
    return SPACE.fullmatch(prop) or (prop in ('font-size','line-height') and float(value[:-2]) > 0)


def patch(raw, selector, prop, observed, expected, token=None):
    """Replace a single literal. No cascade inference, CSS evaluation or file I/O."""
    require(re.fullmatch(SELECTOR, selector) and allowed(prop, observed) and allowed(prop, expected)
            and observed != expected, 'Unsupported declaration or value.')
    css = raw.decode('utf-8')
    require(not re.search(r'[/\\@!\x00]|url\s*\(', css, re.I), 'Unsupported stylesheet syntax.')
    matches = []
    pos = 0
    for block in BLOCK.finditer(css):
        require(not css[pos:block.start()].strip(), 'Only simple selector blocks are supported.')
        pos = block.end()
        offset = block.start(2)
        for piece in block[2].split(';'):
            if piece.strip():
                declaration = DECLARATION.fullmatch(piece)
                require(declaration, 'Unsupported CSS syntax.')
                if block[1] == selector and declaration[1] == prop:
                    literal = declaration[2].rstrip()
                    start = offset + declaration.start(2)
                    matches.append((start, literal))
            offset += len(piece)+1
    require(not css[pos:].strip() and len(matches)==1, 'Require one unambiguous source declaration.')
    start, literal = matches[0]
    require(normalize(literal) == observed, 'The source differs from the measured value.')
    if token is not None:
        require(re.fullmatch(r'--[A-Za-z][A-Za-z0-9_-]*',token), 'Invalid approved token.')
        expected = 'var('+token+')'
    return (css[:start]+expected+css[start+len(literal):]).encode('utf-8')


def sheet_hashes(root, graph, name):
    """Prove an exact inline stylesheet or a literal local import expansion."""
    from hashlib import sha256
    from verify_state import local

    def text(path):
        return local(root,path,must_exist=True).read_text(encoding='utf-8')

    def fingerprint(css):
        return sha256(css.encode('utf-8')).hexdigest()

    # Only include real stylesheet ancestors in this consumer's dependency chain.
    chain=graph[name]
    raw=text(name)
    hashes={fingerprint(raw)}
    for parent in chain[:-1]:
        if not parent.endswith('.css'):
            continue
        css=text(parent)
        included=[]
        def expand(match):
            path=(root/parent).parent/match[1]
            key=path.relative_to(root).as_posix()
            require(key in graph and key!=parent,'Unknown stylesheet dependency.')
            included.append(key)
            return text(key)
        expanded=re.sub(r'@import "\./([a-zA-Z0-9_-]+\.css)";',expand,css)
        if included.count(name)==1 and '@import' not in expanded:
            hashes.add(fingerprint(expanded))
    return hashes
