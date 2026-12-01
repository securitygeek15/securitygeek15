import os
import datetime
from collections import deque
from xml.sax.saxutils import escape

# 36x40 Pixel Art Grid
PIXEL_ART_RAW = [
    "⬜⬜⬜⬜⬜⬜🟧⬜⬜⬜🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜🟧🟧⬜⬜🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜🟧⬜🟧🟧⬜🟧🟧🟧⬜🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜🟧🟧🟧🟧🟨🟧🟧⬜🟨🟧🟧🟧🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧⬜🟧🟧🟧🟨🟨🟧🟨⬜🟧🟧⬜🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧🟧🟧🟧🟧🟨🟧🟧🟨🟨🟨⬜🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧🟧🟧🟧🟧🟧🟧🟨🟨🟨🟨🟧🟧🟧🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧⬜🟦🟦🟦🟦🟦🟦🟦🟦🟦🟦🟧🟧🟧⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧🟦🟦🟪🟪⬜⬜🟪🟦🟦🟦🟦🟦🟦🟦⬛⬛⬛⬛⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "🟧🟦🟪⬜🟪⬜⬜🟪🟦🟦🟦🟦🟦🟦🟦🟦🟦🟧🟧🟧⬛⬛⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜🟦⬜⬜🟪🟦🟦🟦🟦🟦🟦🟨🏽🟦🟦🟦🟧🟧🟧⬛🟧🟧🟧⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜🟦🟦🟦🟦🏼🏽⬛⬜🏽🏼🏽🏻🏽🟦🟦🟦🟦🟧🟧🟧🟦⬛⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬛🟦🏼🏻🏼🟦⬜🏼🏻🏽🏼⬛🟧🟧🟦🟧⬛🟧🟦⬛🏼🏻🏽⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬛🏼🏻🏻🏻🏻🏻🏻🏼⬛⬛⬜⬛🟧🟧⬛⬛🟦🟦🏼⬛🏽🏻🏽⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬛🏼🏽🏼🏻🏻🏻🏻🏽⬛⬜⬜⬛🟧⬛⬜🟦🟦🏼🟦🟦🟦🟦🏼🏽⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬛🏼🏻⬜🏽🏼🏽⬛🟧🟪⬜🟦⬛⬜⬜🟦🟦🟦🟦🟦🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🏼🏼🏼🏽⬛🟧🟧🟧🟪🟧⬛⬜⬜🟦🟦🟦⬜⬜⬜⬜🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛⬛⬛⬛⬛🟪⬜🟧🟧⬛🟧⬛⬛⬜🟦🟦⬜⬜⬜⬜⬜⬜🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟪⬜⬜⬜⬜🟪🟦🟧🟧🟧🟧⬛🟦🟦⬜⬜🟦🟦🟦🟦⬜🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟪🟦🟦🟦🟪⬛🟧⬛🟧🟧⬛🟦🟦🟦⬜⬜🟦⬜⬜🟦⬜🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬛🟦🟪🟦🟧🟧⬛🟧⬛⬛⬛⬛🟦🟦⬜⬜🟦⬜⬜🟦🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬛🟪⬜🟪🟧🟧🟧⬛🟦⬛🟧⬛🟦🟦⬜⬜🟦🟦🟦🟦🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬛⬜⬜🟧🟧🟧🟧⬛🟧🟧⬛🏼🟦🟦⬜⬜⬜⬜🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬛🟧🟧🟧🟦🟧🟧🟧🟧⬛🏽🟦🟦🟦⬜⬜⬜🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬛⬛⬛🟧🟧🟧🟧🟧🟧🟧🟧⬛🟦🟦🟦🟦🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬛🟧🟧🟧⬛🟧🟧🟧🟧🟧🟧🟧🟧🟧🟦🟦🟦🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬛🟧🟧🟧🟧🟧⬛🟧🟧🟧⬛🟧🟧⬛🟦⬜⬜🟧🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟧🟧🟧🟧🟧🟧⬛⬛⬛⬛⬛⬛⬛🟦⬜🟧🟧🟧🟧🟦⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟧🟧🟧🟧🟧⬛⬛⬛⬛⬜⬜⬛⬛🟦🟧🟧🟧🟧🟦🟧🟧⬛⬛⬛⬜⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟧🟧🟧⬛⬛🟧⬛🟧⬛⬜⬜⬜⬜⬛⬛🟧🟧🟧🟧🟧🟧🟧🟧🟧⬛⬜⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬛🟧🟧🟧🟧🟧🟧⬛🟧⬛⬛⬜⬜⬜⬜⬜⬛🟧🟧🟧🟧🟧🟧🟧⬛🟧⬛⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬛🟧🟧🟧🟧⬛🟧🟧⬛🟦⬛⬜⬜⬜⬜⬜⬛⬛🟧🟧🟧🟧🟧⬛🟧⬛⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬛⬛⬛⬛🟧🟧⬛🟦🟦⬛⬜⬜⬜⬜⬜⬜⬜⬛🟧🟧⬛⬛🟧🟧⬛⬜⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬛⬛⬛⬛🟦🟦🟦⬛⬜⬜⬜⬜⬜⬜⬜⬜⬛⬛🟧🟧🟧⬛⬛⬛⬜⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🟦🟦🟦⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛⬛⬛🟦⬛⬛⬛⬜⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🟦🟦🟦⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜🟦🟦🟦🟦🟦⬛⬜⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🟦🟦⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜🟦🟦🟦🟦🟦⬛⬜",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🏻🏻⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🟦🟦🟦🟦⬛⬛",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛⬛⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛🏻🏻🏽🏻🏼⬛",
    "⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬛⬛⬛⬛⬛⬛",
]

