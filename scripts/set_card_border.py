"""Set the border colour of the stats card and the streak card, in both themes. Standard library only. Safe to rerun.

Usage: python3 scripts/set_card_border.py <light hex> <dark hex>, e.g. 686764 aeaaa6

It changes the stats card options in the workflow, the streak card URLs in README.md, and the committed
stats SVGs, so the profile shows the new border before the next scheduled run regenerates them.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github/workflows/update-posts.yml"
README = ROOT / "README.md"
# each theme's card background, which tells the light and dark copies apart in the workflow and README
BACKGROUND = {"light": "fffefa", "dark": "1c1c1f"}


def parse_hex(value):
    value = value.lower().removeprefix("#")
    if not re.fullmatch(r"[0-9a-f]{6}", value):
        sys.exit(f"{value!r} is not a 6-digit hex colour")
    return value


def replace_once(pattern, repl, text, where):
    text, count = re.subn(pattern, repl, text)
    if count != 1:
        sys.exit(f"expected one match in {where}, found {count}; has the card setup changed?")
    return text


def set_borders(edge):
    workflow = WORKFLOW.read_text(encoding="utf-8")
    readme = README.read_text(encoding="utf-8")
    svgs = {}
    for theme, bg in BACKGROUND.items():
        workflow = re.sub(rf"hide_border=true&(bg_color={bg}&)", r"\1", workflow)
        workflow = replace_once(rf"(bg_color={bg}&.*?)(?:&border_color=[0-9a-f]{{6}})?(&border_radius=0)",
                                rf"\g<1>&border_color={edge[theme]}\g<2>", workflow, f"{WORKFLOW.name} ({theme})")
        readme = replace_once(rf"(streak-stats\.demolab\.com/\?user=justmaocom)(?:&hide_border=true)?(&background={bg})(.*?)"
                              rf"(?:&border=[0-9a-f]{{6}})?(&border_radius=0)",
                              rf"\g<1>\g<2>\g<3>&border={edge[theme]}\g<4>", readme, f"{README.name} ({theme})")

        svg_path = ROOT / f"assets/stats-{theme}.svg"
        svg = svg_path.read_text(encoding="utf-8")
        # the card background rect is the one 439 wide (card_width=440)
        svg = replace_once(r'stroke="#[0-9a-f]{6}"(\s+width="439")', rf'stroke="#{edge[theme]}"\g<1>', svg, svg_path.name)
        svgs[svg_path] = replace_once(r'stroke-opacity="[01]"', 'stroke-opacity="1"', svg, svg_path.name)
    # write only after every replacement matched, so a failed run changes nothing
    for svg_path, svg in svgs.items():
        svg_path.write_text(svg, encoding="utf-8")
    WORKFLOW.write_text(workflow, encoding="utf-8")
    README.write_text(readme, encoding="utf-8")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    edge = {"light": parse_hex(sys.argv[1]), "dark": parse_hex(sys.argv[2])}
    set_borders(edge)
    print(f"borders set: light #{edge['light']}, dark #{edge['dark']}")


if __name__ == "__main__":
    main()
