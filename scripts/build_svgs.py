import argparse
import base64
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

STATS = {
    "repos": "17",
    "commits": "122",
}


def fetch_github_stats(username: str) -> None:
    """Fetch live repo and contribution counts from GitHub API when available."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            repositories(ownerAffiliations: OWNER) { totalCount }
            contributionsCollection {
              contributionCalendar { totalContributions }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "dev-lalit-verma-profile-bot",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))["data"]["user"]
                STATS["repos"] = str(data["repositories"]["totalCount"])
                STATS["commits"] = str(data["contributionsCollection"]["contributionCalendar"]["totalContributions"])
                print(f"Fetched GraphQL stats: repos={STATS['repos']}, commits={STATS['commits']}")
                return
        except Exception as e:
            print(f"GraphQL stats fallback ({e})")

    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}",
            headers={"User-Agent": "dev-lalit-verma-profile-bot"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            user = json.loads(resp.read().decode("utf-8"))
            pub = int(user.get("public_repos", 0))
            if pub > int(STATS["repos"]):
                STATS["repos"] = str(pub)
            print(f"Fetched REST stats: repos={STATS['repos']}, commits={STATS['commits']}")
    except Exception as e:
        print(f"REST stats fallback ({e})")


def b64_file(filename: str) -> str:
    path = os.path.join(ASSETS, filename)
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


DISPLAY_FONT_B64 = b64_file("display-bold.woff2")
SANS_FONT_B64 = b64_file("sans-reg.woff2")
MONO_FONT_B64 = b64_file("mono.woff2")

HERO_IMG_B64 = b64_file("hero-char.jpg")
HERO_BODY_B64 = b64_file("hero-body.png")
HERO_HAND_B64 = b64_file("hero-hand.png")
ID_IMG_B64 = b64_file("id-portrait.jpg")
CONNECT_IMG_B64 = b64_file("connect-char.jpg")

with open(os.path.join(ASSETS, "simple-icons.json"), "r", encoding="utf-8") as f:
    ICONS = json.load(f)

THEMES = {
    "dark": {
        "bg": "#0d0e16",
        "panel": "#111422",
        "panel_top": "#171b2e",
        "card": "#131626",
        "card_alt": "#161b2e",
        "inner": "#0d0f1a",
        "track": "#1e293b",
        "text_main": "#f8fafc",
        "text_body": "#e2e8f0",
        "text_sub": "#cbd5e1",
        "text_muted": "#94a3b8",
        "text_dim": "#64748b",
        "pill_bg": "#131826",
        "pill_text": "#a5f3fc",
        "border_subtle": "#ffffff",
        "border_op": "0.08",
        "dots_color": "#94a3b8",
        "dots_op": "0.12",
        "glow_op": "0.14",
        "badge_bg": "#121628",
        "lanyard": "#181c2e",
        "chip_text": "#e2e8f0",
        "accent_cyan": "#22d3ee",
        "accent_violet": "#a78bfa",
        "accent_pink": "#f472b6",
        "tile_cyan": "#0e2230",
        "tile_violet": "#1e1936",
        "tile_pink": "#2e1628",
        "hobby1_bg": "#102533",
        "hobby2_bg": "#1f1736",
        "hobby3_bg": "#2d1527",
        "is_light": False,
    },
    "light": {
        "bg": "#f8fafc",
        "panel": "#ffffff",
        "panel_top": "#eef2f7",
        "card": "#ffffff",
        "card_alt": "#f1f5f9",
        "inner": "#f8fafc",
        "track": "#e2e8f0",
        "text_main": "#0f172a",
        "text_body": "#1e293b",
        "text_sub": "#334155",
        "text_muted": "#475569",
        "text_dim": "#64748b",
        "pill_bg": "#ecfeff",
        "pill_text": "#0e7490",
        "border_subtle": "#0f172a",
        "border_op": "0.09",
        "dots_color": "#64748b",
        "dots_op": "0.10",
        "glow_op": "0.10",
        "badge_bg": "#ffffff",
        "lanyard": "#1e293b",
        "chip_text": "#0f172a",
        "accent_cyan": "#0891b2",
        "accent_violet": "#7c3aed",
        "accent_pink": "#db2777",
        "tile_cyan": "#ecfeff",
        "tile_violet": "#f5f3ff",
        "tile_pink": "#fdf2f8",
        "hobby1_bg": "#ecfeff",
        "hobby2_bg": "#f5f3ff",
        "hobby3_bg": "#fdf2f8",
        "is_light": True,
    },
}


def shared_fonts_css() -> str:
    return f"""
@font-face {{
  font-family: 'Space Grotesk';
  font-style: normal;
  font-weight: 700;
  src: url('data:font/woff2;base64,{DISPLAY_FONT_B64}') format('woff2');
}}
@font-face {{
  font-family: 'Inter';
  font-style: normal;
  font-weight: 400 600;
  src: url('data:font/woff2;base64,{SANS_FONT_B64}') format('woff2');
}}
@font-face {{
  font-family: 'JetBrains Mono';
  font-style: normal;
  font-weight: 400 600;
  src: url('data:font/woff2;base64,{MONO_FONT_B64}') format('woff2');
}}
"""


def card_shell_defs(ns: str, w: int, h: int, t: dict) -> str:
    return f"""
  <defs>
    <linearGradient id="{ns}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent_cyan']}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{t['accent_violet']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['accent_pink']}" stop-opacity="0.55"/>
    </linearGradient>
    <linearGradient id="{ns}-aurora" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_cyan']}"/>
      <stop offset="50%" stop-color="{t['accent_violet']}"/>
      <stop offset="100%" stop-color="{t['accent_pink']}"/>
    </linearGradient>
    <radialGradient id="{ns}-glow-cyan" cx="15%" cy="15%" r="55%">
      <stop offset="0%" stop-color="{t['accent_cyan']}" stop-opacity="{t['glow_op']}"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{ns}-glow-violet" cx="88%" cy="85%" r="55%">
      <stop offset="0%" stop-color="{t['accent_violet']}" stop-opacity="{t['glow_op']}"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="{ns}-dots" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{t['dots_color']}" fill-opacity="{t['dots_op']}"/>
    </pattern>
    <clipPath id="{ns}-card-clip">
      <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16"/>
    </clipPath>
  </defs>
"""


def card_shell_bg(ns: str, w: int, h: int, t: dict) -> str:
    return f"""
  <g clip-path="url(#{ns}-card-clip)">
    <rect width="{w}" height="{h}" fill="{t['bg']}"/>
    <rect width="{w}" height="{h}" fill="url(#{ns}-glow-cyan)"/>
    <rect width="{w}" height="{h}" fill="url(#{ns}-glow-violet)"/>
    <rect width="{w}" height="{h}" fill="url(#{ns}-dots)"/>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="none" stroke="url(#{ns}-border)" stroke-width="1.2"/>
