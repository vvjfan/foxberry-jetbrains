"""Generate Foxberry IntelliJ theme resources from the official Islands Light UI skeleton
and the upstream Foxberry palette (v2.10.0).

The skeleton is fetched from JetBrains/intellij-community at THEME_REF, which must stay
in sync with the IDEA version in build.gradle.kts. The local copy is an offline fallback.
Scratch tool - not part of the shipped plugin.
"""
import json
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from http.client import RemoteDisconnected

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src/main/resources"

# Keep in sync with intellijIdea(...) in build.gradle.kts.
THEME_REF = "idea/2026.3.1"
THEME_URL = (
    "https://raw.githubusercontent.com/JetBrains/intellij-community/"
    f"{THEME_REF}/platform/platform-resources/src/themes/islands/ManyIslandsLight.theme.json"
)
TPL_CACHE = ROOT / ".scratch/ManyIslandsLight.theme.json"


def load_skeleton():
    try:
        request = Request(THEME_URL, headers={"User-Agent": "foxberry-jetbrains-theme-generator"})
        with urlopen(request, timeout=20) as response:
            raw = response.read()
        skeleton = json.loads(raw.decode("utf-8"))
        TPL_CACHE.parent.mkdir(parents=True, exist_ok=True)
        TPL_CACHE.write_bytes(raw)
        print(f"skeleton: fetched {THEME_REF} from JetBrains/intellij-community")
        return skeleton
    except (URLError, OSError, RemoteDisconnected, ValueError) as exc:
        if not TPL_CACHE.exists():
            raise SystemExit(
                f"cannot fetch {THEME_URL}: {exc}\n"
                f"and no offline fallback exists at {TPL_CACHE}"
            ) from exc
        print(f"skeleton: fetch failed ({exc}); using cached {TPL_CACHE}")
        return json.loads(TPL_CACHE.read_text(encoding="utf-8"))


TPL = load_skeleton()


def hx(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def rgb(t):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in t)


def blend(a, b, t):
    ca, cb = hx(a), hx(b)
    return rgb(tuple(ca[i] * (1 - t) + cb[i] * t for i in range(3)))


def scale(light, badge, bright, text, dark):
    return [
        light,
        blend(light, badge, 0.55),
        badge,
        badge,
        blend(badge, bright, 0.45),
        bright,
        bright,
        text,
        text,
        text,
        blend(text, dark, 0.35),
        blend(text, dark, 0.55),
        blend(text, dark, 0.70),
        blend(text, dark, 0.82),
        blend(text, dark, 0.90),
        dark,
    ]


GRAY = [
    "#F5F7FA", "#EFF2F6", "#E5E9F0", "#DFE3EA", "#D8DEE9", "#C9D0DC",
    "#C8CEDA", "#BCC4D1", "#AAB1BE", "#96ADC9", "#8E97A8", "#6A7488",
    "#4C566A", "#3B4252", "#2E3440", "#242A35",
]

SCALES = {
    "blue": scale("#EDF3FB", "#A7BDD4", "#658ACD", "#5374B3", "#233558"),
    "green": scale("#EFF6ED", "#AAC396", "#619756", "#4E8044", "#203B2A"),
    "red": scale("#FAEBEC", "#D5989E", "#DA656D", "#BE525A", "#56272B"),
    "yellow": scale("#F8F0E4", "#E5C4A1", "#AD8455", "#967044", "#44321D"),
    "orange": scale("#FAEFE8", "#DEAB9B", "#CC7248", "#B15E37", "#4F2C21"),
    "purple": scale("#F6EFF5", "#CAB0C6", "#B077AB", "#986393", "#3A2D5F"),
    "teal": scale("#EDF5F3", "#B6D3D2", "#489784", "#36816F", "#1E3A38"),
}

