"""Draws the fixed images: header, project banners, technology cards, buttons and the profile picture."""
import json
from pathlib import Path
from draw import *

ICONS = json.loads((Path(__file__).parent / 'icons.json').read_text())
# Simple drawings for things that have no free logo.
OWN = {
    'sql': '<path d="M4 6c0-4 16-4 16 0v12c0 4-16 4-16 0zM4 6c0 4 16 4 16 0M4 12c0 4 16 4 16 0" fill="none" stroke="{c}" stroke-width="2"/>',
    'compose': '<path d="M3 3h8v8H3zM13 3h8v8h-8zM3 13h8v8H3zM13 13h8v8h-8z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
    'lambda': '<path d="M6 3h4l8 18M11 10 5 21" fill="none" stroke="{c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
    'bucket': '<path d="M3 6h18l-3 15H6zM3 6c0-3 18-3 18 0s-18 3-18 0" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
    'queue': '<path d="M2 6h5v12H2zM9.5 6h5v12h-5zM17 6h5v12h-5z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
    'shield': '<path d="M12 2l8 3v7c0 5-4 8-8 10-4-2-8-5-8-10V5zM8 12h8" fill="none" stroke="{c}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>',
    'code': '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    'linkedin': '<path d="M5 9v11M5 4.5v.1M11 20V9M11 14c0-6 8-6 8 0v6" fill="none" stroke="{c}" stroke-width="3.4" stroke-linecap="round"/>',
    'globe': '<path d="M12 2a10 10 0 100 20 10 10 0 000-20zM2 12h20M12 2c-6 6-6 14 0 20 6-6 6-14 0-20" fill="none" stroke="{c}" stroke-width="2"/>',
}


def icon(key, x, y, size, color):
    body = OWN[key].replace('{c}', color) if key in OWN else f'<path fill="{color}" d="{ICONS[key]}"/>'
    return f'<g transform="translate({x:g} {y:g}) scale({size / 24:g})">{body}</g>'


ROLES = 'Software Engineering Student  |  Aspiring DevOps & Cloud Engineer  |  Exploring Agentic AI'
S_WD, S_WG = [128, 84, 74, 82, 122], [820, 640, 600, 640, 800]
A_WD, A_WG = [118, 82, 78, 88, 126], [820, 640, 600, 660, 820]


def rack(x, y, w=250):
    """Three servers behind one gate. The gate is the pink thing: nothing gets in without passing it."""
    b = ''
    for i in range(3):
        yy = y + i * 78
        b += rect(x, yy, w, 62, CARD, 10, LINE)
        b += ''.join(rect(x + 22 + j * 15, yy + 19, 6, 24, LINE, 3) for j in range(6))
        b += f'<circle cx="{x + w - 28}" cy="{yy + 31}" r="6" fill="{INK if i == 1 else MUTED}" {"class=led" if i == 1 else ""}/>'.replace('class=led', 'class="led"')
        b += rect(x + w - 92, yy + 27, 44, 8, LINE, 4)
    return b