PIXEL_COLORS = {
    "🟧": "#f97316",
    "🟦": "#2563eb",
    "🟨": "#facc15",
    "🟪": "#9333ea",
    "⬛": "#0d1117",
    "🏻": "#fadcbc",
    "🏼": "#e0ac69",
    "🏽": "#c68642",
    "⬜": "#ffffff",
}

def get_pixel_art_rects(pixel_size=9.5):
    rows = len(PIXEL_ART_RAW)
    cols = len(PIXEL_ART_RAW[0])

    # Flood-fill exterior '⬜' cells so background blends seamlessly with dark/light mode,
    # while enclosed '⬜' cells (eyes, shirt details) remain crisp white.
    exterior = set()
    queue = deque()
    for r in range(rows):
        for c in (0, cols - 1):
            if PIXEL_ART_RAW[r][c] == "⬜" and (r, c) not in exterior:
                exterior.add((r, c))
                queue.append((r, c))
    for c in range(cols):
        for r in (0, rows - 1):
            if PIXEL_ART_RAW[r][c] == "⬜" and (r, c) not in exterior:
                exterior.add((r, c))
                queue.append((r, c))

    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in exterior:
                if PIXEL_ART_RAW[nr][nc] == "⬜":
                    exterior.add((nr, nc))
                    queue.append((nr, nc))

    rects = []
    for r in range(rows):
        c = 0
        while c < cols:
            ch = PIXEL_ART_RAW[r][c]
            if ch == "⬜" and (r, c) in exterior:
                c += 1
                continue
            run_end = c + 1
            while run_end < cols and PIXEL_ART_RAW[r][run_end] == ch:
                if ch == "⬜" and (r, run_end) in exterior:
                    break
                run_end += 1
            color = PIXEL_COLORS[ch]
            x = round(c * pixel_size, 2)
            y = round(r * pixel_size, 2)
            w = round((run_end - c) * pixel_size, 2)
            h = round(pixel_size, 2)
            rects.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
            c = run_end
    return "\n".join(rects)

def get_dots(text, length):
    text = str(text)
    just_len = max(0, length - len(text))
    if just_len <= 2:
        dot_map = {0: '', 1: ' ', 2: '. '}
        return dot_map.get(just_len, '')
    return ' ' + ('.' * just_len) + ' '

def static_dots(label_len, value, total_width=61):
    # ". " (2) + label_len + ":" (1) + dots + value == total_width
    dots_len = max(2, total_width - 3 - label_len - len(value) - 2)
    return ' ' + ('.' * dots_len) + ' '