SEMANTIC = {
    "white": "#ECEFF4",
    "black": "#2E3440",
    "text-default": "#3B4252",
    "text-muted": "#6A7488",
    "text-secondary": "#4C566A",
    "text-disabled": "#8E97A8",
    "text-over-accent": "#ECEFF4",
    "text-over-accent-inverted": "#2E3440",
    "text-link": "#5374B3",
    "text-error": "#BE525A",
    "text-warning": "#967044",
    "text-success": "#4E8044",
    "editor-text": "#3B4252",

    "layer-0-bg": "#D1D6E0",
    "layer-0-bg-inline": "#D8DEE9",
    "layer-0-border": "#C9D0DC",
    "layer-0-border-inline": "#BCC4D1",
    "layer-1-bg": "#DFE3EA",
    "layer-1-bg-inline": "#E5E9F0",
    "layer-1-border": "#C8CEDA",
    "layer-1-border-inline": "#C9D0DC",
    "layer-2-bg": "#EFF2F6",
    "layer-2-bg-inline": "#E5E9F0",
    "layer-2-border": "#C8CEDA",
    "layer-2-border-inline": "#D8DDE5",

    "accent-brand-bg": "#5374B3",
    "accent-brand-border": "#5374B3",
    "accent-brand-bg-secondary": "#A7BDD4",
    "accent-brand-border-secondary": "#A7BDD4",
    "accent-error-bg": "#BE525A",
    "accent-error-border": "#DA656D",
    "accent-error-bg-secondary": "#D5989E",
    "accent-error-border-secondary": "#D5989E",
    "accent-warning-bg": "#967044",
    "accent-warning-border": "#AD8455",
    "accent-warning-bg-secondary": "#E5C4A1",
    "accent-warning-border-secondary": "#E5C4A1",
    "accent-success-bg": "#4E8044",
    "accent-success-border": "#619756",
    "accent-success-bg-secondary": "#AAC396",
    "accent-success-border-secondary": "#AAC396",
    "accent-neutral-bg": "#6A7488",
    "accent-ai-bg": "#DEC0CC",
    "accent-ai-border": "#A35E75",

    "selection-bg-active": "#C6CCD9",
    "selection-bg-active-muted": "#D8DEE9",
    "selection-bg-inactive": "#C9D0DC",
    "selection-bg-hovered": "#2E344010",
    "tab-selected-bg-active": "#A7BDD4",
    "tab-selected-bg-inactive": "#D8DEE9",
    "tab-selected-border-active": "#658ACD",
    "tab-selected-border-inactive": "#C9D0DC",
    "toolbar-selected-bg": "#A7BDD4",
    "toolbar-selected-bg-hovered": "#96ADC9",
    "toolbar-selected-bg-active": "#5374B3",
    "toolbar-run-bg": "#4E8044",
    "toolbar-run-bg-hovered": "#417338",
    "toolbar-stop-bg": "#BE525A",
    "toolbar-stop-bg-hovered": "#AE444D",
    "toggle-on-notch": "#ECEFF4",
    "toggle-off-notch": "#ECEFF4",

    "editor-bg": "#EFF2F6",
    "editor-bg-inline": "#E5E9F0",
    "editor-border": "#D8DDE5",
    "editor-border-inline": "#C8CEDA",
    "editor-border-alt": "#D8DDE5",
    "tool-window-bg": "#DFE3EA",
    "tool-window-bg-inline": "#E5E9F0",
    "tool-window-bg-alt": "#E5E9F0",
    "tool-window-border": "#C8CEDA",
    "tool-window-border-inline": "#D8DDE5",
    "main-window-bg": "#D1D6E0",
    "main-window-bg-alt": "#D8DEE9",
    "main-window-border": "#C9D0DC",
    "dialog-bg": "#DFE3EA",
    "dialog-bg-inline": "#EFF2F6",
    "dialog-border": "#C8CEDA",
    "dialog-border-inline": "#D8DDE5",
    "popup-bg": "#EFF2F6",
    "popup-bg-inline": "#E5E9F0",
    "popup-border": "#C8CEDA",
    "popup-border-inline": "#D8DDE5",
    "popup-border-windows": "#C9D0DC",
    "feedback-bg": "#EFF2F6",
    "feedback-border": "#C9D0DC",
    "feedback-bg-inline": "#DFE3EA",
    "got-it-bg": "#EFF2F6",
    "got-it-border": "#C9D0DC",

    "control-bg": "#EFF2F6",
    "control-bg-disabled": "#E5E9F0",
    "control-bg-raised": "#EFF2F6",
    "control-border": "#C9D0DC",
    "control-border-disabled": "#BCC4D1",
    "control-border-raised": "#AAB1BE",
    "control-bg-small": "#D8DEE9",
    "control-bg-small-disabled": "#EFF2F6",
    "control-border-small": "#AAB1BE",

    "core-bg-transparent-hovered": "#2E344012",
    "core-bg-transparent-pressed": "#2E344020",
    "core-border-transparent": "#2E344020",
    "editor-floating-toolbar-bg": "#D1D6E0",
    "popup-completion-match-text": "#287F92",
    "presentation-assistant-bg": "#2E3440",
    "search-match-bg": "#E8D4B8",
    "tree-indent-guide-border": "#C9D0DC",
    "icon-default-stroke": "#4C566A",
    "icon-disabled": "#AAB1BE",
    "icon-over-accent": "#ECEFF4",
    "icon-green-stroke": "#4E8044",
    "tab-file-color-mask-bg": "#EFF2F680",

    "grad-hor-left": "#E5E9F033",
    "grad-hor-right": "#E5E9F04D",
    "grad-ver-top": "#E5E9F01A",
    "grad-ver-bottom": "#E5E9F080",
    "grad-g1-amber-a1": "#E5C4A1FF",
    "grad-g1-amber-a1-transparent": "#E5C4A100",
    "grad-g1-amber-a1-secondary": "#E5C4A1",
    "grad-g1-amber-a2": "#DEAB9B",
    "grad-g1-amber-bg": "#E5C4A1",
    "grad-g2-rust-a1": "#DEAB9BFF",
    "grad-g2-rust-a1-transparent": "#DEAB9B00",
    "grad-g2-rust-a1-secondary": "#DEAB9B",
    "grad-g2-rust-a2": "#D5989E",
    "grad-g2-rust-bg": "#DEAB9B",
    "grad-g3-olive-a1": "#B6D3D2FF",
    "grad-g3-olive-a1-transparent": "#B6D3D200",
    "grad-g3-olive-a1-secondary": "#B6D3D2",
    "grad-g3-olive-a2": "#AAC396",
    "grad-g3-olive-bg": "#B6D3D2",
    "grad-g4-sky-a1": "#A7BDD4FF",
    "grad-g4-sky-a1-transparent": "#A7BDD400",
    "grad-g4-sky-a1-secondary": "#A7BDD4",
    "grad-g4-sky-a2": "#96ADC9",
    "grad-g4-sky-bg": "#A7BDD4",
    "grad-g5-cobalt-a1": "#96ADC9FF",
    "grad-g5-cobalt-a1-transparent": "#96ADC900",
    "grad-g5-cobalt-a1-secondary": "#96ADC9",
    "grad-g5-cobalt-a2": "#A7BDD4",
    "grad-g5-cobalt-bg": "#96ADC9",
    "grad-g6-plum-a1": "#DEC0CCFF",
    "grad-g6-plum-a1-transparent": "#DEC0CC00",
    "grad-g6-plum-a1-secondary": "#DEC0CC",
    "grad-g6-plum-a2": "#CAB0C6",
    "grad-g6-plum-bg": "#DEC0CC",
    "grad-g7-violet-a1": "#CAB0C6FF",
    "grad-g7-violet-a1-transparent": "#CAB0C600",
    "grad-g7-violet-a1-secondary": "#CAB0C6",
    "grad-g7-violet-a2": "#B077AB",
    "grad-g7-violet-bg": "#CAB0C6",
    "grad-g8-ocean-a1": "#B6D3D2FF",
    "grad-g8-ocean-a1-transparent": "#B6D3D200",
    "grad-g8-ocean-a1-secondary": "#B6D3D2",
    "grad-g8-ocean-a2": "#ACD3DE",
    "grad-g8-ocean-bg": "#B6D3D2",
    "grad-g9-grass-a1": "#AAC396FF",
    "grad-g9-grass-a1-transparent": "#AAC39600",
    "grad-g9-grass-a1-secondary": "#AAC396",
    "grad-g9-grass-a2": "#619756",
    "grad-g9-grass-bg": "#AAC396",
}