"""


def icon_svg(slug: str, x: float, y: float, size: float, color: str) -> str:
    d = ICONS.get(slug, "")
    scale = size / 24.0
    return f'<g transform="translate({x},{y}) scale({scale:.4f})"><path d="{d}" fill="{color}"/></g>'


def build_hero(theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    w, h = 880, 340
    ns = f"hero-{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Lalit Verma Hero Banner">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-sans {{ font-family: 'Inter', sans-serif; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
    @keyframes {ns}-fadeUp {{
      from {{ opacity: 0; transform: translateY(10px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes {ns}-pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.4; transform: scale(0.8); }}
    }}
    @keyframes {ns}-float {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-3px); }}
    }}
    @keyframes {ns}-wave {{
      0%, 100% {{ transform: rotate(-7deg); }}
      50% {{ transform: rotate(7deg); }}
    }}
    .{ns}-hand {{
      transform-origin: 795px 218px;
      animation: {ns}-wave 1.5s ease-in-out infinite;
    }}
    @keyframes {ns}-role1 {{
      0%, 28% {{ opacity: 1; transform: translateY(0); }}
      33%, 95% {{ opacity: 0; transform: translateY(-6px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes {ns}-role2 {{
      0%, 30% {{ opacity: 0; transform: translateY(6px); }}
      35%, 61% {{ opacity: 1; transform: translateY(0); }}
      66%, 100% {{ opacity: 0; transform: translateY(-6px); }}
    }}
    @keyframes {ns}-role3 {{
      0%, 63% {{ opacity: 0; transform: translateY(6px); }}
      68%, 95% {{ opacity: 1; transform: translateY(0); }}
      100% {{ opacity: 0; transform: translateY(-6px); }}
    }}
    @keyframes {ns}-scan {{
      0% {{ transform: translateY(0px); opacity: 0; }}
      15% {{ opacity: 0.5; }}
      85% {{ opacity: 0.5; }}
      100% {{ transform: translateY(250px); opacity: 0; }}
    }}
    .{ns}-e1 {{ animation: {ns}-fadeUp 0.6s ease-out 0.05s both; }}
    .{ns}-e2 {{ animation: {ns}-fadeUp 0.6s ease-out 0.15s both; }}
    .{ns}-e3 {{ animation: {ns}-fadeUp 0.7s ease-out 0.25s both; }}
    .{ns}-e4 {{ animation: {ns}-fadeUp 0.7s ease-out 0.35s both; }}
    .{ns}-e5 {{ animation: {ns}-fadeUp 0.7s ease-out 0.45s both; }}
    .{ns}-dot {{ transform-origin: center; transform-box: fill-box; animation: {ns}-pulse 1.8s ease-in-out infinite; }}
    .{ns}-char {{ animation: {ns}-float 2.8s ease-in-out infinite; }}
    .{ns}-r1 {{ animation: {ns}-role1 9s ease-in-out infinite; }}
    .{ns}-r2 {{ animation: {ns}-role2 9s ease-in-out infinite; }}
    .{ns}-r3 {{ animation: {ns}-role3 9s ease-in-out infinite; }}
    .{ns}-scanline {{ animation: {ns}-scan 4s linear infinite; }}
  </style>
  {card_shell_defs(ns, w, h, t)}
  <defs>
    <radialGradient id="{ns}-vignette" cx="50%" cy="48%" r="52%">
      <stop offset="55%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="88%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="{ns}-img-mask">
      <rect x="556" y="34" width="290" height="270" fill="url(#{ns}-vignette)"/>
    </mask>
    <clipPath id="{ns}-cam-clip">
      <rect x="556" y="34" width="290" height="270" rx="12"/>
    </clipPath>
    <linearGradient id="{ns}-name-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_cyan']}">
        <animate attributeName="stop-color" values="{t['accent_cyan']};{t['accent_violet']};{t['accent_pink']};{t['accent_cyan']}" dur="6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="{t['accent_violet']}">
        <animate attributeName="stop-color" values="{t['accent_violet']};{t['accent_pink']};{t['accent_cyan']};{t['accent_violet']}" dur="6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="{t['accent_pink']}">
        <animate attributeName="stop-color" values="{t['accent_pink']};{t['accent_cyan']};{t['accent_violet']};{t['accent_pink']}" dur="6s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
  </defs>
  {card_shell_bg(ns, w, h, t)}

  <!-- Left Content -->
  <g class="{ns}-e1">
    <rect x="36" y="34" width="154" height="26" rx="13" fill="{t['pill_bg']}" stroke="{t['accent_cyan']}" stroke-opacity="0.4"/>
    <circle cx="51" cy="47" r="4" fill="#10b981" class="{ns}-dot"/>
    <text x="63" y="51" fill="{t['pill_text']}" font-size="11.5" class="{ns}-mono">open to collabs</text>
  </g>

  <g class="{ns}-e2">
    <text x="36" y="92" fill="{t['text_muted']}" font-size="15" class="{ns}-mono">Hi there, I'm</text>
  </g>

  <g class="{ns}-e3">
    <text x="36" y="144" fill="url(#{ns}-name-grad)" font-size="48" letter-spacing="-1" class="{ns}-title">Lalit Verma</text>
  </g>

  <!-- Cycling Role Lines -->
  <g class="{ns}-e4">
    <rect x="36" y="164" width="3" height="22" rx="1.5" fill="{t['accent_cyan']}"/>
    <text x="48" y="180" fill="{t['text_body']}" font-size="16" font-weight="600" class="{ns}-sans {ns}-r1">Full-Stack .NET &amp; Angular / React Developer</text>
    <text x="48" y="180" fill="{t['text_body']}" font-size="16" font-weight="600" class="{ns}-sans {ns}-r2">Cloud-Native Azure &amp; Microservices Builder</text>
    <text x="48" y="180" fill="{t['text_body']}" font-size="16" font-weight="600" class="{ns}-sans {ns}-r3">Python &amp; AI/ML Integration Enthusiast</text>
  </g>

  <g class="{ns}-e4">
    <text x="36" y="216" fill="{t['text_muted']}" font-size="13.5" class="{ns}-sans">Combining .NET + Frontend + Python + AI to build smart, scalable apps.</text>
  </g>

  <!-- Meta Row -->
  <g transform="translate(36, 250)">
    <g class="{ns}-e5">
      <rect x="0" y="0" width="152" height="32" rx="8" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
      <path d="M18 9a4.5 4.5 0 0 0-4.5 4.5c0 3.3 4.5 8 4.5 8s4.5-4.7 4.5-8A4.5 4.5 0 0 0 18 9zm0 6a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3z" fill="{t['accent_cyan']}"/>
      <text x="30" y="20" fill="{t['text_sub']}" font-size="11.5" class="{ns}-mono">Jaipur, India</text>

      <rect x="162" y="0" width="164" height="32" rx="8" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
      <circle cx="178" cy="16" r="5.5" fill="none" stroke="{t['accent_violet']}" stroke-width="1.3"/>
      <ellipse cx="178" cy="16" rx="2.5" ry="5.5" fill="none" stroke="{t['accent_violet']}" stroke-width="1.1"/>
      <line x1="172.5" y1="16" x2="183.5" y2="16" stroke="{t['accent_violet']}" stroke-width="1.1"/>
      <text x="190" y="20" fill="{t['text_sub']}" font-size="11.5" class="{ns}-mono">devlalitverma.com</text>

      <rect x="336" y="0" width="156" height="32" rx="8" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
      <polygon points="352,10 353.8,13.8 358,14.4 355,17.3 355.7,21.5 352,19.5 348.3,21.5 349,17.3 346,14.4 350.2,13.8" fill="{t['accent_pink']}"/>
      <text x="364" y="20" fill="{t['text_sub']}" font-size="11.5" class="{ns}-mono">{STATS['repos']} Repos · {STATS['commits']}/yr</text>
    </g>
  </g>

  <!-- Right Side: Camera Viewfinder (stays dark studio screen) -->
  <g>
    <rect x="554" y="32" width="294" height="274" rx="14" fill="#090a11" stroke="{t['border_subtle']}" stroke-opacity="0.12"/>
    <g clip-path="url(#{ns}-cam-clip)" mask="url(#{ns}-img-mask)">
      <g class="{ns}-char">
        <rect x="562" y="34" width="278" height="278" fill="#0d1018"/>
        <g class="{ns}-hand">
          <image href="data:image/png;base64,{HERO_HAND_B64}" x="562" y="34" width="278" height="278" preserveAspectRatio="xMidYMid slice"/>
        </g>
        <image href="data:image/png;base64,{HERO_BODY_B64}" x="562" y="34" width="278" height="278" preserveAspectRatio="xMidYMid slice"/>
      </g>
      <rect x="556" y="34" width="290" height="2" fill="#22d3ee" fill-opacity="0.35" class="{ns}-scanline"/>
    </g>

    <path d="M566 56 L566 44 L578 44" fill="none" stroke="#22d3ee" stroke-width="2" stroke-linecap="round"/>
    <path d="M824 44 L836 44 L836 56" fill="none" stroke="#22d3ee" stroke-width="2" stroke-linecap="round"/>
    <path d="M566 282 L566 294 L578 294" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linecap="round"/>
    <path d="M824 294 L836 294 L836 282" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linecap="round"/>

    <circle cx="580" cy="60" r="4" fill="#f43f5e">
      <animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/>
    </circle>
    <text x="590" y="64" fill="#f8fafc" font-size="10.5" font-weight="600" class="{ns}-mono">REC</text>
    <text x="734" y="64" fill="#94a3b8" font-size="10" class="{ns}-mono">lalit_wave.cam</text>

    <rect x="580" y="282" width="242" height="3" rx="1.5" fill="#1e293b"/>
    <rect x="580" y="282" width="0" height="3" rx="1.5" fill="url(#{ns}-aurora)">
      <animate attributeName="width" values="0;242;242;0" keyTimes="0;0.65;0.92;1" dur="4s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
"""