def build_svg(is_dark, stats=None):
    if stats is None:
        stats = {
            'age_data': '17 years, 9 months, 0 days',
            'repo_data': '14',
            'contrib_data': '14',
            'star_data': '45',
            'commit_data': '240',
            'follower_data': '13',
            'loc_data': '48,920',
            'loc_add': '52,140',
            'loc_del': '3,220'
        }

    # Color tokens matching Andrew Grant neofetch aesthetic
    if is_dark:
        bg_fill = "#161b22"
        text_fill = "#c9d1d9"
        title_color = "#58a6ff"
        key_color = "#ffa657"
        val_color = "#a5d6ff"
        add_color = "#3fb950"
        del_color = "#f85149"
        cc_color = "#616e7f"
    else:
        bg_fill = "#f6f8fa"
        text_fill = "#24292f"
        title_color = "#0969da"
        key_color = "#953800"
        val_color = "#0a3069"
        add_color = "#1a7f37"
        del_color = "#cf222e"
        cc_color = "#8c959f"

    pixel_art_rects = get_pixel_art_rects(pixel_size=9.5)

    os_val = "Windows 11, Kali Linux"
    host_val = "AI & Machine Learning"
    kernel_val = "Deep Learning, LLMs & AI Security"
    ide_val = "Neovim, VSCode"
    lang_prog_val = "Python, Go, Bash, C/C++, Java"
    lang_real_val = "English"
    hobbies_val = "Playing Video Games, Music & Rapping"
    research_val = "ML, Deep Learning & LLM Safety"

    github_val = "securitygeek15"
    focus_val = "AI / Machine Learning"
    role_val = "AI/ML Learner & Researcher"
    target_val = "ML Systems, LLMs & AI Security"

    age_dots = get_dots(stats['age_data'], 50)
    repo_dots = get_dots(stats['repo_data'], 7)
    star_dots = get_dots(stats['star_data'], 15)
    commit_dots = get_dots(stats['commit_data'], 23)
    follower_dots = get_dots(stats['follower_data'], 10)
    loc_dots = get_dots(stats['loc_data'], 4)

    svg_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="985px" height="600px" font-size="14px" viewBox="0 0 985 600">
<style>
@font-face {{
  src: local('Consolas'), local('Consolas Bold');
  font-family: 'ConsolasFallback';
  font-display: swap;
  -webkit-size-adjust: 109%;
  size-adjust: 109%;
}}
.key {{fill: {key_color}; font-weight: 500;}}
.value {{fill: {val_color};}}
.addColor {{fill: {add_color};}}
.delColor {{fill: {del_color};}}
.cc {{fill: {cc_color};}}
.title {{fill: {title_color}; font-weight: bold;}}
text, tspan {{white-space: pre;}}
</style>
<rect width="985px" height="600px" fill="{bg_fill}" rx="15"/>

<!-- Pixel Art -->
<g transform="translate(22, 110)" shape-rendering="crispEdges">
{pixel_art_rects}
</g>