TRANSPARENT = {
    "transparent-white-10": "#ECEFF410",
    "transparent-white-20": "#ECEFF41A",
    "transparent-white-30": "#ECEFF429",
    "transparent-white-40": "#ECEFF43D",
    "transparent-white-50": "#ECEFF45C",
    "transparent-black-10": "#2E344008",
    "transparent-black-20": "#2E344012",
    "transparent-black-30": "#2E344020",
    "transparent-black-40": "#2E344030",
    "transparent-black-50": "#2E344045",
    "transparent": "#EFF2F600",
}

colors = dict(TPL["colors"])
for i, n in enumerate(range(160, 9, -10)):
    colors[f"gray-{n}"] = GRAY[i]
    for hue, steps in SCALES.items():
        colors[f"{hue}-{n}"] = steps[i]
colors.update(TRANSPARENT)
colors.update(SEMANTIC)

# The Islands Light skeleton carries a few legacy Profiler color names (Blue10, Gray8, ...)
# that are not defined in its own palette. Map them onto Foxberry scale keys so no
# UI property silently falls back to platform defaults.
LEGACY_COLOR_REFS = {
    "Blue10": "gray-20", "Blue5": "blue-100", "Blue9": "blue-90",
    "Gray1": "gray-10", "Gray13": "gray-140", "Gray8": "gray-80", "Gray9": "gray-90",
    "Green5": "green-100", "Green8": "green-80", "Green9": "green-90",
}


def remap_refs(node):
    if isinstance(node, dict):
        return {k: remap_refs(v) for k, v in node.items()}
    if isinstance(node, list):
        return [remap_refs(v) for v in node]
    if isinstance(node, str):
        return LEGACY_COLOR_REFS.get(node, node)
    return node


ui = remap_refs(TPL["ui"])
# IntelliJ marks "excluded" project folders with FileColor/Yellow. The Islands
# skeleton's warm cream (#FFF9EB) clashes with Foxberry's cool Nord surfaces,
# so use the cool blue-tinted gray already in the palette for that role.
ui["FileColor"]["Yellow"] = "transparent"
# IntelliJ marks "test source root" folders with FileColor/Green. The Islands
# skeleton hard-codes a vivid mint (#EDFAEF) that clashes with Foxberry's cool
# palette; use the palette's own soft green step instead.
ui["FileColor"]["Green"] = "green-160"

# Input placeholders (TextComponentEmptyText / StatusText) are drawn with
# SimpleTextAttributes.GRAYED_ATTRIBUTES -> NamedColorUtil.getInactiveTextColor()
# -> namedColor("Component.infoForeground"), which reads UIManager key
# "Component.infoForeground". Islands Light only has the wildcard "*/infoForeground",
# so this falls back to IDEA's neutral grey (#999999). Define it explicitly with
# Foxberry's muted text so placeholders read as intentional secondary text.
ui.setdefault("Component", {})["infoForeground"] = "text-muted"

# Completion (lookup) selected row. LookupCellRenderer reads these via
# namedColor; Islands Light leaves them undefined so they fall back to IDEA's
# blue-grey (#C5DCFC / #DFDFDF). The list background itself comes from the
# scheme's LOOKUP_COLOR set in render_scheme().
ui.setdefault("CompletionPopup", {}).update({
    "selectionBackground": "selection-bg-active",
    "selectionInactiveBackground": "selection-bg-inactive",
})

# Badge.graySecondaryForeground comes from Islands Light as "gray-70". For the
# hue scales -70 is the text step (#5374B3 / #4E8044 / #986393), but Foxberry's
# gray-70 is a hint color (#96ADC9), far too pale for grey badges such as
# "Productivity" / "VCS" in the Plugins view. Use gray-40 (#4C566A, dimmed text)
# to match the other badges' text weight.
ui.setdefault("Badge", {})["graySecondaryForeground"] = "gray-40"

# ---- Foxberry light checkbox / radio icons --------------------------------
# The Islands skeleton maps checkbox/radio to expUI *dark* SVGs, whose fills are
# hardcoded #2B2D30/#393B40. ColorPalette patching only rewrites the light
# default colors, so on a light theme the unselected state renders as a black
# box. Ship our own light SVGs (Foxberry palette colors, non-patchable ids).
ICON_DIR = RES / "icons"
ICON_DIR.mkdir(parents=True, exist_ok=True)

FB_BG = "#ECEFF4"          # unselected fill - Foxberry "white" (same as dropdown controls)
FB_BORDER = "#BCC4D1"      # unselected stroke (gray-90)
FB_SEL = "#5374B3"         # selected fill/stroke (blue-100)
FB_TICK = "#FFFFFF"
FB_DIS_BG = "#EFF2F6"      # gray-150
FB_DIS_BORDER = "#D8DEE9"  # gray-120
FB_DIS_TICK = "#AAB1BE"    # gray-80

SVG_OPEN = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'