def build_about_life(theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    w, h = 880, 330
    ns = f"about-{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="What I Build and Hobbies">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-sans {{ font-family: 'Inter', sans-serif; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
    @keyframes {ns}-blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes {ns}-slide1 {{
      0%, 28% {{ opacity: 1; transform: translateX(0); }}
      33%, 95% {{ opacity: 0; transform: translateX(-14px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes {ns}-slide2 {{
      0%, 30% {{ opacity: 0; transform: translateX(14px); }}
      35%, 61% {{ opacity: 1; transform: translateX(0); }}
      66%, 100% {{ opacity: 0; transform: translateX(-14px); }}
    }}
    @keyframes {ns}-slide3 {{
      0%, 63% {{ opacity: 0; transform: translateX(14px); }}
      68%, 95% {{ opacity: 1; transform: translateX(0); }}
      100% {{ opacity: 0; transform: translateX(-14px); }}
    }}
    .{ns}-cur {{ animation: {ns}-blink 1s step-end infinite; }}
    .{ns}-s1 {{ animation: {ns}-slide1 12s ease-in-out infinite; }}
    .{ns}-s2 {{ animation: {ns}-slide2 12s ease-in-out infinite; }}
    .{ns}-s3 {{ animation: {ns}-slide3 12s ease-in-out infinite; }}
  </style>
  {card_shell_defs(ns, w, h, t)}
  {card_shell_bg(ns, w, h, t)}

  <!-- Left Panel: What I Build -->
  <g transform="translate(20, 20)">
    <rect width="410" height="290" rx="12" fill="{t['panel']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
    <rect width="410" height="32" rx="12" fill="{t['panel_top']}"/>
    <rect y="20" width="410" height="12" fill="{t['panel_top']}"/>
    <circle cx="18" cy="16" r="4.5" fill="#f43f5e"/>
    <circle cx="33" cy="16" r="4.5" fill="#fbbf24"/>
    <circle cx="48" cy="16" r="4.5" fill="#34d399"/>
    <rect x="68" y="7" width="260" height="18" rx="5" fill="{t['bg']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
    <text x="78" y="19" fill="{t['text_muted']}" font-size="10" class="{ns}-mono">https://devlalitverma.com/build</text>
    <rect x="266" y="10" width="5" height="11" fill="{t['accent_cyan']}" class="{ns}-cur"/>

    <text x="20" y="60" fill="{t['text_main']}" font-size="18" class="{ns}-title">What I Build</text>
    <text x="348" y="59" fill="{t['accent_cyan']}" font-size="10.5" class="{ns}-mono">LIVE</text>

    <g transform="translate(20, 78)">
      <rect width="370" height="58" rx="10" fill="{t['card_alt']}" stroke="{t['accent_cyan']}" stroke-opacity="0.25"/>
      <rect x="12" y="11" width="36" height="36" rx="8" fill="{t['tile_cyan']}" stroke="{t['accent_cyan']}" stroke-opacity="0.4"/>
      <path d="M23 24l-5 5 5 5M37 24l5 5-5 5M32 22l-4 14" fill="none" stroke="{t['accent_cyan']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="60" y="26" fill="{t['text_main']}" font-size="13.5" font-weight="600" class="{ns}-sans">Full-Stack .NET &amp; Web Apps</text>
      <text x="60" y="44" fill="{t['text_muted']}" font-size="11" class="{ns}-mono">ASP.NET Core · Minimal APIs · Angular &amp; React</text>
    </g>

    <g transform="translate(20, 148)">
      <rect width="370" height="58" rx="10" fill="{t['card_alt']}" stroke="{t['accent_violet']}" stroke-opacity="0.25"/>
      <rect x="12" y="11" width="36" height="36" rx="8" fill="{t['tile_violet']}" stroke="{t['accent_violet']}" stroke-opacity="0.4"/>
      <path d="M22 33h16a4 4 0 0 0 .6-7.9A5.5 5.5 0 0 0 28 23a5 5 0 0 0-5 4.2A3.5 3.5 0 0 0 22 33z" fill="none" stroke="{t['accent_violet']}" stroke-width="1.8" stroke-linejoin="round"/>
      <text x="60" y="26" fill="{t['text_main']}" font-size="13.5" font-weight="600" class="{ns}-sans">Cloud &amp; Microservices</text>
      <text x="60" y="44" fill="{t['text_muted']}" font-size="11" class="{ns}-mono">Azure · Docker · RabbitMQ · SQL &amp; Redis</text>
    </g>

    <g transform="translate(20, 218)">
      <rect width="370" height="58" rx="10" fill="{t['card_alt']}" stroke="{t['accent_pink']}" stroke-opacity="0.25"/>
      <rect x="12" y="11" width="36" height="36" rx="8" fill="{t['tile_pink']}" stroke="{t['accent_pink']}" stroke-opacity="0.4"/>
      <path d="M30 19l2.2 5.8L38 27l-5.8 2.2L30 35l-2.2-5.8L22 27l5.8-2.2z" fill="none" stroke="{t['accent_pink']}" stroke-width="1.8" stroke-linejoin="round"/>
      <text x="60" y="26" fill="{t['text_main']}" font-size="13.5" font-weight="600" class="{ns}-sans">AI-Powered Integrations</text>
      <text x="60" y="44" fill="{t['text_muted']}" font-size="11" class="{ns}-mono">Python · TensorFlow · MLflow · Smart APIs</text>
    </g>
  </g>

  <!-- Right Panel: Hobbies Carousel & Daily Rings -->
  <g transform="translate(450, 20)">
    <rect width="410" height="290" rx="12" fill="{t['panel']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>

    <g transform="translate(20, 18)">
      <rect x="0" y="0" width="118" height="3.5" rx="2" fill="{t['track']}"/>
      <rect x="0" y="0" width="0" height="3.5" rx="2" fill="{t['accent_cyan']}">
        <animate attributeName="width" values="0;118;118;0" keyTimes="0;0.33;0.99;1" dur="12s" repeatCount="indefinite"/>
      </rect>
      <rect x="126" y="0" width="118" height="3.5" rx="2" fill="{t['track']}"/>
      <rect x="126" y="0" width="0" height="3.5" rx="2" fill="{t['accent_violet']}">
        <animate attributeName="width" values="0;0;118;118;0" keyTimes="0;0.33;0.66;0.99;1" dur="12s" repeatCount="indefinite"/>
      </rect>
      <rect x="252" y="0" width="118" height="3.5" rx="2" fill="{t['track']}"/>
      <rect x="252" y="0" width="0" height="3.5" rx="2" fill="{t['accent_pink']}">
        <animate attributeName="width" values="0;0;118;0" keyTimes="0;0.66;0.99;1" dur="12s" repeatCount="indefinite"/>
      </rect>
    </g>

    <text x="20" y="48" fill="{t['text_main']}" font-size="18" class="{ns}-title">Life Beyond Commits</text>
    <text x="315" y="47" fill="{t['text_muted']}" font-size="10.5" class="{ns}-mono">3 STORIES</text>

    <g transform="translate(20, 64)">
      <rect width="370" height="122" rx="10" fill="{t['inner']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>

      <g class="{ns}-s1">
        <rect x="16" y="20" width="82" height="82" rx="14" fill="{t['hobby1_bg']}" stroke="{t['accent_cyan']}" stroke-opacity="0.45"/>
        <path d="M40 50l-10 11 10 11M74 50l10 11-10 11M62 44l-10 34" fill="none" stroke="{t['accent_cyan']}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="116" y="46" fill="{t['accent_cyan']}" font-size="11" class="{ns}-mono">01 / HOBBY</text>
        <text x="116" y="70" fill="{t['text_main']}" font-size="16" class="{ns}-title">Coding &amp; AI Experiments</text>
        <text x="116" y="92" fill="{t['text_muted']}" font-size="12" class="{ns}-sans">Building .NET + Python AI prototypes</text>
      </g>

      <g class="{ns}-s2">
        <rect x="16" y="20" width="82" height="82" rx="14" fill="{t['hobby2_bg']}" stroke="{t['accent_violet']}" stroke-opacity="0.45"/>
        <path d="M36 52h42a10 10 0 0 1 9 14l-3 10a5 5 0 0 1-8 2l-7-7H45l-7 7a5 5 0 0 1-8-2l-3-10a10 10 0 0 1 9-14z" fill="none" stroke="{t['accent_violet']}" stroke-width="2.2" stroke-linejoin="round"/>
        <line x1="44" y1="57" x2="44" y2="65" stroke="{t['accent_violet']}" stroke-width="2" stroke-linecap="round"/>
        <line x1="40" y1="61" x2="48" y2="61" stroke="{t['accent_violet']}" stroke-width="2" stroke-linecap="round"/>
        <circle cx="71" cy="59" r="2" fill="{t['accent_pink']}"/>
        <circle cx="76" cy="63" r="2" fill="{t['accent_cyan']}"/>
        <text x="116" y="46" fill="{t['accent_violet']}" font-size="11" class="{ns}-mono">02 / HOBBY</text>
        <text x="116" y="70" fill="{t['text_main']}" font-size="16" class="{ns}-title">PC &amp; Strategy Gaming</text>
        <text x="116" y="92" fill="{t['text_muted']}" font-size="12" class="{ns}-sans">Competitive matches &amp; open worlds</text>
      </g>

      <g class="{ns}-s3">
        <rect x="16" y="20" width="82" height="82" rx="14" fill="{t['hobby3_bg']}" stroke="{t['accent_pink']}" stroke-opacity="0.45"/>
        <line x1="34" y1="61" x2="80" y2="61" stroke="{t['accent_pink']}" stroke-width="3" stroke-linecap="round"/>
        <rect x="38" y="48" width="7" height="26" rx="2" fill="{t['accent_pink']}"/>
        <rect x="69" y="48" width="7" height="26" rx="2" fill="{t['accent_pink']}"/>
        <rect x="31" y="53" width="5" height="16" rx="1.5" fill="{t['accent_pink']}" fill-opacity="0.7"/>
        <rect x="78" y="53" width="5" height="16" rx="1.5" fill="{t['accent_pink']}" fill-opacity="0.7"/>
        <text x="116" y="46" fill="{t['accent_pink']}" font-size="11" class="{ns}-mono">03 / HOBBY</text>
        <text x="116" y="70" fill="{t['text_main']}" font-size="16" class="{ns}-title">Fitness &amp; Gym</text>
        <text x="116" y="92" fill="{t['text_muted']}" font-size="12" class="{ns}-sans">Strength training &amp; daily discipline</text>
      </g>
    </g>

    <g transform="translate(20, 200)">
      <text x="0" y="14" fill="{t['text_muted']}" font-size="10.5" class="{ns}-mono">DAILY RINGS</text>

      <g transform="translate(46, 52)">
        <circle r="24" fill="none" stroke="{t['track']}" stroke-width="5"/>
        <circle r="24" fill="none" stroke="{t['accent_cyan']}" stroke-width="5" stroke-linecap="round" stroke-dasharray="150.8" stroke-dashoffset="22" transform="rotate(-90)">
          <animate attributeName="stroke-dashoffset" values="150.8;22;22;150.8" keyTimes="0;0.45;0.9;1" dur="5s" repeatCount="indefinite"/>
        </circle>
        <text x="0" y="4" text-anchor="middle" fill="{t['text_body']}" font-size="10" class="{ns}-mono">CODE</text>
      </g>

      <g transform="translate(185, 52)">
        <circle r="24" fill="none" stroke="{t['track']}" stroke-width="5"/>
        <circle r="24" fill="none" stroke="{t['accent_violet']}" stroke-width="5" stroke-linecap="round" stroke-dasharray="150.8" stroke-dashoffset="35" transform="rotate(-90)">
          <animate attributeName="stroke-dashoffset" values="150.8;35;35;150.8" keyTimes="0;0.5;0.9;1" dur="5s" repeatCount="indefinite"/>
        </circle>
        <text x="0" y="4" text-anchor="middle" fill="{t['text_body']}" font-size="10" class="{ns}-mono">GAME</text>
      </g>

      <g transform="translate(324, 52)">
        <circle r="24" fill="none" stroke="{t['track']}" stroke-width="5"/>
        <circle r="24" fill="none" stroke="{t['accent_pink']}" stroke-width="5" stroke-linecap="round" stroke-dasharray="150.8" stroke-dashoffset="28" transform="rotate(-90)">
          <animate attributeName="stroke-dashoffset" values="150.8;28;28;150.8" keyTimes="0;0.55;0.9;1" dur="5s" repeatCount="indefinite"/>
        </circle>
        <text x="0" y="4" text-anchor="middle" fill="{t['text_body']}" font-size="10" class="{ns}-mono">GYM</text>
      </g>
    </g>
  </g>
</svg>
"""


def build_stack(theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    w, h = 880, 514
    ns = f"stack-{theme_name}"

    groups = [
        ("BACKEND, CLOUD &amp; LOGGING", 436, 48, [
            ("C#", "csharp", "#7c3aed" if t["is_light"] else "#a78bfa"),
            (".NET Core", "dotnet", "#7c3aed" if t["is_light"] else "#a78bfa"),
            ("Azure", "azure", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("RabbitMQ", "rabbitmq", "#ea580c" if t["is_light"] else "#fb923c"),
            ("JWT", "jwt", "#e11d48" if t["is_light"] else "#f43f5e"),
            ("Seq", "dotnet", "#0891b2" if t["is_light"] else "#22d3ee"),
            ("Docker", "docker", "#0284c7" if t["is_light"] else "#38bdf8"),
        ]),
        ("FRONTEND &amp; UI", 436, 138, [
            ("Angular", "angular", "#e11d48" if t["is_light"] else "#f43f5e"),
            ("React", "react", "#0891b2" if t["is_light"] else "#22d3ee"),
            ("TypeScript", "typescript", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("JavaScript", "javascript", "#ca8a04" if t["is_light"] else "#facc15"),
            ("CSS3", "css3", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("Redux", "redux", "#7c3aed" if t["is_light"] else "#a78bfa"),
            ("RxJS", "rxjs", "#db2777" if t["is_light"] else "#f472b6"),
            ("Router", "reactrouter", "#e11d48" if t["is_light"] else "#f43f5e"),
            ("Radix UI", "radixui", "#475569" if t["is_light"] else "#cbd5e1"),
            ("jQuery", "jquery", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("NPM", "npm", "#dc2626" if t["is_light"] else "#f87171"),
        ]),
        ("DATA &amp; BI", 436, 260, [
            ("SQL Server", "sqlserver", "#dc2626" if t["is_light"] else "#f87171"),
            ("PostgreSQL", "postgresql", "#2563eb" if t["is_light"] else "#60a5fa"),
            ("MySQL", "mysql", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("MongoDB", "mongodb", "#059669" if t["is_light"] else "#34d399"),
            ("Redis", "redis", "#e11d48" if t["is_light"] else "#f43f5e"),
            ("Power BI", "powerbi", "#d97706" if t["is_light"] else "#fbbf24"),
        ]),
        ("AI / ML &amp; DATA SCIENCE", 436, 348, [
            ("Python", "python", "#d97706" if t["is_light"] else "#fbbf24"),
            ("TensorFlow", "tensorflow", "#ea580c" if t["is_light"] else "#fb923c"),
            ("NumPy", "numpy", "#0284c7" if t["is_light"] else "#38bdf8"),
            ("Pandas", "pandas", "#7c3aed" if t["is_light"] else "#a78bfa"),
            ("SciPy", "scipy", "#2563eb" if t["is_light"] else "#60a5fa"),
            ("MLflow", "mlflow", "#0891b2" if t["is_light"] else "#22d3ee"),
        ]),
        ("DEVOPS &amp; PLATFORMS", 436, 434, [
            ("Git", "git", "#ea580c" if t["is_light"] else "#f97316"),
            ("GitHub", "github", "#0f172a" if t["is_light"] else "#e2e8f0"),
            ("Bitbucket", "bitbucket", "#2563eb" if t["is_light"] else "#60a5fa"),
            ("Actions", "githubactions", "#2563eb" if t["is_light"] else "#60a5fa"),
            ("Jira", "jira", "#2563eb" if t["is_light"] else "#60a5fa"),
            ("ArchLinux", "archlinux", "#0284c7" if t["is_light"] else "#38bdf8"),
        ]),
    ]

    chips_svg = []
    idx = 0
    max_x = 862
    for cat, gx, gy, items in groups:
        chips_svg.append(f'<text x="{gx}" y="{gy}" fill="{t["text_muted"]}" font-size="10" class="{ns}-mono">{cat}</text>')
        cx = gx
        cy = gy + 8
        for label, slug, color in items:
            cw = max(56, int(len(label) * 7.2) + 28)
            if cx + cw > max_x:
                cx = gx
                cy += 32
            delay = (idx * 0.22) % 5.0
            chips_svg.append(f"""
            <g transform="translate({cx},{cy})">
              <rect width="{cw}" height="26" rx="7" fill="{t['card']}" stroke="{color}" stroke-opacity="0.35" stroke-width="1.1">
                <animate attributeName="stroke-opacity" values="0.28;0.95;0.28" begin="{delay:.2f}s" dur="4.5s" repeatCount="indefinite"/>
              </rect>
              {icon_svg(slug, 7, 6, 14, color)}
              <text x="25" y="17" fill="{t['chip_text']}" font-size="10.5" class="{ns}-sans">{label}</text>
            </g>""")
            cx += cw + 5
            idx += 1

    orbiters = [
        (f"{ns}-orb1", "11s", "0s", "dotnet", "#7c3aed" if t["is_light"] else "#a78bfa", False),
        (f"{ns}-orb1", "11s", "-5.5s", "azure", "#0284c7" if t["is_light"] else "#38bdf8", False),
        (f"{ns}-orb2", "13s", "-2s", "angular", "#e11d48" if t["is_light"] else "#f43f5e", False),
        (f"{ns}-orb2", "13s", "-8.5s", "python", "#d97706" if t["is_light"] else "#fbbf24", False),
        (f"{ns}-orb3", "15s", "0s", "react", "#0891b2" if t["is_light"] else "#22d3ee", True),
        (f"{ns}-orb3", "15s", "-7.5s", "typescript", "#0284c7" if t["is_light"] else "#38bdf8", False),
    ]

    orbiters_svg = []
    for orb_id, dur, begin, slug, color, has_moons in orbiters:
        moons = ""
        if has_moons:
            moons = f"""
            <circle r="24" fill="none" stroke="{t['accent_cyan']}" stroke-opacity="0.3" stroke-dasharray="2 3"/>
            <g>
              <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="3.6s" repeatCount="indefinite"/>
              <g transform="translate(24,0)">
                <circle r="9" fill="{t['bg']}" stroke="{t['accent_violet']}" stroke-width="1"/>
                {icon_svg("redux", -5.5, -5.5, 11, t['accent_violet'])}
              </g>
              <g transform="translate(-24,0)">
                <circle r="9" fill="{t['bg']}" stroke="{t['accent_pink']}" stroke-width="1"/>
                {icon_svg("rxjs", -5.5, -5.5, 11, t['accent_pink'])}
              </g>
            </g>"""
        orbiters_svg.append(f"""
        <g>
          <animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite">
            <mpath href="#{orb_id}"/>
          </animateMotion>
          {moons}
          <circle r="15" fill="{t['card']}" stroke="{color}" stroke-width="1.3"/>
          {icon_svg(slug, -8.5, -8.5, 17, color)}
        </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Tech Stack Orbit and Chip Grid">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-sans {{ font-family: 'Inter', sans-serif; font-weight: 600; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
  </style>
  {card_shell_defs(ns, w, h, t)}
  <defs>
    <radialGradient id="{ns}-core-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['accent_cyan']}" stop-opacity="0.35"/>
      <stop offset="60%" stop-color="{t['accent_violet']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <path id="{ns}-orb1" d="M 60,255 A 155,58 -24 1,0 370,255 A 155,58 -24 1,0 60,255 Z"/>
    <path id="{ns}-orb2" d="M 60,255 A 155,58 24 1,0 370,255 A 155,58 24 1,0 60,255 Z"/>
    <path id="{ns}-orb3" d="M 43,255 A 172,70 0 1,0 387,255 A 172,70 0 1,0 43,255 Z"/>
  </defs>
  {card_shell_bg(ns, w, h, t)}

  <text x="28" y="38" fill="{t['text_main']}" font-size="18" class="{ns}-title">Tech Orbit &amp; Arsenal</text>
  <text x="230" y="37" fill="{t['accent_cyan']}" font-size="11" class="{ns}-mono">36+ TOOLS</text>

  <use href="#{ns}-orb1" fill="none" stroke="{t['accent_cyan']}" stroke-opacity="0.26" stroke-width="1.2"/>
  <use href="#{ns}-orb2" fill="none" stroke="{t['accent_violet']}" stroke-opacity="0.26" stroke-width="1.2"/>
  <use href="#{ns}-orb3" fill="none" stroke="{t['accent_pink']}" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="4 4"/>

  <circle cx="215" cy="255" r="64" fill="url(#{ns}-core-glow)"/>
  <circle cx="215" cy="255" r="28" fill="{t['card']}" stroke="url(#{ns}-aurora)" stroke-width="2"/>
  <text x="215" y="261" text-anchor="middle" fill="{t['text_main']}" font-size="16" class="{ns}-title">LV</text>

  {"".join(orbiters_svg)}

  <line x1="418" y1="30" x2="418" y2="470" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>

  {"".join(chips_svg)}
</svg>
"""


def build_id_dashboard(theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    w, h = 880, 360
    ns = f"id-{theme_name}"
    bars = [
        ("night-mode-builder-main", 180, "TypeScript"),
        ("Portfoliotest", 145, "Portfolio"),
        ("dev-lalit-verma", 160, "Profile"),
        ("Private .NET &amp; Azure", 215, "14 Repos"),
    ]
    bars_svg = []
    for i, (name, bw, val) in enumerate(bars):
        by = 178 + i * 34
        bars_svg.append(f"""
        <g transform="translate(340, {by})">
          <text x="0" y="13" fill="{t['text_sub']}" font-size="11" class="{ns}-mono">{name}</text>
          <rect x="165" y="2" width="225" height="14" rx="4" fill="{t['track']}"/>
          <rect x="165" y="2" width="{bw}" height="14" rx="4" fill="url(#{ns}-aurora)" fill-opacity="0.9" class="{ns}-bar"/>
          <text x="398" y="13" fill="{t['accent_cyan']}" font-size="10.5" class="{ns}-mono">{val}</text>
        </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="ID Badge and Developer Dashboard">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-sans {{ font-family: 'Inter', sans-serif; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
    @keyframes {ns}-swing {{
      0%, 100% {{ transform: rotate(-4.5deg); }}
      50% {{ transform: rotate(4.5deg); }}
    }}
    @keyframes {ns}-foil {{
      0% {{ transform: translateX(-220px) skewX(-20deg); }}
      50%, 100% {{ transform: translateX(260px) skewX(-20deg); }}
    }}
    @keyframes {ns}-grow {{
      0%, 100% {{ opacity: 0.88; transform: scaleX(1); }}
      50% {{ opacity: 1; transform: scaleX(0.97); }}
    }}
    .{ns}-bar {{
      transform-box: fill-box;
      transform-origin: left center;
      animation: {ns}-grow 3.5s ease-in-out infinite;
    }}
    .{ns}-pendulum {{
      transform-origin: 155px 0px;
      animation: {ns}-swing 4s ease-in-out infinite;
    }}
    .{ns}-sweep {{
      animation: {ns}-foil 5s ease-in-out infinite;
    }}
  </style>
  {card_shell_defs(ns, w, h, t)}
  <defs>
    <clipPath id="{ns}-badge-clip">
      <rect x="46" y="64" width="218" height="274" rx="14"/>
    </clipPath>
    <clipPath id="{ns}-avatar-clip">
      <rect x="103" y="92" width="104" height="104" rx="12"/>
    </clipPath>
    <linearGradient id="{ns}-holo" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['accent_cyan']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  {card_shell_bg(ns, w, h, t)}

  <g class="{ns}-pendulum">
    <rect x="139" y="-10" width="32" height="62" fill="{t['lanyard']}" stroke="{t['accent_cyan']}" stroke-opacity="0.35"/>
    <text x="155" y="28" text-anchor="middle" fill="#a5f3fc" font-size="7.5" letter-spacing="1.2" class="{ns}-mono">LALIT</text>
    <rect x="145" y="48" width="20" height="18" rx="4" fill="#94a3b8"/>
    <circle cx="155" cy="57" r="3.5" fill="{t['bg']}"/>

    <g clip-path="url(#{ns}-badge-clip)">
      <rect x="46" y="64" width="218" height="274" rx="14" fill="{t['badge_bg']}"/>
      <rect x="46" y="64" width="218" height="274" rx="14" fill="url(#{ns}-glow-cyan)"/>
      <rect x="46" y="64" width="80" height="274" fill="url(#{ns}-holo)" class="{ns}-sweep"/>

      <rect x="64" y="84" width="24" height="18" rx="3" fill="#eab308" fill-opacity="0.9"/>
      <line x1="64" y1="93" x2="88" y2="93" stroke="{t['bg']}" stroke-width="0.9"/>
      <line x1="76" y1="84" x2="76" y2="102" stroke="{t['bg']}" stroke-width="0.9"/>

      <rect x="101" y="90" width="108" height="108" rx="13" fill="none" stroke="url(#{ns}-aurora)" stroke-width="2"/>
      <g clip-path="url(#{ns}-avatar-clip)">
        <image href="data:image/jpeg;base64,{ID_IMG_B64}" x="103" y="92" width="104" height="104" preserveAspectRatio="xMidYMid slice"/>
      </g>

      <text x="155" y="222" text-anchor="middle" fill="{t['text_main']}" font-size="18" class="{ns}-title">Lalit Verma</text>
      <text x="155" y="240" text-anchor="middle" fill="{t['accent_cyan']}" font-size="10.5" class="{ns}-mono">@dev-lalit-verma</text>

      <rect x="78" y="252" width="154" height="22" rx="6" fill="{t['card_alt']}" stroke="{t['accent_violet']}" stroke-opacity="0.4"/>
      <text x="155" y="267" text-anchor="middle" fill="{t['text_body']}" font-size="10" class="{ns}-mono">FULL-STACK DEVELOPER</text>

      <g transform="translate(74, 290)" fill="{t['text_sub']}" fill-opacity="0.65">
        <rect x="0" width="3" height="22"/><rect x="6" width="1.5" height="22"/>
        <rect x="10" width="4" height="22"/><rect x="17" width="2" height="22"/>
        <rect x="22" width="1.5" height="22"/><rect x="27" width="3.5" height="22"/>
        <rect x="34" width="2" height="22"/><rect x="39" width="4" height="22"/>
        <rect x="46" width="1.5" height="22"/><rect x="51" width="3" height="22"/>
        <rect x="57" width="2" height="22"/><rect x="63" width="4" height="22"/>
        <rect x="70" width="1.5" height="22"/><rect x="75" width="3" height="22"/>
        <rect x="82" width="2.5" height="22"/><rect x="88" width="1.5" height="22"/>
        <rect x="93" width="3.5" height="22"/><rect x="100" width="2" height="22"/>
        <rect x="106" width="4" height="22"/><rect x="113" width="1.5" height="22"/>
        <rect x="118" width="3" height="22"/><rect x="125" width="2" height="22"/>
        <rect x="131" width="3.5" height="22"/><rect x="138" width="1.5" height="22"/>
        <rect x="144" width="3" height="22"/><rect x="150" width="2" height="22"/>
        <rect x="156" width="4" height="22"/>
      </g>
      <text x="155" y="326" text-anchor="middle" fill="{t['text_dim']}" font-size="8.5" class="{ns}-mono">ID · LV-2026-JPR-IN</text>
    </g>
    <rect x="46" y="64" width="218" height="274" rx="14" fill="none" stroke="url(#{ns}-border)" stroke-width="1.4"/>
  </g>

  <text x="340" y="42" fill="{t['text_main']}" font-size="18" class="{ns}-title">Developer Telemetry</text>
  <text x="772" y="41" fill="#10b981" font-size="10.5" class="{ns}-mono">● ONLINE</text>

  <g transform="translate(340, 58)">
    <rect x="0" width="120" height="72" rx="10" fill="{t['card']}" stroke="{t['accent_cyan']}" stroke-opacity="0.3"/>
    <text x="14" y="24" fill="{t['text_muted']}" font-size="10" class="{ns}-mono">REPOSITORIES</text>
    <text x="14" y="54" fill="{t['accent_cyan']}" font-size="26" class="{ns}-title">{STATS['repos']}</text>

    <rect x="132" width="120" height="72" rx="10" fill="{t['card']}" stroke="{t['accent_violet']}" stroke-opacity="0.3"/>
    <text x="146" y="24" fill="{t['text_muted']}" font-size="10" class="{ns}-mono">COMMITS / YR</text>
    <text x="146" y="54" fill="{t['accent_violet']}" font-size="26" class="{ns}-title">{STATS['commits']}</text>

    <rect x="264" width="120" height="72" rx="10" fill="{t['card']}" stroke="{t['accent_pink']}" stroke-opacity="0.3"/>
    <text x="278" y="24" fill="{t['text_muted']}" font-size="10" class="{ns}-mono">TECH STACK</text>
    <text x="278" y="54" fill="{t['accent_pink']}" font-size="26" class="{ns}-title">36+</text>

    <rect x="396" width="120" height="72" rx="10" fill="{t['card']}" stroke="#10b981" stroke-opacity="0.3"/>
    <text x="410" y="24" fill="{t['text_muted']}" font-size="10" class="{ns}-mono">FOCUS</text>
    <text x="410" y="52" fill="#10b981" font-size="20" class="{ns}-title">.NET+AI</text>
  </g>

  <text x="340" y="160" fill="{t['text_muted']}" font-size="10.5" class="{ns}-mono">WORKSPACE &amp; REPO ACTIVITY</text>
  {"".join(bars_svg)}

  <g transform="translate(340, 314)">
    <rect width="516" height="30" rx="8" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
    <circle cx="16" cy="15" r="4" fill="{t['accent_cyan']}">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="28" y="19" fill="{t['text_muted']}" font-size="10.5" class="{ns}-mono">NOW:</text>
    <text x="64" y="19" fill="{t['text_body']}" font-size="11.5" class="{ns}-sans">Building ASP.NET Core + Angular/React apps &amp; Python AI features on Azure</text>
  </g>
</svg>
"""


def build_connect(theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    w, h = 880, 230
    ns = f"conn-{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Connect with Lalit Verma">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-sans {{ font-family: 'Inter', sans-serif; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
  </style>
  {card_shell_defs(ns, w, h, t)}
  <defs>
    <radialGradient id="{ns}-vignette" cx="50%" cy="50%" r="52%">
      <stop offset="65%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="95%" stop-color="#ffffff" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="{ns}-img-mask">
      <rect x="20" y="16" width="330" height="198" fill="url(#{ns}-vignette)"/>
    </mask>
    <clipPath id="{ns}-img-clip">
      <rect x="20" y="16" width="330" height="198" rx="12"/>
    </clipPath>
  </defs>
  {card_shell_bg(ns, w, h, t)}

  <rect x="20" y="16" width="330" height="198" rx="12" fill="#0d0e16" stroke="{t['border_subtle']}" stroke-opacity="0.1"/>
  <g clip-path="url(#{ns}-img-clip)" mask="url(#{ns}-img-mask)">
    <image href="data:image/jpeg;base64,{CONNECT_IMG_B64}" x="20" y="12" width="330" height="206" preserveAspectRatio="xMidYMid slice"/>
  </g>

  <rect x="380" y="34" width="144" height="24" rx="12" fill="{t['pill_bg']}" stroke="{t['accent_cyan']}" stroke-opacity="0.4"/>
  <circle cx="395" cy="46" r="3.5" fill="#10b981"/>
  <text x="406" y="50" fill="{t['pill_text']}" font-size="10.5" class="{ns}-mono">OPEN TO WORK</text>

  <text x="380" y="94" fill="{t['text_main']}" font-size="26" class="{ns}-title">Let's build something scalable</text>
  <text x="380" y="124" fill="{t['text_muted']}" font-size="13.5" class="{ns}-sans">Open to .NET, Angular/React, Azure Cloud &amp; Python AI collaborations.</text>
  <text x="380" y="152" fill="{t['text_sub']}" font-size="12" class="{ns}-mono">Click any card below to connect directly ↓</text>

  <rect x="380" y="172" width="466" height="34" rx="9" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-opacity="{t['border_op']}"/>
  <text x="396" y="193" fill="{t['accent_cyan']}" font-size="11.5" class="{ns}-mono">📍 Jaipur, India  ·  🌐 devlalitverma.com  ·  ✉️ lkyvrma@gmail.com</text>
</svg>
"""


def build_link_button(btn_id: str, title: str, sub: str, slug: str, color_dark: str, color_light: str, theme_name: str = "dark") -> str:
    t = THEMES[theme_name]
    color = color_light if t["is_light"] else color_dark
    w, h = 280, 68
    ns = f"btn-{btn_id}-{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{title}">
  <style>
    {shared_fonts_css()}
    .{ns}-title {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; }}
    .{ns}-mono {{ font-family: 'JetBrains Mono', monospace; }}
  </style>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t['card']}" stroke="{color}" stroke-opacity="0.4" stroke-width="1.2"/>
  <rect x="14" y="15" width="38" height="38" rx="9" fill="{t['inner']}" stroke="{color}" stroke-opacity="0.4"/>
  {icon_svg(slug, 24, 25, 18, color)}
  <text x="64" y="31" fill="{t['text_main']}" font-size="14" class="{ns}-title">{title}</text>
  <text x="64" y="49" fill="{t['text_muted']}" font-size="10.5" class="{ns}-mono">{sub}</text>
  <text x="{w-26}" y="39" fill="{color}" font-size="15" class="{ns}-mono">
    →
    <animateTransform attributeName="transform" type="translate" values="0,0;4,0;0,0" dur="1.8s" repeatCount="indefinite"/>
  </text>
</svg>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-github", action="store_true", help="Fetch live stats from GitHub API")
    parser.add_argument("--username", default=os.environ.get("GH_USERNAME", "dev-lalit-verma"))
    args = parser.parse_args()

    if args.fetch_github:
        fetch_github_stats(args.username)

    builders = {
        "hero": build_hero,
        "about-life": build_about_life,
        "stack": build_stack,
        "id-dashboard": build_id_dashboard,
        "connect": build_connect,
    }
    for base_name, fn in builders.items():
        for theme in ("dark", "light"):
            suffix = "" if theme == "dark" else "-light"
            filename = f"{base_name}{suffix}.svg"
            content = fn(theme)
            out_path = os.path.join(ROOT, filename)
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Wrote {filename}: {len(content) // 1024} KB")

    buttons = [
        ("linkedin", "LinkedIn", "in/dev-lalit-verma", "linkedin", "#38bdf8", "#0284c7"),
        ("github", "GitHub", "@dev-lalit-verma", "github", "#e2e8f0", "#0f172a"),
        ("email", "Email", "lkyvrma@gmail.com", "gmail", "#f472b6", "#db2777"),
        ("instagram", "Instagram", "@lkybhati", "instagram", "#a78bfa", "#7c3aed"),
        ("coffee", "Buy Me a Coffee", "buymeacoffee.com/lalitverma", "buymeacoffee", "#facc15", "#d97706"),
    ]
    for bid, title, sub, slug, c_dark, c_light in buttons:
        for theme in ("dark", "light"):
            suffix = "" if theme == "dark" else "-light"
            filename = f"btn-{bid}{suffix}.svg"
            content = build_link_button(bid, title, sub, slug, c_dark, c_light, theme)
            with open(os.path.join(ROOT, filename), "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Wrote {filename}: {len(content) // 1024} KB")


if __name__ == "__main__":
    main()