<!-- Profile Specs & Live GitHub Stats -->
<text x="385" y="35" fill="{text_fill}">
<tspan x="385" y="35" class="title">securitygeek15@system</tspan> <tspan class="cc">-——————————————————————————————————————-—-</tspan>
<tspan x="385" y="60" class="cc">. </tspan><tspan class="key">OS</tspan>:<tspan class="cc">{static_dots(2, os_val)}</tspan><tspan class="value">{escape(os_val)}</tspan>
<tspan x="385" y="80" class="cc">. </tspan><tspan class="key">Uptime</tspan>:<tspan class="cc" id="age_data_dots">{age_dots}</tspan><tspan class="value" id="age_data">{stats['age_data']}</tspan>
<tspan x="385" y="100" class="cc">. </tspan><tspan class="key">Host</tspan>:<tspan class="cc">{static_dots(4, host_val)}</tspan><tspan class="value">{escape(host_val)}</tspan>
<tspan x="385" y="120" class="cc">. </tspan><tspan class="key">Kernel</tspan>:<tspan class="cc">{static_dots(6, kernel_val)}</tspan><tspan class="value">{escape(kernel_val)}</tspan>
<tspan x="385" y="140" class="cc">. </tspan><tspan class="key">IDE</tspan>:<tspan class="cc">{static_dots(3, ide_val)}</tspan><tspan class="value">{escape(ide_val)}</tspan>
<tspan x="385" y="160" class="cc">. </tspan>
<tspan x="385" y="180" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Programming</tspan>:<tspan class="cc">{static_dots(21, lang_prog_val)}</tspan><tspan class="value">{escape(lang_prog_val)}</tspan>
<tspan x="385" y="200" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Real</tspan>:<tspan class="cc">{static_dots(14, lang_real_val)}</tspan><tspan class="value">{escape(lang_real_val)}</tspan>
<tspan x="385" y="220" class="cc">. </tspan>
<tspan x="385" y="240" class="cc">. </tspan><tspan class="key">Hobbies</tspan>:<tspan class="cc">{static_dots(7, hobbies_val)}</tspan><tspan class="value">{escape(hobbies_val)}</tspan>
<tspan x="385" y="260" class="cc">. </tspan><tspan class="key">Research</tspan>:<tspan class="cc">{static_dots(8, research_val)}</tspan><tspan class="value">{escape(research_val)}</tspan>
<tspan x="385" y="280" class="cc">. </tspan>
<tspan x="385" y="305" class="title">- Contact</tspan> <tspan class="cc">-————————————————————————————————————————————-—-</tspan>
<tspan x="385" y="330" class="cc">. </tspan><tspan class="key">GitHub</tspan>:<tspan class="cc">{static_dots(6, github_val)}</tspan><tspan class="value">{escape(github_val)}</tspan>
<tspan x="385" y="350" class="cc">. </tspan><tspan class="key">Focus</tspan>:<tspan class="cc">{static_dots(5, focus_val)}</tspan><tspan class="value">{escape(focus_val)}</tspan>
<tspan x="385" y="370" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc">{static_dots(4, role_val)}</tspan><tspan class="value">{escape(role_val)}</tspan>
<tspan x="385" y="390" class="cc">. </tspan><tspan class="key">Target</tspan>:<tspan class="cc">{static_dots(6, target_val)}</tspan><tspan class="value">{escape(target_val)}</tspan>
<tspan x="385" y="415" class="cc">. </tspan>
<tspan x="385" y="440" class="title">- GitHub Stats</tspan> <tspan class="cc">-———————————————————————————————————————-—-</tspan>
<tspan x="385" y="465" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots">{repo_dots}</tspan><tspan class="value" id="repo_data">{stats['repo_data']}</tspan> {{<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">{stats['contrib_data']}</tspan>}} | <tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots">{star_dots}</tspan><tspan class="value" id="star_data">{stats['star_data']}</tspan>
<tspan x="385" y="485" class="cc">. </tspan><tspan class="key">Commits</tspan>:<tspan class="cc" id="commit_data_dots">{commit_dots}</tspan><tspan class="value" id="commit_data">{stats['commit_data']}</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots">{follower_dots}</tspan><tspan class="value" id="follower_data">{stats['follower_data']}</tspan>
<tspan x="385" y="505" class="cc">. </tspan><tspan class="key">Lines of Code on GitHub</tspan>:<tspan class="cc" id="loc_data_dots">{loc_dots}</tspan><tspan class="value" id="loc_data">{stats['loc_data']}</tspan> ( <tspan class="addColor" id="loc_add">{stats['loc_add']}</tspan><tspan class="addColor">++</tspan>, <tspan class="delColor" id="loc_del">{stats['loc_del']}</tspan><tspan class="delColor">--</tspan> )
</text>
</svg>
"""
    return svg_content

if __name__ == '__main__':
    with open('dark_mode.svg', 'w', encoding='utf-8') as f:
        f.write(build_svg(True))
    with open('light_mode.svg', 'w', encoding='utf-8') as f:
        f.write(build_svg(False))
    print("build_hud.py generated dark_mode.svg and light_mode.svg successfully!")