def _box(fill, stroke, x=4.5, y=4.5, w=15, h=15, rx=2.5, sw=1):
    return (f'<rect id="fb-box" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def _tick(c=FB_TICK):
    return (f'<path id="fb-tick" d="M8 12.5L11 15.5L16.5 9" stroke="{c}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def _bar(c=FB_TICK):
    return f'<rect id="fb-tick" x="6.5" y="11" width="11" height="2" rx="1" fill="{c}"/>'


def _focus_rect():
    return (f'<rect id="fb-focus" x="2" y="2" width="20" height="20" rx="4.5" '
            f'stroke="{FB_SEL}" stroke-width="2"/>')


def _circle(fill, stroke, r=8, sw=1):
    return (f'<circle id="fb-box" cx="12" cy="12" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')


def _dot(c=FB_TICK):
    return ('<path id="fb-tick" fill-rule="evenodd" clip-rule="evenodd" '
            'd="M12 15C13.6569 15 15 13.6569 15 12C15 10.3431 13.6569 9 12 9'
            f'C10.3431 9 9 10.3431 9 12C9 13.6569 10.3431 15 12 15Z" fill="{c}"/>')


CHECKBOX_SVGS = {
    "checkBox": [_box(FB_BG, FB_BORDER)],
    "checkBoxDisabled": [_box(FB_DIS_BG, FB_DIS_BORDER)],
    "checkBoxFocused": [_box(FB_BG, FB_SEL, 4, 4, 16, 16, 3, 2)],
    "checkBoxSelected": [_box(FB_SEL, FB_SEL), _tick()],
    "checkBoxSelectedDisabled": [_box(FB_DIS_BG, FB_DIS_BORDER), _tick(FB_DIS_TICK)],
    "checkBoxSelectedFocused": [_box(FB_SEL, FB_SEL), _focus_rect(), _tick()],
    "checkBoxIndeterminateSelected": [_box(FB_SEL, FB_SEL), _bar()],
    "checkBoxIndeterminateSelectedDisabled": [_box(FB_DIS_BG, FB_DIS_BORDER), _bar(FB_DIS_TICK)],
    "checkBoxIndeterminateSelectedFocused": [_box(FB_SEL, FB_SEL), _focus_rect(), _bar()],
    "radio": [_circle(FB_BG, FB_BORDER)],
    "radioDisabled": [_circle(FB_DIS_BG, FB_DIS_BORDER)],
    "radioFocused": [_circle(FB_BG, FB_SEL, 8.5, 2)],
    "radioSelected": [_circle(FB_SEL, FB_SEL), _dot()],
    "radioSelectedDisabled": [_circle(FB_DIS_BG, FB_DIS_BORDER), _dot(FB_DIS_TICK)],
    "radioSelectedFocused": [
        _circle(FB_SEL, FB_SEL),
        f'<circle id="fb-focus" cx="12" cy="12" r="11" stroke="{FB_SEL}" stroke-width="2"/>',
        _dot(),
    ],
}

icons = remap_refs(TPL["icons"])
for name, parts in CHECKBOX_SVGS.items():
    (ICON_DIR / f"foxberry-{name}.svg").write_text(
        SVG_OPEN + "\n" + "\n".join(parts) + "\n</svg>\n", encoding="utf-8")
    icons[f"/com/intellij/ide/ui/laf/icons/intellij/{name}.svg"] = f"/icons/foxberry-{name}.svg"

# Keep the color palette consistent with the shipped SVGs for any other
# components that use the Checkbox.* keys.
icons["ColorPalette"].update({
    "Checkbox.Background.Default": FB_BG,
    "Checkbox.Border.Default": FB_BORDER,
    "Checkbox.Foreground.Selected": FB_TICK,
    "Checkbox.Background.Selected": FB_SEL,
    "Checkbox.Border.Selected": FB_SEL,
    "Checkbox.Focus.Wide": FB_SEL,
    "Checkbox.Foreground.Disabled": FB_DIS_TICK,
    "Checkbox.Background.Disabled": FB_DIS_BG,
    "Checkbox.Border.Disabled": FB_DIS_BORDER,
})

# Islands Light skeleton has no EditorPane/background, so Swing's JEditorPane
# (used by the quick-documentation popup) falls back to #F7F7F7. Point it at
# the Foxberry popup color so the documentation popup matches the theme.
ui.setdefault("EditorPane", {})["background"] = "popup-bg"

# Scrollbars: neither Islands Light nor expUI_light defines them, so they fall
# back to intellijlaf's neutral grey (#73737333). Use the Foxberry gray ramp.
ui.setdefault("ScrollBar", {}).update({
    "background": "gray-150",
    "thumbColor": "gray-100",
    "thumbBorderColor": "gray-110",
    "hoverThumbColor": "gray-80",
    "hoverThumbBorderColor": "gray-90",
    "trackColor": "transparent",
    "hoverTrackColor": "transparent",
})
ui.setdefault("ScrollBar", {}).setdefault("Transparent", {}).update({
    "thumbColor": "gray-100",
    "thumbBorderColor": "gray-110",
    "hoverThumbColor": "gray-80",
    "hoverThumbBorderColor": "gray-90",
    "trackColor": "transparent",
    "hoverTrackColor": "transparent",
})

# Git Log / Graph: the Islands skeleton hardcodes IntelliJ's default light
# colors (bright orange/green/purple, blue-ish highlight) that clash with
# Foxberry. Remap to role-appropriate Foxberry accents, keeping each marker
# visually distinct.
ui.setdefault("VersionControl", {}).setdefault("GitLog", {}).update({
    "headIconColor": "orange-100",
    "localBranchIconColor": "green-100",
    "remoteBranchIconColor": "purple-100",
    "tagIconColor": "teal-100",
    "otherIconColor": "text-muted",
})
vc_log = ui["VersionControl"].setdefault("Log", {})
vc_commit = vc_log.setdefault("Commit", {})
vc_commit["currentBranchBackground"] = "blue-160"
vc_commit["unmatchedForeground"] = "gray-80"
vc_commit["Reference.foreground"] = "text-secondary"
vc_commit["selectionBackground"] = "selection-bg-active"
vc_commit["selectionInactiveBackground"] = "selection-bg-inactive"
vc_commit["selectionForeground"] = "text-default"
vc_commit["selectionInactiveForeground"] = "text-default"
# Git Log's renderer paints hoveredBackground as an opaque color, so the
# translucent global hover key (#2E344010) shows up as a dark slab with
# unreadable text. Use an opaque light step from the Foxberry ramp instead.
vc_commit["hoveredBackground"] = "gray-120"
ui["VersionControl"].setdefault("FileHistory.Commit", {})["selectedBranchBackground"] = "blue-160"
ui["VersionControl"].setdefault("RefLabel", {}).update({
    "foreground": "text-secondary",
    "backgroundBase": "gray-140",
})

theme_common = {
    "dark": False,
    "author": "vvjfan (miskiewiczm/foxberry palette) - JetBrains port",
    "colors": colors,
    "ui": ui,
    "icons": icons,
}

foxberry = {"name": "Foxberry", "editorScheme": "/foxberry.xml", **theme_common}
contrast = {"name": "Foxberry Contrast", "editorScheme": "/foxberry-contrast.xml", **theme_common}

(RES / "foxberry.theme.json").write_text(json.dumps(foxberry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(RES / "foxberry-contrast.theme.json").write_text(json.dumps(contrast, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def syntax(contrast_mode):
    if contrast_mode:
        return dict(comment="#5E677B", keyword="#4667A4", type="#277362", func="#147184",
                    number="#895685", string="#417338", escape="#866035", annotation="#A25029",
                    error="#AE444D", preproc="#316B9A", foxberry="#965369",
                    text="#3B4252", strong="#2E3440")
    return dict(comment="#6A7488", keyword="#5374B3", type="#36816F", func="#287F92",
                number="#986393", string="#4E8044", escape="#967044", annotation="#B15E37",
                error="#BE525A", preproc="#3F79A8", foxberry="#A35E75",
                text="#3B4252", strong="#2E3440")


# Upstream v2.10 marks text selection in pale foxberry #D9BEC6 at 60% on the
# editor (#EFF2F6), which composites to #E2D3D9 (keeps syntax colors legible,
# 3.1:1 for the weakest token). Inactive selection is 40% -> #E6DDE3.
BG = dict(editor="#EFF2F6", gutter="#EFF2F6", line="#E5E9F0", selection="#E2D3D9",
          match="#D8DEE9", word="#CBDDD9", search="#D3E6E3", insert="#E1EFDE",
          delete="#F2DFE0", modify="#F3E3CE", warn="#E5C4A1", error="#D5989E",
          badge="#DEC0CC", caret="#A35E75", border="#3B95A9")

# Editor-scheme ColorKeys not covered by our explicit <colors> entries. The
# official expUI_lightScheme defines 54; without these the scheme inherits the
# ancient Default values (FILESTATUS_ADDED=#0A7700, INDENT_GUIDE=#E6E6E6, ...)
# that clash with Foxberry. All values below are Foxberry palette colors.
SCHEME_COLORS = {
    # VCS file-status foregrounds (project tree)
    "FILESTATUS_ADDED": "#619756",       # green-100
    "FILESTATUS_COPIED": "#619756",
    "FILESTATUS_modifiedOutside": "#425E93",  # blue-60 (deeper for tab readability)
    "FILESTATUS_MODIFIED": "#425E93",
    "FILESTATUS_NOT_CHANGED_IMMEDIATE": "#425E93",
    "FILESTATUS_NOT_CHANGED_RECURSIVE": "#425E93",
    "FILESTATUS_RENAMED": "#425E93",
    "FILESTATUS_MERGED": "#B077AB",      # purple-100
    "FILESTATUS_UNKNOWN": "#CC7248",     # orange-100
    "FILESTATUS_DELETED": "#6A7488",     # text-muted
    "FILESTATUS_IDEA_FILESTATUS_DELETED_FROM_FILE_SYSTEM": "#6A7488",
    "FILESTATUS_IDEA_FILESTATUS_IGNORED": "#967044",  # text-warning
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_CONFLICTS": "#BE525A",  # text-error
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_BOTH_CONFLICTS": "#BE525A",
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_PROPERTY_CONFLICTS": "#BE525A",
    "FILESTATUS_addedOutside": "#619756",
    "FILESTATUS_changelistConflict": "#BE525A",
    # Gutter line-change markers
    "ADDED_LINES_COLOR": "#AAC396",      # green-140
    "MODIFIED_LINES_COLOR": "#89A6D1",   # blue-120
    "DELETED_LINES_COLOR": "#AAB1BE",    # gray-80
    "IGNORED_ADDED_LINES_BORDER_COLOR": "#89AF79",    # green-120
    "IGNORED_MODIFIED_LINES_BORDER_COLOR": "#89A6D1", # blue-120
    "IGNORED_DELETED_LINES_BORDER_COLOR": "#BCC4D1",  # gray-90
    # Indent guides / separators / whitespace
    "INDENT_GUIDE": "#E5E9F0",           # gray-140
    "RIGHT_MARGIN_COLOR": "#E5E9F0",
    "METHOD_SEPARATORS_COLOR": "#DFE3EA",  # gray-130
    # Block terminal prompt separator; otherwise falls back to near-white
    # CustomFrameDecorations.separatorForeground and is barely visible.
    "BLOCK_TERMINAL_PROMPT_SEPARATOR_COLOR": "#AAB1BE",  # gray-80 (dimmed separator)
    "SELECTED_INDENT_GUIDE": "#BCC4D1",    # gray-90
    "VISUAL_INDENT_GUIDE": "#EDF3FB",      # blue-160
    "MATCHED_BRACES_INDENT_GUIDE_COLOR": "#489784",  # teal-100
    "LINE_NUMBER_ON_CARET_ROW_COLOR": "#8E97A8",     # gray-60
    "WHITESPACES_MODIFIED_LINES_COLOR": "#EED8BF",   # yellow-150
    "DIFF_SEPARATORS_BACKGROUND": "#E5E9F0",         # gray-140
    # Annotations / hints / notifications
    "ANNOTATIONS_COLOR": "#6A7488",      # text-muted
    "ERROR_HINT": "#FAEBEC",             # red-160
    "INFORMATION_HINT": "#ECEFF4",       # white
    "QUESTION_HINT": "#EDF3FB",          # blue-160
    "NOTIFICATION_BACKGROUND": "#F8F0E4",  # yellow-160
    "PROMOTION_PANE": "#EDF3FB",         # blue-160
    "RECENT_LOCATIONS_SELECTION": "#EDF3FB",  # blue-160
}


def a(name, fg=None, bg=None, font=None, eff=None, effc=None, stripe=None, base=None):
    d = {"name": name}
    if base:
        d["base"] = base
    else:
        if fg:
            d["fg"] = fg
        if bg:
            d["bg"] = bg
        if font:
            d["font"] = font
        if eff:
            d["eff"] = eff
        if effc:
            d["effc"] = effc
        if stripe:
            d["stripe"] = stripe
    return d


def attributes(p):
    K, T, F, N, S, E, AN, ER, PP, FB = (p[k] for k in
        ("keyword", "type", "func", "number", "string", "escape", "annotation", "error", "preproc", "foxberry"))
    C, TX, ST = p["comment"], p["text"], p["strong"]
    return [
        a("TEXT", fg=TX, bg=BG["editor"]),
        a("DEFAULT_KEYWORD", fg=K), a("CUSTOM_KEYWORD1_ATTRIBUTES", fg=K),
        a("CUSTOM_KEYWORD2_ATTRIBUTES", fg=FB), a("CUSTOM_KEYWORD3_ATTRIBUTES", fg=PP),
        a("CUSTOM_KEYWORD4_ATTRIBUTES", fg=ER),
        a("DEFAULT_BLOCK_COMMENT", fg=C), a("DEFAULT_LINE_COMMENT", fg=C),
        a("DEFAULT_DOC_COMMENT", fg=C), a("DEFAULT_DOC_COMMENT_TAG", fg=T, eff=1, effc=T),
        a("DEFAULT_DOC_COMMENT_TAG_VALUE", fg=TX),
        a("DEFAULT_DOC_MARKUP", fg=C, bg="#EDF5F3"),
        a("DEFAULT_CONSTANT", fg=N), a("DEFAULT_NUMBER", fg=N),
        a("CUSTOM_NUMBER_ATTRIBUTES", fg=N), a("CUSTOM_STRING_ATTRIBUTES", fg=S),
        a("DEFAULT_STRING", fg=S), a("DEFAULT_VALID_STRING_ESCAPE", fg=E),
        a("DEFAULT_INVALID_STRING_ESCAPE", fg=ER, bg=BG["error"], font=1),
        a("DEFAULT_STATIC_FIELD", fg=N, font=1), a("DEFAULT_STATIC_METHOD", fg=F, font=1),
        a("DEFAULT_INSTANCE_FIELD", fg=TX), a("DEFAULT_LOCAL_VARIABLE", fg=TX),
        a("DEFAULT_PARAMETER", fg=TX), a("DEFAULT_ATTRIBUTE", fg=T),
        a("DEFAULT_ENTITY", fg=E), a("DEFAULT_TAG", fg=K),
        a("DEFAULT_FUNCTION_CALL", fg=F), a("DEFAULT_FUNCTION_DECLARATION", fg=F),
        a("DEFAULT_CLASS_NAME", fg=T), a("DEFAULT_INTERFACE_NAME", fg=T),
        a("DEFAULT_STRUCT_NAME", fg=T), a("DEFAULT_TYPE_PARAMETER", fg=T),
        a("DEFAULT_IDENTIFIER", fg=TX),
        a("DEFAULT_LABEL", fg=TX, eff=1, effc="#8E97A8"),
        a("DEFAULT_METADATA", fg=AN),
        a("ANNOTATION_NAME_ATTRIBUTES", fg=AN), a("ANNOTATION_ATTRIBUTE_NAME_ATTRIBUTES", fg=T),
        a("CTRL_CLICKABLE", fg=F, eff=1, effc=F),
        a("HYPERLINK_ATTRIBUTES", fg=F, eff=1, effc=F),
        a("FOLLOWED_HYPERLINK_ATTRIBUTES", fg=FB, eff=1, effc=FB),
        a("MATCHED_BRACE_ATTRIBUTES", bg=BG["line"], eff=1, effc=BG["border"]),
        a("MATCHED_TAG_NAME", bg=BG["match"]),
        a("TEXT_SEARCH_RESULT_ATTRIBUTES", fg=ST, bg=BG["search"], stripe=BG["border"]),
        a("SEARCH_RESULT_ATTRIBUTES", fg=ST, bg=BG["search"], stripe=BG["border"]),
        a("IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg=BG["match"], stripe="#A7BDD4"),
        a("WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES", bg=BG["badge"], stripe="#A35E75"),
        a("WRONG_REFERENCES_ATTRIBUTES", fg=ER, eff=4, effc=ER),
        a("TODO_DEFAULT_ATTRIBUTES", fg=K, font=1, stripe="#658ACD"),
        a("WARNING_ATTRIBUTES", eff=2, effc="#967044", stripe="#AD8455"),
        a("ERROR_ATTRIBUTES", fg=ER),
        a("FOLDED_TEXT_ATTRIBUTES", fg=C, bg=BG["match"]),
        # Inline parameter name hints (e.g. "val:", "entity:"): HintRenderer
        # composites BACKGROUND at 55% alpha over the editor (#EFF2F6).
        # #D1D6E0 composites to #DFE3EA, still deeper than CARET_ROW_COLOR #E5E9F0.
        a("INLINE_PARAMETER_HINT", fg="#6A7488", bg="#D1D6E0"),
        a("INLINE_PARAMETER_HINT_HIGHLIGHTED", fg="#5374B3", bg="#C9D0DC"),
        a("INLINE_PARAMETER_HINT_CURRENT", fg="#5374B3", bg="#A7BDD4"),
        a("IMPLICIT_ANONYMOUS_CLASS_PARAMETER_ATTRIBUTES", fg=N),
        a("INSTANCE_FIELD_ATTRIBUTES", fg=TX), a("STATIC_FIELD_ATTRIBUTES", fg=N, font=1),
        a("STATIC_FINAL_FIELD_ATTRIBUTES", fg=N, font=1), a("STATIC_METHOD_ATTRIBUTES", fg=F, font=1),
        a("TYPE_PARAMETER_NAME_ATTRIBUTES", fg=T),
        a("TEMPLATE_VARIABLE_ATTRIBUTES", fg=FB, font=1),
        a("DIFF_MODIFIED", bg=BG["modify"], stripe="#AD8455"),
        a("DIFF_INSERTED", bg=BG["insert"], stripe="#619756"),
        a("DIFF_DELETED", bg=BG["delete"], stripe="#DA656D"),
        # Remaining diff states: IDEA defaults use warm pink / vivid blue / flat
        # grey that clash with Foxberry. Map to palette semantic steps.
        a("DIFF_CONFLICT", bg="#E6BDC1", stripe="#DA656D"),        # red-150 / red-100
        a("DIFF_UNKNOWN", bg="#E5E9F0", stripe="#D8DEE9"),         # gray-140 / gray-120
        a("DIFF_DELETED_FROM_FS", bg="#F2DFE0", stripe="#D5989E"), # red-160 / red-140
        a("DIFF_ABSENT", bg="#EFF2F6", stripe="#D8DEE9"),          # gray-150 / gray-120
        a("CONSOLE_NORMAL_OUTPUT", fg=TX), a("CONSOLE_ERROR_OUTPUT", fg=ER),
        a("CONSOLE_SYSTEM_OUTPUT", fg=C), a("CONSOLE_USER_INPUT", fg=K),
        a("CONSOLE_RANGE_TO_EXECUTE", bg=BG["match"]),
        # ANSI console palette used by build tools (Maven/Gradle run logs:
        # INFO=blue, BUILD SUCCESS=green, WARNING=yellow). IDEA defaults are
        # vivid primaries (#063FDB / #067D17 / #B28C00) that clash with
        # Foxberry; map each to the palette's role color while keeping the
        # ANSI hue semantics and enough contrast on the light console bg.
        a("CONSOLE_BLACK_OUTPUT", fg="#3B4252"),
        a("CONSOLE_RED_OUTPUT", fg="#DA656D"),
        a("CONSOLE_GREEN_OUTPUT", fg="#619756"),
        a("CONSOLE_YELLOW_OUTPUT", fg="#AD8455"),
        a("CONSOLE_BLUE_OUTPUT", fg="#5374B3"),
        a("CONSOLE_MAGENTA_OUTPUT", fg="#B077AB"),
        a("CONSOLE_CYAN_OUTPUT", fg="#489784"),
        a("CONSOLE_GRAY_OUTPUT", fg="#8E97A8"),
        a("CONSOLE_DARKGRAY_OUTPUT", fg="#6A7488"),
        a("CONSOLE_WHITE_OUTPUT", fg="#BCC4D1"),
        a("CONSOLE_RED_BRIGHT_OUTPUT", fg="#BE525A"),
        a("CONSOLE_GREEN_BRIGHT_OUTPUT", fg="#4E8044"),
        a("CONSOLE_YELLOW_BRIGHT_OUTPUT", fg="#967044"),
        a("CONSOLE_BLUE_BRIGHT_OUTPUT", fg="#3B5C99"),
        a("CONSOLE_MAGENTA_BRIGHT_OUTPUT", fg="#925296"),
        a("CONSOLE_CYAN_BRIGHT_OUTPUT", fg="#3A7D70"),
        a("GHERKIN_PYSTRING", fg=S), a("GHERKIN_REGEXP_PARAMETER", fg=N),
        a("GO_BUILTIN_CONSTANT", fg=K), a("GO_BUILTIN_FUNCTION_CALL", fg=K),
        a("GO_BUILTIN_TYPE_REFERENCE", fg=K), a("GO_BUILTIN_VARIABLE", fg=K),
        a("GO_EXPORTED_FUNCTION", fg=F), a("GO_EXPORTED_FUNCTION_CALL", fg=F),
        a("GO_LOCAL_CONSTANT", fg=N), a("GO_LOCAL_FUNCTION", fg=F),
        a("GO_LOCAL_FUNCTION_CALL", fg=F), a("GO_METHOD_RECEIVER", fg=T),
        a("GO_PACKAGE", fg=E), a("GO_PACKAGE_EXPORTED_CONSTANT", fg=N),
        a("GO_PACKAGE_LOCAL_CONSTANT", fg=N), a("GO_TYPE_REFERENCE", fg=T),
        a("GO_COMMENT_REFERENCE", fg=C), a("GO_SHADOWING_VARIABLE", fg=FB),
        a("GROOVY_KEYWORD", fg=K),
        a("JS.GLOBAL_VARIABLE", fg=N), a("JS.LOCAL_VARIABLE", fg=TX), a("JS.REGEXP", fg=E),
        a("List/map to object conversion", fg=TX),
        a("PROPERTIES.KEY", fg=F), a("SASS_MIXIN", fg=F),
        a("XPATH.FUNCTION", fg=F), a("XPATH.XPATH_NAME", fg=K), a("XPATH.KEYWORD", fg=K),
        a("YAML_ANCHOR", fg=FB), a("YAML_KEY", fg=T),
        a("PY.KEYWORD", fg=K, font=1), a("PY.STRING", fg=S), a("PY.NUMBER", fg=N),
        a("PY.COMMENT", fg=C), a("PY.DECORATOR", fg=AN), a("PY.FUNCTION_NAME", fg=F),
        a("PY.CLASS_NAME", fg=T), a("PY.PARAMETER", fg=TX),
        a("PY.SELF_PARAMETER", fg=K), a("PY.INSTANCE_FIELD", fg=E),
        a("XML.ATTRIBUTE_NAME", fg=T), a("XML.ATTRIBUTE_VALUE", fg=S),
        a("XML.TAG_NAME", fg=K), a("XML.COMMENT", fg=C),
        a("HTML.ATTRIBUTE_NAME", fg=T), a("HTML.TAG_NAME", fg=K),
        a("MARKDOWN.HEADING", fg=ER, font=1), a("MARKDOWN.BOLD", fg=TX, font=1),
        a("MARKDOWN.ITALIC", fg=TX, font=2), a("MARKDOWN.LINK", fg=F, eff=1),
        a("MARKDOWN.INLINE_CODE", fg=T), a("MARKDOWN.QUOTE", fg=C),
    ]


def render_scheme(name, contrast_mode):
    p = syntax(contrast_mode)
    lines = [
        f'<scheme name="{name}" version="142" parent_scheme="Default">',
        "  <metaInfo>",
        f'    <property name="created">2026-12-07T00:00:00</property>',
        '    <property name="ide">idea</property>',
        '    <property name="ideVersion">2026.3</property>',
        f'    <property name="modified">2026-12-07T00:00:00</property>',
        f'    <property name="originalScheme">{name}</property>',
        "  </metaInfo>",
        "  <colors>",
        f'    <option name="BACKGROUND" value="{BG["editor"][1:]}" />',
        f'    <option name="FOREGROUND" value="{p["text"][1:]}" />',
        f'    <option name="CARET" value="{BG["caret"][1:]}" />',
        f'    <option name="CARET_ROW_COLOR" value="{BG["line"][1:]}" />',
        f'    <option name="SELECTION_BACKGROUND" value="{BG["selection"][1:]}" />',
        '    <option name="SELECTION_BACKGROUND_INACTIVE" value="E6DDE3" />',
        # Leave SELECTION_FOREGROUND empty so token syntax colors show through
        # the selection background (matches IDEA's expUI_light / Light schemes).
        '    <option name="SELECTION_FOREGROUND" value="" />',
        # Code-completion (lookup) popup background + advertiser bar. IDEA default
        # LOOKUP_COLOR=f7f7f7 overrides the UI theme's CompletionPopup/background.
        '    <option name="LOOKUP_COLOR" value="EFF2F6" />',
        '    <option name="LINE_NUMBERS_COLOR" value="AAB1BE" />',
        f'    <option name="GUTTER_BACKGROUND" value="{BG["gutter"][1:]}" />',
        '    <option name="TEARLINE_COLOR" value="C9D0DC" />',
        '    <option name="FOLDED_TEXT_BORDER_COLOR" value="BCC4D1" />',
        # Separator wave between changed hunks; IDEA default d0d0d0 flat grey.
        '    <option name="DIFF_SEPARATOR_WAVE" value="D8DEE9" />',
        '    <option name="CONSOLE_BACKGROUND_KEY" value="E5E9F0" />',
        # Quick-documentation popup reads EditorColors.DOCUMENTATION_COLOR, not
        # the UI theme's EditorPane background; default is #F7F7F7.
        '    <option name="DOCUMENTATION_COLOR" value="EFF2F6" />',
        "    <!-- Foxberry ColorKeys for VCS status / line markers / guides / hints -->",
        *[f'    <option name="{k}" value="{v[1:]}" />' for k, v in SCHEME_COLORS.items()],
        "    <!-- Git blame annotation backgrounds: Foxberry -160 tints, no yellow -->",
        '    <option name="VCS_ANNOTATIONS_COLOR_1" value="EFF6ED" />',
        '    <option name="VCS_ANNOTATIONS_COLOR_2" value="EDF3FB" />',
        '    <option name="VCS_ANNOTATIONS_COLOR_3" value="EDF5F3" />',
        '    <option name="VCS_ANNOTATIONS_COLOR_4" value="F6EFF5" />',
        '    <option name="VCS_ANNOTATIONS_COLOR_5" value="FAEBEC" />',
        "  </colors>",
        "  <attributes>",
    ]
    for at in attributes(p):
        n = at["name"]
        if "base" in at:
            lines.append(f'    <option name="{n}" baseAttributes="{at["base"]}" />')
            continue
        lines.append(f'    <option name="{n}">')
        lines.append("      <value>")
        for key, src in (("FOREGROUND", "fg"), ("BACKGROUND", "bg"), ("FONT_TYPE", "font"),
                         ("EFFECT_TYPE", "eff"), ("EFFECT_COLOR", "effc"), ("ERROR_STRIPE_COLOR", "stripe")):
            if src in at:
                lines.append(f'        <option name="{key}" value="{at[src][1:] if src in ("fg","bg","effc","stripe") else at[src]}" />')
        lines.append("      </value>")
        lines.append("    </option>")
    lines += ["  </attributes>", "</scheme>", ""]
    return "\n".join(lines)


(RES / "foxberry.xml").write_text(render_scheme("Foxberry", False), encoding="utf-8")
(RES / "foxberry-contrast.xml").write_text(render_scheme("Foxberry Contrast", True), encoding="utf-8")

print("generated theme files")
for name in ("foxberry.theme.json", "foxberry-contrast.theme.json", "foxberry.xml", "foxberry-contrast.xml"):
    p = RES / name
    print(f"  {p.name}: {p.stat().st_size} bytes")