def header():
    w, h = 1280, 476
    b = f'<path d="M800 1h465.500a14 14 0 0114 14v446a14 14 0 01-14 14H690z" fill="{DARK}"/>'
    b += name('Salma', 58, 176, 168, S_WD, S_WG) + name('Ahmed', 58, 316, 168, A_WD, A_WG)
    b += text('Software Engineering Student', 64, 374, 25, INK, wght=600)
    b += text('Aspiring DevOps & Cloud Engineer  |  Exploring Agentic AI', 64, 406, 22.5, INK, wght=560)
    b += text('Infrastructure and automation with the safety checks built in.', 64, 441, 20, MUTED)
    y = 238
    b += f'<path d="M800 {y}H970" stroke="{MUTED}" stroke-width="3" stroke-dasharray="2 11" stroke-linecap="round"/>'
    b += rack(970, 129)
    b += rect(886, 151, 12, 64, PINK, 6, extra='class="up"') + rect(886, 261, 12, 64, PINK, 6, extra='class="down"')
    b += f'<circle class="dot" cx="850" cy="{y}" r="11" fill="{INK}"/>'
    css = ('.dot{animation:go 3.2s .5s cubic-bezier(.5,0,.2,1) both}.up{animation:u 3.2s .5s both}.down{animation:d 3.2s .5s both}.led{animation:l 3.2s .5s both}'
           '@keyframes go{0%{transform:translateX(-40px);opacity:0}12%{opacity:1}35%,50%{transform:translateX(14px)}90%,100%{transform:translateX(98px)}}'
           '@keyframes u{0%,42%{transform:translateY(23px)}54%,100%{transform:none}}@keyframes d{0%,42%{transform:translateY(-23px)}54%,100%{transform:none}}'
           f'@keyframes l{{0%,86%{{fill:{MUTED}}}100%{{fill:{INK}}}}}')
    save('header.svg', svg(w, h, f'Salma Ahmed. {ROLES.replace("  |  ", ", ")}. Infrastructure and automation with the safety checks built in.', b, css))


def gate(x, y, h, state):
    c = {'open': MUTED, 'shut': PINK, 'wait': LINE}[state]
    if state == 'open':
        return rect(x, y, 10, h * .27, c, 5) + rect(x, y + h * .73, 10, h * .27, c, 5)
    return rect(x, y, 10, h, c, 5)


def project(file, title, kind, art, h, size):
    b = f'<path d="M430 1h395.500a14 14 0 0114 14v{h - 30}a14 14 0 01-14 14H370z" fill="{DARK}"/>' + art
    b += display(title, 32, h / 2 + 8, size, INK, 780, 104)
    b += text(kind, 34, h / 2 + 42, 18, MUTED, wght=520)
    save(file, svg(840, h, f'{title}. {kind}.', b))


def projects():
    # guardedagent: a request passes two checks and is refused at the third
    a = f'<path d="M478 125H643" stroke="{MUTED}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>'
    a += ''.join(gate(510 + i * 75, 65, 120, s) for i, s in enumerate(['open', 'open', 'shut', 'wait']))
    a += f'<circle cx="634" cy="125" r="13" fill="{INK}"/>'
    project('project-guardedagent.svg', 'guardedagent', 'Solo graduation project, in progress', a, 250, 46)
    # Rental Manager: one lit window per flat
    a = ''
    for r in range(3):
        for c in range(6):
            x, y = 478 + c * 54, 38 + r * 48
            lit = (r, c) in ((0, 1), (1, 4), (2, 2))
            f = PINK if (r, c) == (1, 2) else INK if lit else CARD
            a += f'<path d="M{x} {y + 36}V{y + 15}a15 15 0 0130 0v21z" fill="{f}" stroke="{LINE}"/>'
    project('project-rental-manager.svg', 'Rental Manager', 'My part of a three-person team project', a, 200, 40)
    # myshell: two processes joined by a pipe
    a = f'<path d="M632 62V88M632 88H545V108M632 88H719V108" fill="none" stroke="{LINE}" stroke-width="3"/>'
    a += rect(577, 24, 110, 40, CARD, 9, LINE) + text('myshell', 632, 50, 17, INK, wght=650, anchor='middle')
    a += rect(599, 130, 66, 12, LINE, 0) + ''.join(f'<circle cx="{610 + i * 22}" cy="136" r="4" fill="{PINK}"/>' for i in range(3))
    for x, t in ((490, 'cat'), (664, 'grep')):
        a += rect(x, 108, 110, 56, CARD, 9, LINE) + text(t, x + 55, 142, 17, INK, wght=650, anchor='middle')
    project('project-myshell.svg', 'myshell', 'A small Unix shell, written in C', a, 200, 40)


STACK = [
    ('languages', 'Programming languages', [('python', 'Python'), ('c', 'C'), ('cpp', 'C++'), ('java', 'Java'), ('js', 'JavaScript'), ('sql', 'SQL')]),
    ('devops', 'DevOps and infrastructure', [('linux', 'Linux'), ('docker', 'Docker'), ('compose', 'Compose'), ('ansible', 'Ansible'), ('actions', 'Actions')]),
    ('cloud', 'Cloud and automation', [('bash', 'Bash'), ('lambda', 'Lambda*'), ('bucket', 'S3*'), ('queue', 'SNS, SQS*')]),
    ('backend', 'Backend development', [('node', 'Node.js'), ('express', 'Express'), ('fastapi', 'FastAPI'), ('postgres', 'PostgreSQL'), ('mongo', 'MongoDB')]),
    ('agents', 'Agentic AI and guardrails', [('langgraph', 'LangGraph'), ('langchain', 'LangChain'), ('ollama', 'Ollama'), ('shield', 'Guardrails')]),
    ('tools', 'Tools and platforms', [('git', 'Git'), ('github', 'GitHub'), ('code', 'VS Code'), ('figma', 'Figma'), ('vercel', 'Vercel')]),
]


def stack():
    for key, title, items in STACK:
        b = text(title, 22, 36, 18, INK, wght=680)
        step = 366 / len(items)
        for i, (ic, label) in enumerate(items):
            x = 22 + step * (i + .5)
            b += icon(ic, x - 15, 62, 30, PINK if i == 0 else INK) + text(label, x, 118, 13.2, MUTED, wght=540, anchor='middle')
        save(f'stack-{key}.svg', svg(410, 140, f'{title}: ' + ', '.join(l.strip('*') for _, l in items), b, bg=DARK))


def buttons():
    for file, ic, label, solid in (('email', 'gmail', 'Email', True), ('linkedin', 'linkedin', 'LinkedIn', False), ('portfolio', 'globe', 'Portfolio', False)):
        w = round(width(label, 17, wght=650) + 74)
        fg = BG if solid else INK
        b = rect(1, 1, w - 2, 42, PINK if solid else BG, 21, PINK if solid else ROSE, 'stroke-width="2"')
        b += icon(ic, 20, 13, 18, fg if solid else PINK) + text(label, 48, 28, 17, fg, wght=650)
        save(f'button-{file}.svg', svg(w, 44, label, b, bg=None))


def pictures():
    """Sources for the PNGs you upload by hand: profile picture and LinkedIn banner."""
    b = rect(0, 0, 1000, 1000, BG)
    sw = width('S', 560, 'Anybody', 840, 100) - 14
    aw = width('A', 560, 'Anybody', 840, 100)
    x = 500 - (sw + aw) / 2
    b += display('S', x, 640, 560, INK, 840, 100) + display('A', x + sw, 640, 560, INK, 840, 100) + rect(330, 730, 340, 34, PINK, 17)
    (ROOT / 'upload').mkdir(exist_ok=True)
    (ROOT / 'upload' / 'avatar.svg').write_text(svg(1000, 1000, 'SA', b, bg=None))
    b = rect(0, 0, 1584, 396, BG) + f'<path d="M1230 0H1584V396H1150z" fill="{DARK}"/>'
    b += name('Salma', 420, 130, 120, S_WD, S_WG) + name('Ahmed', 420, 232, 120, A_WD, A_WG)
    b += text('Aspiring DevOps & Cloud Engineer  |  Exploring Agentic AI', 424, 290, 25, INK, wght=560)
    b += text('Infrastructure and automation with the safety checks built in.', 424, 326, 22, MUTED)
    b += f'<path d="M1190 168H1290" stroke="{MUTED}" stroke-width="3" stroke-dasharray="2 11" stroke-linecap="round"/>' + f'<g transform="translate(1290 59)">{rack(0, 0, 230)}</g>'
    b += rect(1240, 81, 12, 64, PINK, 6) + rect(1240, 191, 12, 64, PINK, 6) + f'<circle cx="1210" cy="168" r="11" fill="{INK}"/>'
    (ROOT / 'upload' / 'linkedin-banner.svg').write_text(svg(1584, 396, 'Salma Ahmed', b, bg=None))


header(); projects(); stack(); buttons(); pictures()
