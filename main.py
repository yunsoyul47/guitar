import streamlit as st
import streamlit.components.v1 as components
import sqlite3
import pandas as pd
import numpy as np
import io
import wave
import random
import time
from datetime import datetime, timedelta

# ==============================================================================
# 1. 페이지 설정 및 부티크 매거진 테마 CSS
# ==============================================================================
st.set_page_config(
    page_title="GUITAR LAB | Boutique Acoustic & Chord Archive",
    page_icon="🎸",
    layout="wide",
    initial_sidebar_state="expanded"
)

BOUTIQUE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Playfair+Display:ital,wght@0,700;0,800;1,600&display=swap');
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

:root {
    --bg-cream: #FBF8F3;
    --bg-sand: #F3ECE1;
    --card-surface: rgba(255, 253, 249, 0.92);
    --espresso: #231710;
    --walnut: #4A3326;
    --muted-taupe: #7A6354;
    --copper-orange: #C85A17;
    --amber-gold: #D49A3A;
    --border-hairline: #E2D6C5;
    --shadow-soft: 0 10px 30px -10px rgba(35, 23, 16, 0.08);
}

/* 전체 배경: 미세한 종이 질감 효과 */
.stApp {
    background-color: var(--bg-cream);
    background-image: radial-gradient(rgba(198, 178, 153, 0.16) 1px, transparent 0);
    background-size: 22px 22px;
    color: var(--espresso);
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
}

h1, h2, h3, .editorial-serif {
    font-family: 'Playfair Display', 'Cormorant Garamond', 'Pretendard', serif !important;
    color: var(--espresso) !important;
    letter-spacing: -0.02em;
}

/* 사이드바: 아날로그 스튜디오 패널 느낌 */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F4ECE0 0%, #ECE1D1 100%);
    border-right: 1px solid var(--border-hairline);
}

/* 매거진 커버 히어로 배너 */
.editorial-hero {
    background: linear-gradient(135deg, #231710 0%, #3A2519 60%, #4E3221 100%);
    color: #FBF8F3;
    border-radius: 20px;
    padding: 36px 42px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 18px 40px -15px rgba(35, 23, 16, 0.35);
    border: 1px solid #5C3D2B;
    position: relative;
    overflow: hidden;
}

.editorial-kicker {
    color: var(--amber-gold);
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.editorial-headline {
    font-family: 'Playfair Display', serif;
    font-size: 3.1rem;
    font-weight: 800;
    color: #FFFDF9 !important;
    line-height: 1.05;
    margin: 0;
}

.editorial-sub {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.35rem;
    font-style: italic;
    color: #E6D5C1;
    margin-top: 6px;
}

.editorial-desc {
    color: #CBB8A3;
    font-size: 0.92rem;
    margin-top: 14px;
    max-width: 520px;
    line-height: 1.6;
}

/* 부티크 카드 */
.boutique-card {
    background: var(--card-surface);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border-hairline);
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-soft);
    transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.boutique-card:hover {
    transform: translateY(-2px);
    border-color: var(--copper-orange);
    box-shadow: 0 14px 32px -10px rgba(200, 90, 23, 0.14);
}

.card-index {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-size: 0.95rem;
    color: var(--copper-orange);
    font-weight: 700;
    margin-bottom: 4px;
}

/* 배지 디자인 */
.pill-copper {
    background: linear-gradient(135deg, #FDF0E6 0%, #FBE2D0 100%);
    color: #A84308;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    border: 1px solid #F0C2A2;
    display: inline-block;
}

.pill-gold {
    background: linear-gradient(135deg, #FDF6E7 0%, #F9EBC8 100%);
    color: #8F6010;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    border: 1px solid #EBD196;
    display: inline-block;
}

.pill-espresso {
    background-color: #EFE6D8;
    color: var(--espresso);
    padding: 5px 12px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 600;
    border: 1px solid #DDD0BD;
    display: inline-block;
}

/* 버튼 고급화 */
div.stButton > button {
    background-color: #FFFDF9;
    color: var(--espresso);
    border: 1px solid #D8C9B6;
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.9rem;
    padding: 0.45rem 0.9rem;
    box-shadow: 0 2px 5px rgba(35, 23, 16, 0.03);
    transition: all 0.2s ease;
}

div.stButton > button:hover {
    border-color: var(--copper-orange);
    color: var(--copper-orange);
    background-color: #FFF8F2;
    transform: translateY(-1px);
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #C85A17 0%, #A9470C 100%);
    color: #FFFDF9;
    border: none;
    box-shadow: 0 4px 12px rgba(200, 90, 23, 0.28);
}

div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #D9651E 0%, #B84F10 100%);
    color: #FFFFFF;
}

/* 메트릭 카드 */
div[data-testid="stMetric"] {
    background: var(--card-surface);
    border: 1px solid var(--border-hairline);
    border-top: 3px solid var(--copper-orange);
    padding: 18px;
    border-radius: 14px;
    box-shadow: var(--shadow-soft);
}

/* 오디오 플레이어 여백 및 라운딩 */
audio {
    border-radius: 10px;
    width: 100%;
}
</style>
"""
st.markdown(BOUTIQUE_CSS, unsafe_allow_html=True)

# ==============================================================================
# 2. 고해상도 부티크 SVG 일러스트레이션
# ==============================================================================
SVG_HERO_GUITAR = """
<svg width="210" height="175" viewBox="0 0 240 200" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="sunburstBody" cx="45%" cy="55%" r="55%">
      <stop offset="0%" stop-color="#E89D42"/>
      <stop offset="65%" stop-color="#C85A17"/>
      <stop offset="100%" stop-color="#4E220D"/>
    </radialGradient>
    <linearGradient id="neckWood" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2A1911"/>
      <stop offset="50%" stop-color="#4A2E20"/>
      <stop offset="100%" stop-color="#23140D"/>
    </linearGradient>
  </defs>
  <!-- 은은한 후광 링 -->
  <circle cx="135" cy="105" r="82" stroke="#D49A3A" stroke-width="1" stroke-dasharray="4 4" opacity="0.45"/>
  <!-- 기타 바디 (기울어진 부티크 구도) -->
  <g transform="rotate(-18 130 105)">
    <ellipse cx="125" cy="135" rx="52" ry="44" fill="url(#sunburstBody)" stroke="#F3ECE1" stroke-width="2"/>
    <ellipse cx="125" cy="82" rx="37" ry="32" fill="url(#sunburstBody)" stroke="#F3ECE1" stroke-width="2"/>
    <!-- 허리 라인 보정 -->
    <path d="M90 95 Q102 108 82 122 L168 122 Q148 108 160 95 Z" fill="#B54D12"/>
    <!-- 로제트 & 사운드홀 -->
    <circle cx="125" cy="106" r="21" stroke="#D49A3A" stroke-width="2.5" stroke-dasharray="3 2"/>
    <circle cx="125" cy="106" r="16" fill="#1C110B"/>
    <!-- 픽가드 -->
    <path d="M141 102 C156 105, 162 124, 148 134 C139 138, 136 125, 141 102 Z" fill="#3B190E" opacity="0.85"/>
    <!-- 브릿지 & 새들 -->
    <rect x="105" y="148" width="40" height="9" rx="2.5" fill="#23140D"/>
    <line x1="109" y1="151" x2="141" y2="151" stroke="#FBF8F3" stroke-width="1.8"/>
    <!-- 넥 & 헤드스톡 -->
    <rect x="118" y="4" width="14" height="86" fill="url(#neckWood)"/>
    <rect x="114" y="-12" width="22" height="18" rx="3" fill="#23140D" stroke="#D49A3A" stroke-width="1.2"/>
    <!-- 튜닝 페그 -->
    <circle cx="111" cy="-7" r="2.5" fill="#D49A3A"/>
    <circle cx="111" cy="-1" r="2.5" fill="#D49A3A"/>
    <circle cx="139" cy="-7" r="2.5" fill="#D49A3A"/>
    <circle cx="139" cy="-1" r="2.5" fill="#D49A3A"/>
    <!-- 6개 스트링 -->
    <line x1="120" y1="4" x2="115" y2="150" stroke="#FBF8F3" stroke-width="0.8" opacity="0.85"/>
    <line x1="122" y1="4" x2="119" y2="150" stroke="#FBF8F3" stroke-width="0.8" opacity="0.85"/>
    <line x1="124" y1="4" x2="123" y2="150" stroke="#FBF8F3" stroke-width="0.7" opacity="0.85"/>
    <line x1="126" y1="4" x2="127" y2="150" stroke="#FBF8F3" stroke-width="0.7" opacity="0.85"/>
    <line x1="128" y1="4" x2="131" y2="150" stroke="#FBF8F3" stroke-width="0.6" opacity="0.85"/>
    <line x1="130" y1="4" x2="135" y2="150" stroke="#FBF8F3" stroke-width="0.6" opacity="0.85"/>
  </g>
</svg>
"""

SVG_BRAND_CREST = """
<svg width="72" height="72" viewBox="0 0 88 88" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="44" cy="44" r="40" fill="#231710" stroke="#D49A3A" stroke-width="2"/>
  <circle cx="44" cy="44" r="34" stroke="#7A6354" stroke-width="0.8" stroke-dasharray="2 2"/>
  <rect x="33" y="18" width="22" height="36" rx="4" fill="#4A3326" stroke="#D49A3A" stroke-width="1.5"/>
  <rect x="36" y="54" width="16" height="18" fill="#C85A17"/>
  <circle cx="27" cy="26" r="3" fill="#D49A3A"/>
  <circle cx="27" cy="36" r="3" fill="#D49A3A"/>
  <circle cx="27" cy="46" r="3" fill="#D49A3A"/>
  <circle cx="61" cy="26" r="3" fill="#D49A3A"/>
  <circle cx="61" cy="36" r="3" fill="#D49A3A"/>
  <circle cx="61" cy="46" r="3" fill="#D49A3A"/>
  <line x1="39" y1="22" x2="39" y2="72" stroke="#FBF8F3" stroke-width="1"/>
  <line x1="44" y1="22" x2="44" y2="72" stroke="#FBF8F3" stroke-width="1"/>
  <line x1="49" y1="22" x2="49" y2="72" stroke="#FBF8F3" stroke-width="1"/>
</svg>
"""

SVG_SHEET_EMBLEM = """
<svg width="68" height="60" viewBox="0 0 84 72" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="6" width="76" height="60" rx="12" fill="#FFFDF9" stroke="#E2D6C5" stroke-width="1.5"/>
  <line x1="14" y1="22" x2="70" y2="22" stroke="#CBBBA6" stroke-width="1.2"/>
  <line x1="14" y1="31" x2="70" y2="31" stroke="#CBBBA6" stroke-width="1.2"/>
  <line x1="14" y1="40" x2="70" y2="40" stroke="#CBBBA6" stroke-width="1.2"/>
  <line x1="14" y1="49" x2="70" y2="49" stroke="#CBBBA6" stroke-width="1.2"/>
  <ellipse cx="30" cy="45" rx="5.5" ry="4" transform="rotate(-15 30 45)" fill="#C85A17"/>
  <line x1="35" y1="44" x2="35" y2="19" stroke="#231710" stroke-width="2.2"/>
  <ellipse cx="54" cy="36" rx="5.5" ry="4" transform="rotate(-15 54 36)" fill="#D49A3A"/>
  <line x1="59" y1="35" x2="59" y2="14" stroke="#231710" stroke-width="2.2"/>
  <path d="M35 19 L59 14 L59 19 L35 24 Z" fill="#231710"/>
</svg>
"""

SVG_EMPTY_PICK = """
<svg width="100" height="100" viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M60 18 C88 18, 102 42, 92 68 C82 92, 68 104, 60 104 C52 104, 38 92, 28 68 C18 42, 32 18, 60 18 Z" fill="#F3ECE1" stroke="#4A3326" stroke-width="2.5"/>
  <path d="M44 54 Q60 66 76 54" stroke="#C85A17" stroke-width="2.8" stroke-linecap="round" fill="none"/>
  <circle cx="48" cy="42" r="2.8" fill="#231710"/>
  <circle cx="72" cy="42" r="2.8" fill="#231710"/>
</svg>
"""

# ==============================================================================
# 3. 포괄적 기타 코드 데이터베이스 (CHORD_DB)
# ==============================================================================
CHORD_DB = {
    # --- 기본 메이저 코드 (Major) ---
    "C": {
        "name": "C", "full_name": "C Major", "category": "메이저 (Major)", "difficulty": "초급",
        "frets": [-1, 3, 2, 0, 1, 0], "fingers": [0, 3, 2, 0, 1, 0], "base_fret": 1,
        "notes": ["C (도)", "E (미)", "G (솔)"],
        "description": "가장 기본이 되는 밝고 안정적인 메이저 코드입니다. 거의 모든 대중음악의 기초가 됩니다.",
        "alternatives": ["Cmaj7", "Cadd9", "C/G"],
        "tip": "손가락 끝을 세워 1번줄(개방현)과 3번줄(개방현)이 손가락 살에 닿아 뮤트되지 않도록 주의하세요."
    },
    "D": {
        "name": "D", "full_name": "D Major", "category": "메이저 (Major)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 3, 2], "fingers": [0, 0, 0, 1, 3, 2], "base_fret": 1,
        "notes": ["D (레)", "F# (파#)", "A (라)"],
        "description": "경쾌하고 맑은 울림을 가진 하이톤 계열의 오픈 메이저 코드입니다.",
        "alternatives": ["Dsus2", "Dsus4", "Dmaj7"],
        "tip": "6번줄과 5번줄은 치지 않고 4번줄부터 아래로 스트로크해야 깔끔한 D 코드 소리가 납니다."
    },
    "E": {
        "name": "E", "full_name": "E Major", "category": "메이저 (Major)", "difficulty": "초급",
        "frets": [0, 2, 2, 1, 0, 0], "fingers": [0, 2, 3, 1, 0, 0], "base_fret": 1,
        "notes": ["E (미)", "G# (솔#)", "B (시)"],
        "description": "6개 줄을 모두 울릴 수 있어 기타 특유의 웅장하고 풍성한 저음을 느낄 수 있는 코드입니다.",
        "alternatives": ["E7", "Emaj7", "Esus4"],
        "tip": "검지로 3번줄 1프렛을 누를 때 2번줄 개방현을 건드리지 않도록 손목을 살짝 앞으로 빼주세요."
    },
    "F": {
        "name": "F", "full_name": "F Major (바레)", "category": "메이저 (Major)", "difficulty": "중급",
        "frets": [1, 3, 3, 2, 1, 1], "fingers": [1, 3, 4, 2, 1, 1], "base_fret": 1,
        "notes": ["F (파)", "A (라)", "C (도)"],
        "description": "초보자의 첫 번째 관문으로 불리는 1프렛 바레(Barre) 코드입니다. 이 코드를 익히면 모든 하이코드로 확장할 수 있습니다.",
        "alternatives": ["Fmaj7", "F (약식: xx3211)"],
        "tip": "검지 전체에 힘을 주기보다, 검지 측면의 단단한 부분을 프렛 쇠막대 바로 옆에 밀착시키세요."
    },
    "G": {
        "name": "G", "full_name": "G Major", "category": "메이저 (Major)", "difficulty": "초급",
        "frets": [3, 2, 0, 0, 0, 3], "fingers": [2, 1, 0, 0, 0, 3], "base_fret": 1,
        "notes": ["G (솔)", "B (시)", "D (레)"],
        "description": "포크와 팝에서 C 코드와 함께 가장 많이 쓰이는 개방적이고 시원한 울림의 코드입니다.",
        "alternatives": ["G (320033)", "G6", "Gmaj7"],
        "tip": "C 코드나 D 코드로 빠르게 전환하려면 중지(6번줄), 약지(5번줄), 새끼(1번줄) 운지법도 함께 연습해 보세요."
    },
    "A": {
        "name": "A", "full_name": "A Major", "category": "메이저 (Major)", "difficulty": "초급",
        "frets": [-1, 0, 2, 2, 2, 0], "fingers": [0, 0, 1, 2, 3, 0], "base_fret": 1,
        "notes": ["A (라)", "C# (도#)", "E (미)"],
        "description": "2프렛에 세 손가락이 나란히 모이는 밝고 힘 있는 메이저 코드입니다.",
        "alternatives": ["Asus2", "Asus4", "A7"],
        "tip": "손가락이 굵다면 중지-약지-새끼 조합(0,0,2,3,4,0)으로 잡으면 2프렛 공간 확보가 훨씬 수월합니다."
    },
    "B": {
        "name": "B", "full_name": "B Major (바레)", "category": "메이저 (Major)", "difficulty": "중급",
        "frets": [-1, 2, 4, 4, 4, 2], "fingers": [0, 1, 2, 3, 4, 1], "base_fret": 1,
        "notes": ["B (시)", "D# (레#)", "F# (파#)"],
        "description": "A 코드 폼을 2프렛 위로 옮겨 검지로 바레를 잡는 하이코드입니다.",
        "alternatives": ["B7", "Bsus4"],
        "tip": "검지 끝부분으로 6번줄을 살짝 건드려 뮤트하고, 약지로 4·3·2번줄을 한 번에 누르는 연습도 유용합니다."
    },

    # --- 마이너 코드 (Minor) ---
    "Am": {
        "name": "Am", "full_name": "A Minor", "category": "마이너 (Minor)", "difficulty": "초급",
        "frets": [-1, 0, 2, 2, 1, 0], "fingers": [0, 0, 2, 3, 1, 0], "base_fret": 1,
        "notes": ["A (라)", "C (도)", "E (미)"],
        "description": "서정적이고 차분한 감성을 담은 대표적인 마이너 코드로, E 메이저 코드와 손 모양이 똑같습니다.",
        "alternatives": ["Am7", "Asus2"],
        "tip": "E 코드에서 모든 손가락을 한 줄씩 아래로 내리면 그대로 Am 코드가 됩니다."
    },
    "Dm": {
        "name": "Dm", "full_name": "D Minor", "category": "마이너 (Minor)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 3, 1], "fingers": [0, 0, 0, 2, 3, 1], "base_fret": 1,
        "notes": ["D (레)", "F (파)", "A (라)"],
        "description": "애절하고 깊은 여운을 남기는 마이너 코드입니다. C 키의 발라드 곡에서 자주 등장합니다.",
        "alternatives": ["Dm7", "Dsus2"],
        "tip": "1번줄 1프렛을 누르는 검지가 당겨지면서 2번줄 3프렛 약지가 풀리지 않도록 손목을 둥글게 유지하세요."
    },
    "Em": {
        "name": "Em", "full_name": "E Minor", "category": "마이너 (Minor)", "difficulty": "초급",
        "frets": [0, 2, 2, 0, 0, 0], "fingers": [0, 2, 3, 0, 0, 0], "base_fret": 1,
        "notes": ["E (미)", "G (솔)", "B (시)"],
        "description": "단 두 손가락만으로 연주할 수 있는 가장 쉽고 웅장한 마이너 코드입니다.",
        "alternatives": ["Em7", "Em9"],
        "tip": "다음 코드가 E나 Am이라면 중지와 약지(2, 3번 손가락)로 잡아야 검지가 자유로워 전환이 빠릅니다."
    },
    "Bm": {
        "name": "Bm", "full_name": "B Minor (바레)", "category": "마이너 (Minor)", "difficulty": "중급",
        "frets": [-1, 2, 4, 4, 3, 2], "fingers": [0, 1, 3, 4, 2, 1], "base_fret": 1,
        "notes": ["B (시)", "D (레)", "F# (파#)"],
        "description": "G 키와 D 키 곡에서 필수적으로 등장하는 바레 마이너 코드입니다.",
        "alternatives": ["Bm7", "Bm11 (x20230)"],
        "tip": "Am 폼을 2프렛 이동한 형태입니다. 1번줄 2프렛 소리가 나지 않으면 검지 관절 위치를 조금씩 옮겨보세요."
    },
    "F#m": {
        "name": "F#m", "full_name": "F Sharp Minor", "category": "마이너 (Minor)", "difficulty": "중급",
        "frets": [2, 4, 4, 2, 2, 2], "fingers": [1, 3, 4, 1, 1, 1], "base_fret": 1,
        "notes": ["F# (파#)", "A (라)", "C# (도#)"],
        "description": "A 메이저 키와 D 메이저 키에서 세련된 감성을 더해주는 바레 마이너 코드입니다.",
        "alternatives": ["F#m7", "F#m11 (2x2200)"],
        "tip": "중지를 검지 위에 살짝 겹쳐 눌러주면 2프렛 6줄 전체 바레의 압력을 쉽게 높일 수 있습니다."
    },
    "Cm": {
        "name": "Cm", "full_name": "C Minor", "category": "마이너 (Minor)", "difficulty": "중급",
        "frets": [-1, 3, 5, 5, 4, 3], "fingers": [0, 1, 3, 4, 2, 1], "base_fret": 3,
        "notes": ["C (도)", "Eb (미b)", "G (솔)"],
        "description": "3프렛 기준의 바레 마이너 코드로, 드라마틱하고 짙은 감정을 표현할 때 쓰입니다.",
        "alternatives": ["Cm7"],
        "tip": "3프렛에서 시작하므로 1프렛 바레(F)보다 줄의 장력이 부드러워 잡기 수월합니다."
    },
    "Gm": {
        "name": "Gm", "full_name": "G Minor", "category": "마이너 (Minor)", "difficulty": "중급",
        "frets": [3, 5, 5, 3, 3, 3], "fingers": [1, 3, 4, 1, 1, 1], "base_fret": 3,
        "notes": ["G (솔)", "Bb (시b)", "D (레)"],
        "description": "Em 폼을 3프렛으로 이동시킨 묵직한 사운드의 바레 마이너 코드입니다.",
        "alternatives": ["Gm7"],
        "tip": "3번줄 3프렛 소리가 뭉개지기 쉬우므로 검지의 두 번째 마디가 3번줄을 정확히 누르도록 위치시키세요."
    },

    # --- 세븐스 코드 (7th) ---
    "G7": {
        "name": "G7", "full_name": "G Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [3, 2, 0, 0, 0, 1], "fingers": [3, 2, 0, 0, 0, 1], "base_fret": 1,
        "notes": ["G (솔)", "B (시)", "D (레)", "F (파)"],
        "description": "C 코드로 돌아가고자 하는 강한 긴장감을 만들어주는 도미넌트 세븐스 코드입니다.",
        "alternatives": ["G", "G9"],
        "tip": "C 코드에서 약지와 중지를 한 줄씩 위로 올리고 검지를 1번줄 1프렛으로 내리면 바로 G7이 됩니다."
    },
    "C7": {
        "name": "C7", "full_name": "C Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, 3, 2, 3, 1, 0], "fingers": [0, 3, 2, 4, 1, 0], "base_fret": 1,
        "notes": ["C (도)", "E (미)", "G (솔)", "Bb (시b)"],
        "description": "기본 C 코드에 새끼손가락 하나만 추가해 블루지하고 경쾌한 느낌을 주는 코드입니다.",
        "alternatives": ["C", "C9"],
        "tip": "새끼손가락으로 3번줄 3프렛을 누를 때 2번줄 1프렛을 누른 검지가 눕지 않게 세워주세요."
    },
    "D7": {
        "name": "D7", "full_name": "D Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 1, 2], "fingers": [0, 0, 0, 2, 1, 3], "base_fret": 1,
        "notes": ["D (레)", "F# (파#)", "A (라)", "C (도)"],
        "description": "G 코드로 자연스럽게 해결되는 느낌을 주며, 삼각형이 뒤집힌 모양의 오픈 코드입니다.",
        "alternatives": ["D", "D9"],
        "tip": "4번줄 개방현부터 연주하며, 1·2·3번줄의 세 손가락이 서로 닿지 않게 간격을 유지하세요."
    },
    "E7": {
        "name": "E7", "full_name": "E Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [0, 2, 0, 1, 0, 0], "fingers": [0, 2, 0, 1, 0, 0], "base_fret": 1,
        "notes": ["E (미)", "G# (솔#)", "B (시)", "D (레)"],
        "description": "E 메이저 코드에서 약지만 떼면 완성되는 블루스 및 록의 핵심 코드입니다.",
        "alternatives": ["E", "E7 (022130)"],
        "tip": "두 손가락만 쓰기 때문에 매우 쉽지만, 4번줄 개방현(D음)이 깨끗하게 울리도록 중지를 세워주세요."
    },
    "A7": {
        "name": "A7", "full_name": "A Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, 0, 2, 0, 2, 0], "fingers": [0, 0, 2, 0, 3, 0], "base_fret": 1,
        "notes": ["A (라)", "C# (도#)", "E (미)", "G (솔)"],
        "description": "시원하고 개방적인 사운드를 내며 D 코드로 이어질 때 매끄러운 연결을 만듭니다.",
        "alternatives": ["A", "A13"],
        "tip": "3번줄 개방현(G음)이 세븐스 음의 핵심이므로 위아래 손가락에 닿지 않게 주의하세요."
    },
    "B7": {
        "name": "B7", "full_name": "B Dominant 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, 2, 1, 2, 0, 2], "fingers": [0, 2, 1, 3, 0, 4], "base_fret": 1,
        "notes": ["B (시)", "D# (레#)", "F# (파#)", "A (라)"],
        "description": "바레 없이 오픈 포지션으로 B 코드를 대체할 수 있는 유용한 세븐스 코드입니다.",
        "alternatives": ["B", "Bm7"],
        "tip": "2번줄 개방현(B음)이 막히지 않도록 약지와 새끼손가락의 아치를 높게 만들어 주세요."
    },
    "Am7": {
        "name": "Am7", "full_name": "A Minor 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, 0, 2, 0, 1, 0], "fingers": [0, 0, 2, 0, 1, 0], "base_fret": 1,
        "notes": ["A (라)", "C (도)", "E (미)", "G (솔)"],
        "description": "Am에서 약지만 떼어 부드럽고 세련된 재즈·팝 감성을 더한 코드입니다.",
        "alternatives": ["Am", "Am9"],
        "tip": "C 코드와 손 모양이 거의 같아 C ↔ Am7 전환 연습에 최적입니다."
    },
    "Dm7": {
        "name": "Dm7", "full_name": "D Minor 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 1, 1], "fingers": [0, 0, 0, 2, 1, 1], "base_fret": 1,
        "notes": ["D (레)", "F (파)", "A (라)", "C (도)"],
        "description": "따뜻하고 포근한 울림의 마이너 세븐스 코드로, G7과 짝을 이루어 자주 사용됩니다.",
        "alternatives": ["Dm", "Dm9"],
        "tip": "검지 끝마디 하나로 1번줄과 2번줄의 1프렛을 동시에 눕혀 누르는 미니 바레 연습이 필요합니다."
    },
    "Em7": {
        "name": "Em7", "full_name": "E Minor 7th", "category": "세븐스 (7th)", "difficulty": "초급",
        "frets": [0, 2, 2, 0, 3, 0], "fingers": [0, 1, 2, 0, 3, 0], "base_fret": 1,
        "notes": ["E (미)", "G (솔)", "B (시)", "D (레)"],
        "description": "어쿠스틱 팝에서 가장 사랑받는 풍성하고 모던한 사운드의 마이너 세븐스 코드입니다.",
        "alternatives": ["Em", "Em7 (020000)"],
        "tip": "약지를 2번줄 3프렛에 고정해 두면 G, Cadd9, Dsus4 코드로 손가락을 떼지 않고 바로 이동할 수 있습니다."
    },

    # --- 메이저 7 코드 (Major 7) ---
    "Cmaj7": {
        "name": "Cmaj7", "full_name": "C Major 7th", "category": "메이저 7 (Maj7)", "difficulty": "초급",
        "frets": [-1, 3, 2, 0, 0, 0], "fingers": [0, 3, 2, 0, 0, 0], "base_fret": 1,
        "notes": ["C (도)", "E (미)", "G (솔)", "B (시)"],
        "description": "C 코드에서 검지만 떼면 완성되는 몽환적이고 세련된 발라드·보사노바 필수 코드입니다.",
        "alternatives": ["C", "Cmaj9"],
        "tip": "두 손가락만 사용하므로 3번, 2번, 1번 개방현이 모두 맑게 울리도록 여유 있게 잡으세요."
    },
    "Fmaj7": {
        "name": "Fmaj7", "full_name": "F Major 7th", "category": "메이저 7 (Maj7)", "difficulty": "초급",
        "frets": [-1, -1, 3, 2, 1, 0], "fingers": [0, 0, 3, 2, 1, 0], "base_fret": 1,
        "notes": ["F (파)", "A (라)", "C (도)", "E (미)"],
        "description": "어려운 바레 F 코드 대신 사용할 수 있으면서도 감성적이고 아름다운 울림을 주는 코드입니다.",
        "alternatives": ["F", "Fmaj7/C"],
        "tip": "6번줄과 5번줄이 울리지 않도록 엄지로 6번줄을 살짝 막아주거나 4번줄부터 정확히 피킹하세요."
    },
    "Gmaj7": {
        "name": "Gmaj7", "full_name": "G Major 7th", "category": "메이저 7 (Maj7)", "difficulty": "초급",
        "frets": [3, 2, 0, 0, 0, 2], "fingers": [3, 2, 0, 0, 0, 1], "base_fret": 1,
        "notes": ["G (솔)", "B (시)", "D (레)", "F# (파#)"],
        "description": "G 코드의 1번줄 3프렛을 2프렛으로 반음 내려 산뜻하고 시티팝 같은 분위기를 냅니다.",
        "alternatives": ["G", "G6"],
        "tip": "6번줄은 약지, 5번줄은 중지, 1번줄은 검지로 잡으면 손가락 벌림이 한결 편해집니다."
    },
    "Dmaj7": {
        "name": "Dmaj7", "full_name": "D Major 7th", "category": "메이저 7 (Maj7)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 2, 2], "fingers": [0, 0, 0, 1, 1, 1], "base_fret": 1,
        "notes": ["D (레)", "F# (파#)", "A (라)", "C# (도#)"],
        "description": "검지 하나로 1·2·3번줄의 2프렛을 동시에 누르는 따뜻하고 감미로운 코드입니다.",
        "alternatives": ["D", "D6"],
        "tip": "검지를 2프렛에 평평하게 눕혀 누르되, 4번줄 개방현(D음)은 건드리지 않도록 주의하세요."
    },
    "Amaj7": {
        "name": "Amaj7", "full_name": "A Major 7th", "category": "메이저 7 (Maj7)", "difficulty": "초급",
        "frets": [-1, 0, 2, 1, 2, 0], "fingers": [0, 0, 2, 1, 3, 0], "base_fret": 1,
        "notes": ["A (라)", "C# (도#)", "E (미)", "G# (솔#)"],
        "description": "어쿠스틱 R&B와 인디 팝에서 자주 쓰이는 포근하고 감각적인 오픈 코드입니다.",
        "alternatives": ["A", "A6"],
        "tip": "검지가 3번줄 1프렛, 중지와 약지가 각각 4번줄과 2번줄 2프렛을 감싸듯 잡아주세요."
    },

    # --- 서스펜디드 코드 (sus2 / sus4) ---
    "Dsus4": {
        "name": "Dsus4", "full_name": "D Suspended 4th", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 3, 3], "fingers": [0, 0, 0, 1, 3, 4], "base_fret": 1,
        "notes": ["D (레)", "G (솔)", "A (라)"],
        "description": "D 코드에서 새끼손가락을 1번줄 3프렛에 추가해 맑고 여운 있는 리듬 변화를 줄 때 쓰입니다.",
        "alternatives": ["D", "Dsus2"],
        "tip": "D 코드를 잡은 상태에서 중지를 떼지 않고 새끼손가락만 얹었다 떼었다 하며 연주하면 효과적입니다."
    },
    "Dsus2": {
        "name": "Dsus2", "full_name": "D Suspended 2nd", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [-1, -1, 0, 2, 3, 0], "fingers": [0, 0, 0, 1, 3, 0], "base_fret": 1,
        "notes": ["D (레)", "E (미)", "A (라)"],
        "description": "D 코드에서 1번줄 손가락을 떼어 개방현을 울리는 투명하고 여백의 미가 있는 코드입니다.",
        "alternatives": ["D", "Dsus4"],
        "tip": "2번줄 3프렛 약지가 1번줄 개방현(E음)을 건드리지 않게 손끝을 수직으로 세우세요."
    },
    "Asus4": {
        "name": "Asus4", "full_name": "A Suspended 4th", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [-1, 0, 2, 2, 3, 0], "fingers": [0, 0, 1, 2, 4, 0], "base_fret": 1,
        "notes": ["A (라)", "D (레)", "E (미)"],
        "description": "A 코드와 번갈아 연주하면 극적인 고조감을 만들어내는 대표적인 서스4 코드입니다.",
        "alternatives": ["A", "Asus2"],
        "tip": "A 코드에서 2번줄만 2프렛에서 3프렛으로 이동하면 바로 완성됩니다."
    },
    "Asus2": {
        "name": "Asus2", "full_name": "A Suspended 2nd", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [-1, 0, 2, 2, 0, 0], "fingers": [0, 0, 1, 2, 0, 0], "base_fret": 1,
        "notes": ["A (라)", "B (시)", "E (미)"],
        "description": "두 손가락만으로 깊고 현대적인 어쿠스틱 사운드를 낼 수 있는 만능 코드입니다.",
        "alternatives": ["A", "Am"],
        "tip": "메이저와 마이너의 중간 성격을 띠어 어떤 분위기에도 자연스럽게 어울립니다."
    },
    "Esus4": {
        "name": "Esus4", "full_name": "E Suspended 4th", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [0, 2, 2, 2, 0, 0], "fingers": [0, 2, 3, 4, 0, 0], "base_fret": 1,
        "notes": ["E (미)", "A (라)", "B (시)"],
        "description": "E 코드에서 3번줄을 1프렛에서 2프렛으로 올려 긴장감을 주는 코드입니다.",
        "alternatives": ["E", "E7sus4"],
        "tip": "Esus4에서 새끼손가락을 떼고 미리 준비한 검지로 1프렛을 누르면 자연스럽게 E 코드로 해결됩니다."
    },
    "Csus4": {
        "name": "Csus4", "full_name": "C Suspended 4th", "category": "서스펜디드 (sus2/sus4)", "difficulty": "초급",
        "frets": [-1, 3, 3, 0, 1, 1], "fingers": [0, 3, 4, 0, 1, 1], "base_fret": 1,
        "notes": ["C (도)", "F (파)", "G (솔)"],
        "description": "C 코드의 3도 음(E)을 4도 음(F)으로 바꾼 코드로, 곡의 클라이맥스 직전에 자주 쓰입니다.",
        "alternatives": ["C", "Cadd9"],
        "tip": "약식 형태인 [x33010]으로 잡으면 1번줄 바레 없이 훨씬 쉽게 연주할 수 있습니다."
    },

    # --- 샵(#) / 플랫(b) 코드 ---
    "F#": {
        "name": "F#", "full_name": "F Sharp Major", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [2, 4, 4, 3, 2, 2], "fingers": [1, 3, 4, 2, 1, 1], "base_fret": 1,
        "notes": ["F# (파#)", "A# (라#)", "C# (도#)"],
        "description": "F 바레 코드를 2프렛으로 한 칸 올린 메이저 바레 코드입니다.",
        "alternatives": ["F#7", "F#maj7"],
        "tip": "2프렛 전체를 검지로 단단히 고정한 뒤 중지, 약지, 새끼를 E 코드 모양으로 배치하세요."
    },
    "Bb": {
        "name": "Bb", "full_name": "B Flat Major", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [-1, 1, 3, 3, 3, 1], "fingers": [0, 1, 2, 3, 4, 1], "base_fret": 1,
        "notes": ["Bb (시b)", "D (레)", "F (파)"],
        "description": "F 메이저 키와 Bb 메이저 키 곡에서 반드시 등장하는 1프렛 A폼 바레 코드입니다.",
        "alternatives": ["Bbmaj7", "Bb6"],
        "tip": "4·3·2번줄 3프렛을 세 손가락 대신 약지 한 마디로 눕혀 누르면 코드 전환이 훨씬 빨라집니다."
    },
    "Eb": {
        "name": "Eb", "full_name": "E Flat Major", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [-1, 6, 8, 8, 8, 6], "fingers": [0, 1, 2, 3, 4, 1], "base_fret": 6,
        "notes": ["Eb (미b)", "G (솔)", "Bb (시b)"],
        "description": "관악기나 피아노 반주가 많은 팝/발라드 곡에서 자주 만나는 플랫 메이저 코드입니다.",
        "alternatives": ["Ebmaj7", "Eb (xx1343)"],
        "tip": "프렛 간격이 좁은 6프렛 위치이므로 약지 하나로 8프렛 세 줄을 누르는 연습이 특히 효과적입니다."
    },
    "Ab": {
        "name": "Ab", "full_name": "A Flat Major", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [4, 6, 6, 5, 4, 4], "fingers": [1, 3, 4, 2, 1, 1], "base_fret": 4,
        "notes": ["Ab (라b)", "C (도)", "Eb (미b)"],
        "description": "4프렛에서 E폼으로 잡는 풍성한 울림의 플랫 메이저 코드입니다.",
        "alternatives": ["Abmaj7", "Ab6"],
        "tip": "4프렛 위치 표시점(인레이)을 기준으로 검지를 빠르게 위치시키는 연습을 해보세요."
    },
    "C#m": {
        "name": "C#m", "full_name": "C Sharp Minor", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [-1, 4, 6, 6, 5, 4], "fingers": [0, 1, 3, 4, 2, 1], "base_fret": 4,
        "notes": ["C# (도#)", "E (미)", "G# (솔#)"],
        "description": "E 메이저 키와 A 메이저 키의 감성적인 곡들에서 핵심 역할을 하는 마이너 코드입니다.",
        "alternatives": ["C#m7 (x46454)", "C#m7 (x42400)"],
        "tip": "4프렛 기준 Am 폼 바레입니다. 6번줄이 울리지 않도록 검지 끝으로 살짝 뮤트해 주세요."
    },
    "Bbm": {
        "name": "Bbm", "full_name": "B Flat Minor", "category": "샵/플랫 (# / b)", "difficulty": "중급",
        "frets": [-1, 1, 3, 3, 2, 1], "fingers": [0, 1, 3, 4, 2, 1], "base_fret": 1,
        "notes": ["Bb (시b)", "Db (레b)", "F (파)"],
        "description": "깊고 어두운 감성을 표현할 때 사용되는 1프렛 마이너 바레 코드입니다.",
        "alternatives": ["Bbm7"],
        "tip": "너트 바로 옆 1프렛이므로 줄의 장력이 강합니다. 엄지손가락을 넥 중앙 뒷면에 단단히 받쳐주세요."
    }
}

# ==============================================================================
# 4. SQLite 데이터베이스 초기화 및 헬퍼 함수 (기존 DB 완벽 호환)
# ==============================================================================
DB_PATH = "guitar_lab.db"

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            chord_name TEXT PRIMARY KEY,
            added_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS difficult_chords (
            chord_name TEXT PRIMARY KEY,
            memo TEXT,
            added_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS practice_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            practice_date TEXT,
            chord_name TEXT,
            duration_minutes INTEGER,
            bpm INTEGER,
            notes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS my_songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            artist TEXT,
            progression TEXT,
            bpm INTEGER,
            difficulty TEXT,
            completed INTEGER DEFAULT 0,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

def get_favorites():
    conn = get_connection()
    rows = conn.execute("SELECT chord_name FROM favorites ORDER BY added_at DESC").fetchall()
    conn.close()
    return [r[0] for r in rows]

def toggle_favorite(chord_name):
    conn = get_connection()
    exists = conn.execute("SELECT 1 FROM favorites WHERE chord_name = ?", (chord_name,)).fetchone()
    if exists:
        conn.execute("DELETE FROM favorites WHERE chord_name = ?", (chord_name,))
    else:
        conn.execute("INSERT INTO favorites (chord_name, added_at) VALUES (?, ?)",
                     (chord_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_difficult_chords():
    conn = get_connection()
    rows = conn.execute("SELECT chord_name, memo, added_at FROM difficult_chords ORDER BY added_at DESC").fetchall()
    conn.close()
    return rows

def save_difficult_chord(chord_name, memo=""):
    conn = get_connection()
    conn.execute("""
        INSERT OR REPLACE INTO difficult_chords (chord_name, memo, added_at)
        VALUES (?, ?, ?)
    """, (chord_name, memo, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def remove_difficult_chord(chord_name):
    conn = get_connection()
    conn.execute("DELETE FROM difficult_chords WHERE chord_name = ?", (chord_name,))
    conn.commit()
    conn.close()

def add_practice_log(chord_name, duration_minutes, bpm=80, notes=""):
    conn = get_connection()
    conn.execute("""
        INSERT INTO practice_logs (practice_date, chord_name, duration_minutes, bpm, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (datetime.now().strftime("%Y-%m-%d"), chord_name, int(duration_minutes), int(bpm), notes))
    conn.commit()
    conn.close()

def get_practice_logs():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM practice_logs ORDER BY id DESC", conn)
    conn.close()
    return df

def get_songs():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM my_songs ORDER BY id DESC", conn)
    conn.close()
    return df

def add_song(title, artist, progression, bpm, difficulty):
    conn = get_connection()
    conn.execute("""
        INSERT INTO my_songs (title, artist, progression, bpm, difficulty, completed, created_at)
        VALUES (?, ?, ?, ?, ?, 0, ?)
    """, (title, artist, progression, int(bpm), difficulty, datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()

def toggle_song_complete(song_id, current_val):
    conn = get_connection()
    new_val = 0 if current_val == 1 else 1
    conn.execute("UPDATE my_songs SET completed = ? WHERE id = ?", (new_val, song_id))
    conn.commit()
    conn.close()

def delete_song(song_id):
    conn = get_connection()
    conn.execute("DELETE FROM my_songs WHERE id = ?", (song_id,))
    conn.commit()
    conn.close()

# ==============================================================================
# 5. 부티크 SVG 코드 다이어그램 & 리얼 기타 물리 모델링 사운드 엔진
# ==============================================================================
FINGER_NAMES = {0: "개방/미사용", 1: "검지 (1)", 2: "중지 (2)", 3: "약지 (3)", 4: "새끼 (4)"}
STRING_LABELS = ["6번줄 (E)", "5번줄 (A)", "4번줄 (D)", "3번줄 (G)", "2번줄 (B)", "1번줄 (e)"]

def render_chord_diagram_svg(chord_data, width=270, height=325):
    """
    로즈우드 지판 질감, 자개 인레이, 입체 마커가 적용된 고해상도 코드 다이어그램 SVG
    """
    frets = chord_data["frets"]
    fingers = chord_data["fingers"]

    pressed_frets = [f for f in frets if f > 0]
    min_fret = min(pressed_frets) if pressed_frets else 1
    max_fret = max(pressed_frets) if pressed_frets else 4
    start_fret = 1 if max_fret <= 4 else min_fret

    margin_x = 46
    margin_top = 54
    grid_w = width - margin_x * 2
    grid_h = height - margin_top - 48
    num_frets = 5
    string_gap = grid_w / 5
    fret_gap = grid_h / num_frets

    uid = f"diag_{chord_data['name'].replace('#','s').replace('/','_')}"

    svg = [f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">']
    svg.append(f"""
    <defs>
      <linearGradient id="rosewood_{uid}" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#3E281C"/>
        <stop offset="50%" stop-color="#2E1D14"/>
        <stop offset="100%" stop-color="#22140D"/>
      </linearGradient>
      <radialGradient id="dotGrad_{uid}" cx="35%" cy="30%" r="70%">
        <stop offset="0%" stop-color="#F28C4B"/>
        <stop offset="60%" stop-color="#C85A17"/>
        <stop offset="100%" stop-color="#8C3806"/>
      </radialGradient>
      <linearGradient id="nutBone_{uid}" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#FFFDF8"/>
        <stop offset="100%" stop-color="#DFD3BE"/>
      </linearGradient>
    </defs>
    """)

    # 외부 프리미엄 카드 프레임
    svg.append(f'<rect x="3" y="3" width="{width-6}" height="{height-6}" rx="16" fill="#FFFDF9" stroke="#DFD3C3" stroke-width="1.8"/>')
    svg.append(f'<rect x="8" y="8" width="{width-16}" height="{height-16}" rx="12" fill="none" stroke="#EFE6D8" stroke-width="1"/>')

    # 로즈우드 지판 배경
    svg.append(f'<rect x="{margin_x - 6}" y="{margin_top}" width="{grid_w + 12}" height="{grid_h}" rx="4" fill="url(#rosewood_{uid})"/>')

    # 시작 프렛 번호 표기
    if start_fret > 1:
        svg.append(f'<text x="14" y="{margin_top + fret_gap*0.65}" font-family="Playfair Display, serif" font-size="14" font-weight="800" fill="#C85A17">{start_fret}fr</text>')

    # 자개 포지션 마커 (3, 5, 7, 9프렛 위치 표시)
    for rel_f in range(1, num_frets + 1):
        actual_f = start_fret + rel_f - 1
        if actual_f in [3, 5, 7, 9]:
            y_inlay = margin_top + (rel_f - 0.5) * fret_gap
            svg.append(f'<circle cx="{margin_x + grid_w/2}" cy="{y_inlay}" r="5.5" fill="#F3ECE1" opacity="0.22"/>')

    # 가로 프렛 와이어 (금속 질감)
    for f in range(1, num_frets + 1):
        y = margin_top + f * fret_gap
        svg.append(f'<line x1="{margin_x - 5}" y1="{y}" x2="{margin_x + grid_w + 5}" y2="{y}" stroke="#B8A99A" stroke-width="2"/>')
        svg.append(f'<line x1="{margin_x - 5}" y1="{y-0.8}" x2="{margin_x + grid_w + 5}" y2="{y-0.8}" stroke="#EFE7DC" stroke-width="0.7"/>')

    # 상단 본 너트(Bone Nut)
    if start_fret == 1:
        svg.append(f'<rect x="{margin_x - 6}" y="{margin_top - 5}" width="{grid_w + 12}" height="7" rx="2" fill="url(#nutBone_{uid})" stroke="#4A3326" stroke-width="1"/>')
    else:
        svg.append(f'<line x1="{margin_x - 5}" y1="{margin_top}" x2="{margin_x + grid_w + 5}" y2="{margin_top}" stroke="#B8A99A" stroke-width="2.2"/>')

    # 세로 6개 기타 줄 (브론즈 권선 색감 차등)
    string_widths = [2.8, 2.3, 1.9, 1.5, 1.2, 0.9]
    string_colors = ["#D9A86C", "#DFB37B", "#E4BE8C", "#EAD0A8", "#F4EFE6", "#F9F6F0"]
    short_names = ["E", "A", "D", "G", "B", "e"]

    for s in range(6):
        x = margin_x + s * string_gap
        svg.append(f'<line x1="{x}" y1="{margin_top}" x2="{x}" y2="{margin_top + grid_h}" stroke="{string_colors[s]}" stroke-width="{string_widths[s]}"/>')
        svg.append(f'<text x="{x}" y="{margin_top + grid_h + 23}" font-family="Playfair Display, serif" font-size="13" font-weight="700" text-anchor="middle" fill="#4A3326">{short_names[s]}</text>')

    # 바레(Barre) 코드 아치 바 렌더링
    one_finger_strings = [i for i, (fr, fn) in enumerate(zip(frets, fingers)) if fn == 1 and fr > 0]
    if len(one_finger_strings) >= 2:
        barre_fret = frets[one_finger_strings[0]]
        if all(frets[i] == barre_fret for i in one_finger_strings):
            rel_f = barre_fret - start_fret + 1
            if 1 <= rel_f <= num_frets:
                y_barre = margin_top + (rel_f - 0.5) * fret_gap
                x_start = margin_x + min(one_finger_strings) * string_gap
                x_end = margin_x + max(one_finger_strings) * string_gap
                svg.append(f'<line x1="{x_start}" y1="{y_barre}" x2="{x_end}" y2="{y_barre}" stroke="url(#dotGrad_{uid})" stroke-width="20" stroke-linecap="round" opacity="0.92"/>')

    # 상단 X(뮤트), O(개방현) 및 손가락 마커
    for s in range(6):
        x = margin_x + s * string_gap
        fr = frets[s]
        fn = fingers[s]

        if fr == -1:
            svg.append(f'<text x="{x}" y="{margin_top - 16}" font-size="15" font-weight="800" text-anchor="middle" fill="#B5493A">✕</text>')
        elif fr == 0:
            svg.append(f'<circle cx="{x}" cy="{margin_top - 21}" r="6.2" fill="none" stroke="#C85A17" stroke-width="2.2"/>')
        else:
            rel_f = fr - start_fret + 1
            if 1 <= rel_f <= num_frets:
                y = margin_top + (rel_f - 0.5) * fret_gap
                svg.append(f'<circle cx="{x}" cy="{y+1.5}" r="12" fill="#140B06" opacity="0.45"/>')
                svg.append(f'<circle cx="{x}" cy="{y}" r="12" fill="url(#dotGrad_{uid})" stroke="#FFFDF9" stroke-width="1.6"/>')
                if fn > 0:
                    svg.append(f'<text x="{x}" y="{y + 4.2}" font-size="11.5" font-weight="800" text-anchor="middle" fill="#FFFFFF">{fn}</text>')

    svg.append('</svg>')
    return "\n".join(svg)

def render_full_fretboard_svg(selected_positions, target_pitch_classes, width=960, height=225):
    """
    지판 학습실 상단에 표시되는 리얼 로즈우드 12프렛 SVG 넥 시각화
    """
    margin_l = 52
    margin_r = 24
    margin_t = 32
    margin_b = 34
    board_w = width - margin_l - margin_r
    board_h = height - margin_t - margin_b
    num_frets = 12

    # 프렛 간격 (실제 기타처럼 고프렛으로 갈수록 미세하게 좁아지는 비율 적용)
    ratios = [0.95 ** i for i in range(num_frets)]
    total_r = sum(ratios)
    fret_x = [margin_l]
    acc = margin_l
    for r in ratios:
        acc += board_w * (r / total_r)
        fret_x.append(acc)

    string_y = [margin_t + i * (board_h / 5) for i in range(6)]  # 위(1번줄 e) -> 아래(6번줄 E)
    display_to_string_idx = [5, 4, 3, 2, 1, 0]
    string_labels = ["1e", "2B", "3G", "4D", "5A", "6E"]

    svg = [f'<svg width="100%" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">']
    svg.append("""
    <defs>
      <linearGradient id="fbWood" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#3B2519"/>
        <stop offset="50%" stop-color="#2A1910"/>
        <stop offset="100%" stop-color="#1E110B"/>
      </linearGradient>
    </defs>
    """)
    # 전체 프레임 & 우드 지판
    svg.append(f'<rect x="2" y="2" width="{width-4}" height="{height-4}" rx="16" fill="#FFFDF9" stroke="#E2D6C5" stroke-width="1.5"/>')
    svg.append(f'<rect x="{margin_l}" y="{margin_t - 10}" width="{board_w}" height="{board_h + 20}" rx="6" fill="url(#fbWood)"/>')

    # 본 너트
    svg.append(f'<rect x="{margin_l - 6}" y="{margin_t - 10}" width="7" height="{board_h + 20}" rx="2" fill="#FBF8F3" stroke="#4A3326" stroke-width="1.2"/>')

    # 프렛 바 & 프렛 번호 & 자개 인레이
    inlay_frets = [3, 5, 7, 9, 12]
    for f in range(1, num_frets + 1):
        x = fret_x[f]
        mid_x = (fret_x[f - 1] + fret_x[f]) / 2
        svg.append(f'<line x1="{x}" y1="{margin_t - 10}" x2="{x}" y2="{margin_t + board_h + 10}" stroke="#C7B8A6" stroke-width="2"/>')
        svg.append(f'<text x="{mid_x}" y="{height - 10}" font-family="Playfair Display, serif" font-size="12" font-weight="700" text-anchor="middle" fill="#6E5849">{f}</text>')

        if f in inlay_frets:
            if f == 12:
                svg.append(f'<circle cx="{mid_x}" cy="{margin_t + board_h*0.3}" r="5.5" fill="#F3ECE1" opacity="0.35"/>')
                svg.append(f'<circle cx="{mid_x}" cy="{margin_t + board_h*0.7}" r="5.5" fill="#F3ECE1" opacity="0.35"/>')
            else:
                svg.append(f'<circle cx="{mid_x}" cy="{margin_t + board_h*0.5}" r="6" fill="#F3ECE1" opacity="0.35"/>')

    # 6개 줄
    widths = [1.0, 1.3, 1.6, 2.0, 2.4, 2.9]
    for row_i, y in enumerate(string_y):
        svg.append(f'<line x1="{margin_l - 6}" y1="{y}" x2="{margin_l + board_w}" y2="{y}" stroke="#E6D2B5" stroke-width="{widths[row_i]}" opacity="0.9"/>')
        svg.append(f'<text x="24" y="{y + 4}" font-family="Playfair Display, serif" font-size="12" font-weight="800" text-anchor="middle" fill="#4A3326">{string_labels[row_i]}</text>')

    # 코드 구성음 & 사용자 선택 음 하이라이트 점
    for row_i, s_idx in enumerate(display_to_string_idx):
        y = string_y[row_i]
        for f in range(13):
            _, pc = get_note_name(s_idx, f)
            cx = (margin_l - 15) if f == 0 else ((fret_x[f - 1] + fret_x[f]) / 2)
            is_sel = (s_idx, f) in selected_positions
            is_tone = pc in target_pitch_classes

            if is_sel:
                svg.append(f'<circle cx="{cx}" cy="{y}" r="11" fill="#C85A17" stroke="#FFFDF9" stroke-width="2"/>')
                svg.append(f'<text x="{cx}" y="{y + 3.8}" font-size="10" font-weight="800" text-anchor="middle" fill="#FFFFFF">{pc}</text>')
            elif is_tone:
                svg.append(f'<circle cx="{cx}" cy="{y}" r="10" fill="#D49A3A" stroke="#231710" stroke-width="1.5"/>')
                svg.append(f'<text x="{cx}" y="{y + 3.5}" font-size="9.5" font-weight="800" text-anchor="middle" fill="#231710">{pc}</text>')

    svg.append('</svg>')
    return "\n".join(svg)

# --- Karplus-Strong 물리 모델링 어쿠스틱 기타 사운드 엔진 ---
OPEN_STRING_FREQS = [82.41, 110.00, 146.83, 196.00, 246.94, 329.63]
NOTE_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
OPEN_MIDI = [40, 45, 50, 55, 59, 64]

def get_note_name(string_idx, fret):
    midi = OPEN_MIDI[string_idx] + fret
    note = NOTE_NAMES_SHARP[midi % 12]
    octave = (midi // 12) - 1
    return f"{note}{octave}", note

def karplus_strong_string(freq, duration=1.6, sample_rate=22050, decay=0.996):
    """실제 기타 현의 공명을 모사하는 Karplus-Strong 물리 모델링 합성"""
    n_samples = int(duration * sample_rate)
    period = max(2, int(round(sample_rate / freq)))
    # 초기 플럭 노이즈 (부드러운 톤을 위해 저역 통과 필터 1회 적용)
    rng = np.random.default_rng(int(freq * 100))
    noise = rng.uniform(-1.0, 1.0, period).astype(np.float32)
    noise = 0.5 * (noise + np.roll(noise, 1))

    out = np.zeros(n_samples, dtype=np.float32)
    buf = noise.copy()
    idx = 0
    for i in range(n_samples):
        out[i] = buf[idx]
        next_idx = (idx + 1) % period
        buf[idx] = decay * 0.5 * (buf[idx] + buf[next_idx])
        idx = next_idx

    # 바디 공명 감쇠 엔벨로프
    t = np.linspace(0, duration, n_samples, endpoint=False)
    out *= np.exp(-1.1 * t)
    return out

def synth_acoustic_strum(freqs, duration=1.6, strum_delay=0.048, sample_rate=22050):
    total_samples = int(sample_rate * (duration + len(freqs) * strum_delay))
    buffer = np.zeros(total_samples, dtype=np.float32)

    for idx, f in enumerate(freqs):
        if f <= 0:
            continue
        start = int(idx * strum_delay * sample_rate)
        tone = karplus_strong_string(f, duration=duration, sample_rate=sample_rate)
        end = min(total_samples, start + len(tone))
        buffer[start:end] += tone[:end - start]

    max_val = np.max(np.abs(buffer))
    if max_val > 0:
        buffer = (buffer / max_val) * 0.88

    pcm = (buffer * 32767).astype(np.int16)
    bio = io.BytesIO()
    with wave.open(bio, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return bio.getvalue()

def generate_chord_audio(frets):
    freqs = [OPEN_STRING_FREQS[s] * (2 ** (fr / 12.0)) for s, fr in enumerate(frets) if fr >= 0]
    return synth_acoustic_strum(freqs, duration=1.65, strum_delay=0.05)

def generate_single_note_audio(string_idx, fret):
    freq = OPEN_STRING_FREQS[string_idx] * (2 ** (fret / 12.0))
    return synth_acoustic_strum([freq], duration=1.2, strum_delay=0.0)

def generate_metronome_bar_audio(bpm, beats=4):
    sr = 22050
    beat_dur = 60.0 / bpm
    total_samples = int(sr * beat_dur * beats)
    buffer = np.zeros(total_samples, dtype=np.float32)

    for b in range(beats):
        start = int(b * beat_dur * sr)
        click_len = int(0.04 * sr)
        t = np.linspace(0, 0.04, click_len, endpoint=False)
        # 우드블록 느낌의 따뜻한 클릭음
        freq = 1046.5 if b == 0 else 784.0
        click = (0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 1.5 * t)) * np.exp(-75 * t)
        end = min(total_samples, start + click_len)
        buffer[start:end] += click[:end - start]

    pcm = (np.clip(buffer, -1.0, 1.0) * 32767).astype(np.int16)
    bio = io.BytesIO()
    with wave.open(bio, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return bio.getvalue()

# ==============================================================================
# 6. 세션 상태 초기화
# ==============================================================================
if "page" not in st.session_state:
    st.session_state.page = "홈"
if "selected_chord" not in st.session_state:
    st.session_state.selected_chord = "C"
if "recent_chords" not in st.session_state:
    st.session_state.recent_chords = ["C", "G", "Am", "F"]
if "fretboard_selected" not in st.session_state:
    st.session_state.fretboard_selected = []
if "last_played_note" not in st.session_state:
    st.session_state.last_played_note = None
if "practice_running" not in st.session_state:
    st.session_state.practice_running = False
if "practice_start_time" not in st.session_state:
    st.session_state.practice_start_time = None
if "practice_step" not in st.session_state:
    st.session_state.practice_step = 0
if "quiz_state" not in st.session_state:
    st.session_state.quiz_state = {
        "difficulty": "초급",
        "q_idx": 0,
        "score": 0,
        "total": 5,
        "answered": False,
        "user_choice": None,
        "questions": []
    }

def navigate_to(page_name, chord_name=None):
    st.session_state.page = page_name
    if chord_name and chord_name in CHORD_DB:
        st.session_state.selected_chord = chord_name
        if chord_name in st.session_state.recent_chords:
            st.session_state.recent_chords.remove(chord_name)
        st.session_state.recent_chords.insert(0, chord_name)
        st.session_state.recent_chords = st.session_state.recent_chords[:6]

# ==============================================================================
# 7. 사이드바 내비게이션
# ==============================================================================
MENU_ITEMS = [
    ("홈", "🏠 매거진 홈"),
    ("기타 코드 도감", "📖 기타 코드 도감"),
    ("기타 지판 학습", "🎸 12프렛 지판 학습"),
    ("코드 연습실", "🎯 코드 연습실"),
    ("코드 퀴즈", "🧩 코드 퀴즈"),
    ("나만의 노래", "🎵 나만의 노래"),
    ("나의 연습 기록", "📊 나의 연습 기록")
]

with st.sidebar:
    st.markdown(f"<div style='text-align:center; padding-top:10px;'>{SVG_BRAND_CREST}</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center; margin:6px 0 0 0; font-size:1.55rem;'>GUITAR LAB</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; font-family:Cormorant Garamond, serif; font-style:italic; color:#7A6354; font-size:0.98rem; margin-bottom:20px;'>Boutique Acoustic Archive</p>", unsafe_allow_html=True)

    for key, label in MENU_ITEMS:
        btn_type = "primary" if st.session_state.page == key else "secondary"
        if st.button(label, key=f"nav_{key}", use_container_width=True, type=btn_type):
            navigate_to(key)
            st.rerun()

    st.markdown("---")
    favs = get_favorites()
    diffs = get_difficult_chords()
    st.markdown(f"""
    <div style="background:#FFFDF9; border:1px solid #E2D6C5; border-radius:12px; padding:12px 14px; font-size:0.86rem;">
        <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
            <span style="color:#7A6354;">⭐ 즐겨찾기 코드</span>
            <b style="color:#C85A17;">{len(favs)}개</b>
        </div>
        <div style="display:flex; justify-content:space-between;">
            <span style="color:#7A6354;">🔥 나만의 어려운 코드</span>
            <b style="color:#231710;">{len(diffs)}개</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# 8. 페이지 1: 매거진 홈
# ==============================================================================
def render_home_page():
    st.markdown(f"""
    <div class="editorial-hero">
        <div>
            <div class="editorial-kicker">VOL. 01 • VINTAGE GUITAR & CHORD ENCYCLOPEDIA</div>
            <h1 class="editorial-headline">GUITAR LAB</h1>
            <div class="editorial-sub">Find Your Sound, Learn Your Chords.</div>
            <p class="editorial-desc">
                정교한 로즈우드 코드 다이어그램과 물리 모델링 어쿠스틱 사운드,
                12프렛 지판 탐색부터 리듬 연습과 퀴즈까지—당신만의 아날로그 기타 스튜디오입니다.
            </p>
        </div>
        <div>{SVG_HERO_GUITAR}</div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🧭 Studio Sections")
    cards = [
        ("기타 코드 도감", "01. CHORD ARCHIVE", "📖 기타 코드 도감", "메이저·마이너·7th·바레 코드 운지법과 구성음, 연습 팁 완벽 가이드"),
        ("기타 지판 학습", "02. FRETBOARD LAB", "🎸 기타 지판 학습", "12프렛 로즈우드 지판 위에서 음계를 탐색하고 리얼 기타 사운드 청취"),
        ("코드 연습실", "03. RHYTHM STUDIO", "🎯 코드 연습실", "비주얼 메트로놈과 인기 코드 진행으로 코드 전환 타이밍 훈련"),
        ("코드 퀴즈", "04. EAR & SIGHT QUIZ", "🧩 코드 퀴즈", "다이어그램과 코드 이름을 매칭하는 초급·중급 객관식 퀴즈"),
        ("나만의 노래", "05. SONGBOOK", "🎵 나만의 노래", "좋아하는 곡의 코드 진행을 아카이빙하고 코드표를 즉시 연결"),
        ("나의 연습 기록", "06. PRACTICE LOGS", "📊 나의 연습 기록", "누적 연습 시간, 최근 7일 통계 그래프, 나만의 어려운 코드 집중 관리")
    ]

    for row_start in range(0, 6, 3):
        cols = st.columns(3)
        for idx, (page_key, kicker, title, desc) in enumerate(cards[row_start:row_start + 3]):
            with cols[idx]:
                st.markdown(f"""
                <div class="boutique-card" style="min-height:148px;">
                    <div class="card-index">{kicker}</div>
                    <h4 style="margin:0 0 8px 0; font-size:1.15rem;">{title}</h4>
                    <p style="font-size:0.88rem; color:#7A6354; margin:0; line-height:1.5;">{desc}</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"{title} 입장 →", key=f"home_card_{page_key}", use_container_width=True):
                    navigate_to(page_key)
                    st.rerun()

    st.markdown("---")

    col1, col2, col3 = st.columns([1.25, 1, 1])

    day_seed = int(datetime.now().strftime("%Y%m%d"))
    chord_keys = list(CHORD_DB.keys())
    today_chord_key = chord_keys[day_seed % len(chord_keys)]
    today_chord = CHORD_DB[today_chord_key]

    with col1:
        st.subheader("✨ Chord of the Day")
        c_left, c_right = st.columns([1, 1.05])
        with c_left:
            st.markdown(render_chord_diagram_svg(today_chord, width=205, height=245), unsafe_allow_html=True)
        with c_right:
            st.markdown(f"<h3 style='margin-top:0;'>{today_chord['name']}</h3>", unsafe_allow_html=True)
            st.caption(today_chord["full_name"])
            st.markdown(f"<span class='pill-copper'>{today_chord['category']}</span> <span class='pill-gold'>{today_chord['difficulty']}</span>", unsafe_allow_html=True)
            st.write("")
            st.write(f"**구성음:** {', '.join(today_chord['notes'])}")
            st.caption(today_chord["description"])
            if st.button("도감에서 자세히 보기", key="home_today_btn", type="primary"):
                navigate_to("기타 코드 도감", today_chord_key)
                st.rerun()

    with col2:
        st.subheader("🕒 최근 학습한 코드")
        recent = st.session_state.recent_chords
        if recent:
            for rc in recent:
                if rc in CHORD_DB:
                    info = CHORD_DB[rc]
                    if st.button(f"🎸 {rc}  |  {info['category']} ({info['difficulty']})", key=f"recent_{rc}", use_container_width=True):
                        navigate_to("기타 코드 도감", rc)
                        st.rerun()
        else:
            st.info("아직 학습한 코드가 없습니다.")

    with col3:
        st.subheader("⭐ 즐겨찾기 & 어려운 코드")
        favs = get_favorites()
        diffs = get_difficult_chords()

        st.markdown("**즐겨찾기 아카이브**")
        if favs:
            f_cols = st.columns(3)
            for idx, fc in enumerate(favs[:6]):
                with f_cols[idx % 3]:
                    if st.button(f"⭐ {fc}", key=f"home_fav_{fc}", use_container_width=True):
                        navigate_to("기타 코드 도감", fc)
                        st.rerun()
        else:
            st.caption("도감에서 자주 쓰는 코드를 즐겨찾기에 등록해 보세요.")

        st.markdown("<div style='margin-top:16px;'><b>🔥 나만의 어려운 코드</b></div>", unsafe_allow_html=True)
        if diffs:
            for dc_name, dc_memo, _ in diffs[:4]:
                short_m = f" · {dc_memo[:10]}.." if len(dc_memo) > 10 else (f" · {dc_memo}" if dc_memo else "")
                if st.button(f"🔥 {dc_name}{short_m}", key=f"home_diff_{dc_name}", use_container_width=True):
                    navigate_to("기타 코드 도감", dc_name)
                    st.rerun()
        else:
            st.caption("연습이 더 필요한 코드를 도감에서 저장해 집중 관리하세요.")

# ==============================================================================
# 9. 페이지 2: 핵심 기능 — 기타 코드 도감
# ==============================================================================
def render_chord_encyclopedia():
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:16px; margin-bottom:14px;">
        {SVG_BRAND_CREST}
        <div>
            <div style="color:#C85A17; font-size:0.78rem; font-weight:700; letter-spacing:2px;">COMPLETE CHORD ENCYCLOPEDIA</div>
            <h1 style="margin:0;">📖 기타 코드 도감</h1>
            <p style="color:#7A6354; margin:2px 0 0 0;">로즈우드 다이어그램과 물리 모델링 어쿠스틱 사운드로 코드를 정확히 익혀보세요.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    f_col1, f_col2, f_col3, f_col4 = st.columns([1.5, 1.4, 1.1, 1.2])
    with f_col1:
        search_q = st.text_input("🔍 코드 이름 검색", placeholder="예: C, Am, G7, Fmaj7, sus4, Bb...")
    with f_col2:
        categories = [
            "전체", "메이저 (Major)", "마이너 (Minor)", "세븐스 (7th)",
            "메이저 7 (Maj7)", "서스펜디드 (sus2/sus4)", "샵/플랫 (# / b)"
        ]
        sel_cat = st.selectbox("📂 코드 종류별 필터", categories)
    with f_col3:
        sel_diff = st.selectbox("🎯 난이도", ["전체", "초급", "중급"])
    with f_col4:
        special_filter = st.selectbox("📌 보관함 필터", ["전체 코드", "⭐ 즐겨찾기만", "🔥 나만의 어려운 코드만"])

    fav_list = get_favorites()
    diff_dict = {row[0]: row[1] for row in get_difficult_chords()}

    filtered_keys = []
    for k, v in CHORD_DB.items():
        if search_q.strip():
            q_low = search_q.strip().lower()
            if q_low not in k.lower() and q_low not in v["full_name"].lower():
                continue
        if sel_cat != "전체" and v["category"] != sel_cat:
            continue
        if sel_diff != "전체" and v["difficulty"] != sel_diff:
            continue
        if special_filter == "⭐ 즐겨찾기만" and k not in fav_list:
            continue
        if special_filter == "🔥 나만의 어려운 코드만" and k not in diff_dict:
            continue
        filtered_keys.append(k)

    st.markdown(f"**검색 결과:** 총 `{len(filtered_keys)}개` 코드")

    if not filtered_keys:
        st.markdown(f"""
        <div class="boutique-card" style="text-align:center; padding:36px;">
            {SVG_EMPTY_PICK}
            <h4>조건에 일치하는 코드가 없습니다.</h4>
            <p style="color:#7A6354;">검색어나 필터 조건을 변경해 다시 찾아보세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    if st.session_state.selected_chord not in filtered_keys:
        st.session_state.selected_chord = filtered_keys[0]

    st.markdown("#### 🎸 코드 인덱스 선택")
    grid_cols = st.columns(8)
    for idx, ck in enumerate(filtered_keys):
        with grid_cols[idx % 8]:
            prefix = "⭐" if ck in fav_list else ("🔥" if ck in diff_dict else "")
            btn_type = "primary" if st.session_state.selected_chord == ck else "secondary"
            if st.button(f"{prefix}{ck}", key=f"enc_btn_{ck}", use_container_width=True, type=btn_type):
                navigate_to("기타 코드 도감", ck)
                st.rerun()

    st.markdown("---")

    cur_key = st.session_state.selected_chord
    chord = CHORD_DB[cur_key]
    is_fav = cur_key in fav_list
    is_diff = cur_key in diff_dict

    left_col, right_col = st.columns([1.05, 1.55])

    with left_col:
        st.markdown(f"""
        <div style="text-align:center;">
            {render_chord_diagram_svg(chord, width=295, height=350)}
        </div>
        """, unsafe_allow_html=True)

        st.caption("🔊 실제 현의 공명을 시뮬레이션한 어쿠스틱 사운드")
        audio_bytes = generate_chord_audio(chord["frets"])
        st.audio(audio_bytes, format="audio/wav")

        b_col1, b_col2 = st.columns(2)
        with b_col1:
            fav_label = "⭐ 즐겨찾기 해제" if is_fav else "☆ 즐겨찾기 추가"
            if st.button(fav_label, key=f"fav_toggle_{cur_key}", use_container_width=True):
                toggle_favorite(cur_key)
                st.rerun()
        with b_col2:
            if is_diff:
                if st.button("🔥 어려운 코드 해제", key=f"diff_del_{cur_key}", use_container_width=True):
                    remove_difficult_chord(cur_key)
                    st.rerun()
            else:
                if st.button("🔥 어려운 코드 등록", key=f"diff_add_{cur_key}", use_container_width=True):
                    save_difficult_chord(cur_key, "집중 연습 필요")
                    st.rerun()

        with st.expander("📝 나만의 어려운 코드 메모 저장", expanded=is_diff):
            default_memo = diff_dict.get(cur_key, "")
            memo_input = st.text_input("어려운 이유나 연습 포인트 메모", value=default_memo, placeholder="예: 1번줄 바레 소리가 안 남, C에서 전환 느림")
            if st.button("나만의 어려운 코드로 저장", key=f"save_memo_{cur_key}", type="primary", use_container_width=True):
                save_difficult_chord(cur_key, memo_input)
                st.success(f"'{cur_key}' 코드가 나만의 어려운 코드 보관함에 저장되었습니다!")
                st.rerun()

    with right_col:
        st.markdown(f"""
        <div class="boutique-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                <h2 style="margin:0; font-size:2.4rem;">{chord['name']} <span style="font-family:'Cormorant Garamond', serif; font-style:italic; font-size:1.4rem; color:#7A6354; font-weight:600;">({chord['full_name']})</span></h2>
                <div>
                    <span class="pill-copper">{chord['category']}</span>
                    <span class="pill-gold">{chord['difficulty']}</span>
                </div>
            </div>
            <p style="margin-top:14px; font-size:1.02rem; line-height:1.65; color:#231710;">{chord['description']}</p>
        </div>
        """, unsafe_allow_html=True)

        m_col1, m_col2 = st.columns(2)
        with m_col1:
            st.markdown("#### 🎼 구성음 (Chord Tones)")
            notes_html = " ".join([f"<span class='pill-espresso' style='margin-right:6px;'>{n}</span>" for n in chord["notes"]])
            st.markdown(notes_html, unsafe_allow_html=True)

        with m_col2:
            st.markdown("#### 🔄 비슷한 대체 코드")
            alt_cols = st.columns(len(chord["alternatives"]))
            for idx, alt in enumerate(chord["alternatives"]):
                clean_alt = alt.split(" ")[0]
                with alt_cols[idx]:
                    if clean_alt in CHORD_DB:
                        if st.button(f"👉 {alt}", key=f"alt_{cur_key}_{idx}", use_container_width=True):
                            navigate_to("기타 코드 도감", clean_alt)
                            st.rerun()
                    else:
                        st.markdown(f"<span class='pill-gold'>{alt}</span>", unsafe_allow_html=True)

        st.markdown("")
        st.markdown("#### 🖐️ 6개 줄 운지 위치 및 손가락 가이드")
        rows = []
        for s_idx in range(6):
            fr = chord["frets"][s_idx]
            fn = chord["fingers"][s_idx]
            if fr == -1:
                fret_str = "✕ 뮤트 (치지 않음)"
                finger_str = "-"
            elif fr == 0:
                fret_str = "○ 개방현 (Open)"
                finger_str = "누르지 않음"
            else:
                fret_str = f"{fr} 프렛"
                finger_str = FINGER_NAMES.get(fn, "-")
            rows.append({
                "줄 번호": STRING_LABELS[s_idx],
                "프렛 위치": fret_str,
                "사용 손가락": finger_str
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

        st.markdown(f"""
        <div class="boutique-card" style="background:linear-gradient(135deg, #FDF7EE 0%, #FAF0E1 100%); border-left:5px solid #C85A17;">
            <h4 style="margin:0 0 6px 0; color:#C85A17;">💡 Luthiers & Teachers Note (연습 주의점)</h4>
            <p style="margin:0; color:#231710; line-height:1.65;">{chord['tip']}</p>
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# 10. 페이지 3: 기타 지판 학습실 (리얼 우드 12프렛 시각화 + 클릭 연주)
# ==============================================================================
def render_fretboard_page():
    st.title("🎸 12프렛 로즈우드 지판 학습실")
    st.markdown("상단의 로즈우드 지판에서 음의 위치를 시각적으로 확인하고, 아래 컨트롤 패널을 눌러 실제 기타 소리를 연주하세요.")

    ctrl1, ctrl2, ctrl3 = st.columns([1.4, 1.2, 1.2])
    with ctrl1:
        highlight_chord = st.selectbox(
            "🎯 코드 구성음 강조 표시",
            ["선택 안 함 (전체 음계 보기)"] + list(CHORD_DB.keys())
        )
    with ctrl2:
        show_all_notes = st.checkbox("모든 프렛 음이름 표시", value=True)
    with ctrl3:
        if st.button("🧹 선택한 지판 초기화", use_container_width=True):
            st.session_state.fretboard_selected = []
            st.session_state.last_played_note = None
            st.rerun()

    target_pitch_classes = set()
    if highlight_chord != "선택 안 함 (전체 음계 보기)":
        raw_notes = CHORD_DB[highlight_chord]["notes"]
        for rn in raw_notes:
            pc = rn.split(" ")[0]
            flat_map = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}
            target_pitch_classes.add(flat_map.get(pc, pc))
        st.info(f"**{highlight_chord} 코드 구성음 강조 중:** {', '.join(raw_notes)} (금색 마커로 표시됩니다)")

    # 상단 고해상도 로즈우드 SVG 지판 렌더링
    st.markdown(render_full_fretboard_svg(st.session_state.fretboard_selected, target_pitch_classes), unsafe_allow_html=True)
    st.write("")

    st.markdown("#### 🎼 인터랙티브 프렛 패드 (클릭 시 즉시 발현)")
    header_cols = st.columns([1.1] + [1] * 13)
    header_cols[0].markdown("**줄 \\ 프렛**")
    for f in range(13):
        dot_mark = " ●" if f in [3, 5, 7, 9] else (" ●●" if f == 12 else "")
        header_cols[f + 1].markdown(f"<div style='text-align:center; font-weight:700; color:#7A6354; font-size:0.85rem;'>{f}fr{dot_mark}</div>", unsafe_allow_html=True)

    display_order = [5, 4, 3, 2, 1, 0]
    string_short = ["6번 E", "5번 A", "4번 D", "3번 G", "2번 B", "1번 e"]

    for s_idx in display_order:
        cols = st.columns([1.1] + [1] * 13)
        cols[0].markdown(f"<div style='padding-top:6px; font-weight:700; font-size:0.88rem;'>{string_short[s_idx]}</div>", unsafe_allow_html=True)
        for f in range(13):
            full_note, pitch_class = get_note_name(s_idx, f)
            is_selected = (s_idx, f) in st.session_state.fretboard_selected
            is_chord_tone = pitch_class in target_pitch_classes

            if is_selected:
                label = f"🔊{pitch_class}"
                b_type = "primary"
            elif is_chord_tone:
                label = f"★{pitch_class}"
                b_type = "primary"
            else:
                label = pitch_class if show_all_notes else "·"
                b_type = "secondary"

            with cols[f + 1]:
                if st.button(label, key=f"fb_{s_idx}_{f}", use_container_width=True, type=b_type):
                    if (s_idx, f) in st.session_state.fretboard_selected:
                        st.session_state.fretboard_selected.remove((s_idx, f))
                    else:
                        st.session_state.fretboard_selected.append((s_idx, f))
                    st.session_state.last_played_note = (s_idx, f, full_note)
                    st.rerun()

    st.markdown("---")

    p_col1, p_col2 = st.columns([1, 1])
    with p_col1:
        st.subheader("🔊 방금 누른 프렛 사운드")
        if st.session_state.last_played_note:
            s_i, fr_i, f_note = st.session_state.last_played_note
            st.success(f"**{STRING_LABELS[s_i]} — {fr_i}프렛** | 음이름: **{f_note}**")
            note_wav = generate_single_note_audio(s_i, fr_i)
            st.audio(note_wav, format="audio/wav", autoplay=True)
        else:
            st.caption("위 지판 패드에서 원하는 프렛을 클릭하면 해당 음의 이름과 어쿠스틱 소리가 재생됩니다.")

    with p_col2:
        st.subheader("🎶 내가 선택한 지판 음 조합")
        if st.session_state.fretboard_selected:
            sel_labels = [f"{STRING_LABELS[s]} {fr}fr ({get_note_name(s, fr)[0]})" for s, fr in st.session_state.fretboard_selected]
            st.write(", ".join(sel_labels))
            if st.button("선택한 음들 화음으로 동시 연주하기 ▶", type="primary"):
                freqs = [OPEN_STRING_FREQS[s] * (2 ** (fr / 12.0)) for s, fr in st.session_state.fretboard_selected]
                combo_wav = synth_acoustic_strum(freqs, duration=1.6, strum_delay=0.045)
                st.audio(combo_wav, format="audio/wav", autoplay=True)
        else:
            st.caption("여러 줄의 프렛을 클릭해 나만의 코드 보이싱을 조합해 볼 수 있습니다.")

# ==============================================================================
# 11. 페이지 4: 코드 연습실 (비주얼 메트로놈 + 코드 진행 + 연습 기록)
# ==============================================================================
PRESET_PROGRESSIONS = {
    "왕도 진행 (C → G → Am → F)": ["C", "G", "Am", "F"],
    "캐논 변형 팝 진행 (G → Em → C → D)": ["G", "Em", "C", "D"],
    "감성 마이너 진행 (Am → F → C → G)": ["Am", "F", "C", "G"],
    "재즈·보사노바 입문 (C → Am7 → Dm7 → G7)": ["C", "Am7", "Dm7", "G7"],
    "초보자 오픈 코드 기초 (Em → Am → D7 → G)": ["Em", "Am", "D7", "G"],
    "바레 코드 극복 코스 (F → G → Em → Am)": ["F", "G", "Em", "Am"]
}

def render_visual_metronome_widget(bpm, beats):
    """브라우저 내장 WebAudio & LED 박자 인디케이터 위젯"""
    interval_ms = int(60000 / bpm)
    dots_html = "".join([f'<div class="beat-dot" id="dot-{i}">{i+1}</div>' for i in range(beats)])
    html_code = f"""
    <div style="background:#231710; color:#FBF8F3; border-radius:14px; padding:14px 18px; border:1px solid #4A3326; font-family:sans-serif;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
        <span style="font-size:0.8rem; color:#D49A3A; font-weight:700; letter-spacing:1.2px;">ANALOG PULSE • {bpm} BPM</span>
        <button id="toggleBtn" onclick="toggleMetro()" style="background:#C85A17; color:white; border:none; border-radius:8px; padding:5px 14px; font-weight:700; cursor:pointer;">▶ 비주얼 박자 켜기</button>
      </div>
      <div style="display:flex; gap:12px; justify-content:center; align-items:center;">
        {dots_html}
      </div>
    </div>
    <style>
      .beat-dot {{
        width: 38px; height: 38px; border-radius: 50%;
        background: #3A2519; color: #9E8775;
        display: flex; align-items: center; justify-content: center;
        font-weight: 800; font-size: 0.95rem; border: 1.5px solid #5C3D2B;
        transition: all 0.08s ease;
      }}
      .beat-dot.active-strong {{
        background: #C85A17; color: #FFFFFF; transform: scale(1.14);
        box-shadow: 0 0 14px #C85A17; border-color: #FFFDF9;
      }}
      .beat-dot.active-weak {{
        background: #D49A3A; color: #231710; transform: scale(1.08);
        box-shadow: 0 0 10px #D49A3A;
      }}
    </style>
    <script>
      let running = false;
      let timer = null;
      let step = 0;
      const beats = {beats};
      const interval = {interval_ms};
      let audioCtx = null;

      function beep(isStrong) {{
        try {{
          if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = 'triangle';
          osc.frequency.value = isStrong ? 1046.5 : 784.0;
          gain.gain.setValueAtTime(0.25, audioCtx.currentTime);
          gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.06);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start();
          osc.stop(audioCtx.currentTime + 0.065);
        }} catch(e) {{}}
      }}

      function tick() {{
        for (let i = 0; i < beats; i++) {{
          const el = document.getElementById('dot-' + i);
          el.classList.remove('active-strong', 'active-weak');
        }}
        const cur = document.getElementById('dot-' + step);
        const isStrong = (step === 0);
        cur.classList.add(isStrong ? 'active-strong' : 'active-weak');
        beep(isStrong);
        step = (step + 1) % beats;
      }}

      function toggleMetro() {{
        const btn = document.getElementById('toggleBtn');
        if (!running) {{
          running = true;
          step = 0;
          btn.innerText = '⏹ 정지';
          btn.style.background = '#7A6354';
          tick();
          timer = setInterval(tick, interval);
        }} else {{
          running = false;
          clearInterval(timer);
          btn.innerText = '▶ 비주얼 박자 켜기';
          btn.style.background = '#C85A17';
          for (let i = 0; i < beats; i++) {{
            document.getElementById('dot-' + i).classList.remove('active-strong', 'active-weak');
          }}
        }}
      }}
    </script>
    """
    components.html(html_code, height=112)

def render_practice_room():
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:16px; margin-bottom:14px;">
        {SVG_SHEET_EMBLEM}
        <div>
            <div style="color:#C85A17; font-size:0.78rem; font-weight:700; letter-spacing:2px;">RHYTHM & CHORD TRANSITION STUDIO</div>
            <h1 style="margin:0;">🎯 코드 연습실</h1>
            <p style="color:#7A6354; margin:2px 0 0 0;">아날로그 펄스 메트로놈에 맞춰 코드 전환을 연습하고 연습 시간을 일지에 기록하세요.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    m_col1, m_col2, m_col3 = st.columns([1.25, 1.2, 1])

    with m_col1:
        st.subheader("⏱️ 아날로그 메트로놈")
        bpm = st.slider("템포 (BPM)", min_value=40, max_value=180, value=80, step=2)
        beats = st.radio("박자", [4, 3], horizontal=True, format_func=lambda x: f"{x}/4 박자")
        render_visual_metronome_widget(bpm, beats)
        with st.expander("🎧 WAV 오디오 마디 루프 열기"):
            metro_wav = generate_metronome_bar_audio(bpm, beats)
            st.audio(metro_wav, format="audio/wav")

    with m_col2:
        st.subheader("🎼 코드 진행 선택")
        mode = st.radio("진행 방식", ["추천 코드 진행 코스", "직접 코드 진행 입력"], horizontal=True)
        if mode == "추천 코드 진행 코스":
            chosen_preset = st.selectbox("연습 코스 선택", list(PRESET_PROGRESSIONS.keys()))
            prog_chords = PRESET_PROGRESSIONS[chosen_preset]
        else:
            custom_str = st.text_input("코드를 쉼표(,) 또는 하이픈(-)으로 구분해 입력", value="C - G - Am - F")
            raw_tokens = [t.strip() for t in custom_str.replace("-", ",").split(",") if t.strip()]
            prog_chords = raw_tokens if raw_tokens else ["C", "G", "Am", "F"]

    with m_col3:
        st.subheader("🕒 연습 타이머 & 기록")
        if not st.session_state.practice_running:
            if st.button("▶ 연습 시작 (타이머 ON)", type="primary", use_container_width=True):
                st.session_state.practice_running = True
                st.session_state.practice_start_time = time.time()
                st.rerun()
        else:
            elapsed_sec = int(time.time() - st.session_state.practice_start_time)
            mins, secs = divmod(elapsed_sec, 60)
            st.metric("현재 연습 경과 시간", f"{mins}분 {secs}초")
            if st.button("⏹ 연습 정지 및 자동 기록", type="primary", use_container_width=True):
                save_mins = max(1, round(elapsed_sec / 60))
                for c in set(prog_chords):
                    if c in CHORD_DB:
                        add_practice_log(c, save_mins, bpm, f"코드 진행 연습 ({' → '.join(prog_chords)})")
                st.session_state.practice_running = False
                st.session_state.practice_start_time = None
                st.success(f"총 {save_mins}분 연습 기록이 저장되었습니다!")
                st.rerun()

        with st.expander("✍️ 수동으로 연습 시간 기록하기"):
            manual_mins = st.number_input("연습 시간(분)", min_value=1, max_value=300, value=15)
            manual_note = st.text_input("연습 메모", value=f"{' → '.join(prog_chords)} 전환 연습")
            if st.button("기록 저장", use_container_width=True):
                valid_chords = [c for c in set(prog_chords) if c in CHORD_DB]
                if not valid_chords:
                    valid_chords = ["C"]
                for c in valid_chords:
                    add_practice_log(c, manual_mins, bpm, manual_note)
                st.success("연습 일지에 성공적으로 기록되었습니다!")

    st.markdown("---")

    st.subheader("🔄 코드 전환 연습 보드")
    step_cols = st.columns([1, 2.2, 1])
    with step_cols[0]:
        if st.button("◀ 이전 코드", use_container_width=True):
            st.session_state.practice_step = (st.session_state.practice_step - 1) % len(prog_chords)
            st.rerun()
    with step_cols[1]:
        cur_step = st.session_state.practice_step % len(prog_chords)
        flow_badges = []
        for idx, pc in enumerate(prog_chords):
            if idx == cur_step:
                flow_badges.append(f"<span class='pill-copper' style='font-size:1.1rem; padding:6px 15px;'>▶ {pc}</span>")
            else:
                flow_badges.append(f"<span class='pill-espresso' style='font-size:0.98rem;'>{pc}</span>")
        st.markdown(f"<div style='text-align:center; padding-top:4px;'>{' → '.join(flow_badges)}</div>", unsafe_allow_html=True)
    with step_cols[2]:
        if st.button("다음 코드 ▶", use_container_width=True, type="primary"):
            st.session_state.practice_step = (st.session_state.practice_step + 1) % len(prog_chords)
            st.rerun()

    st.write("")
    diag_cols = st.columns(min(len(prog_chords), 4))
    for idx, cname in enumerate(prog_chords[:4]):
        with diag_cols[idx]:
            is_active = (idx == (st.session_state.practice_step % len(prog_chords)))
            border_style = "border: 2.5px solid #C85A17; background:#FFFDF9;" if is_active else ""
            st.markdown(f"<div class='boutique-card' style='text-align:center; padding:12px; {border_style}'><h4 style='margin:0;'>{idx+1}. {cname}</h4></div>", unsafe_allow_html=True)
            if cname in CHORD_DB:
                st.markdown(render_chord_diagram_svg(CHORD_DB[cname], width=215, height=260), unsafe_allow_html=True)
                st.audio(generate_chord_audio(CHORD_DB[cname]["frets"]), format="audio/wav")
            else:
                st.warning(f"'{cname}' 코드는 도감에 등록되지 않은 코드입니다.")

# ==============================================================================
# 12. 페이지 5: 기타 코드 퀴즈
# ==============================================================================
def build_quiz_questions(difficulty, num_q=5):
    pool = [k for k, v in CHORD_DB.items() if (difficulty == "전체" or v["difficulty"] == difficulty)]
    if len(pool) < 4:
        pool = list(CHORD_DB.keys())
    selected_targets = random.sample(pool, min(num_q, len(pool)))
    questions = []
    for idx, target in enumerate(selected_targets):
        q_type = "diagram_to_name" if idx % 2 == 0 else "name_to_diagram"
        distractors = random.sample([k for k in CHORD_DB.keys() if k != target], 3)
        options = distractors + [target]
        random.shuffle(options)
        questions.append({
            "type": q_type,
            "target": target,
            "options": options
        })
    return questions

def render_quiz_page():
    st.title("🧩 기타 코드 퀴즈")
    st.markdown("로즈우드 다이어그램과 코드 이름을 매칭하며 눈과 손으로 익힌 코드를 테스트해 보세요!")

    qs = st.session_state.quiz_state

    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        diff_sel = st.selectbox("난이도 선택", ["초급", "중급", "전체"], index=["초급", "중급", "전체"].index(qs["difficulty"]))
    with c2:
        if st.button("🔄 새 퀴즈 시작 / 다시 풀기", type="primary", use_container_width=True):
            st.session_state.quiz_state = {
                "difficulty": diff_sel,
                "q_idx": 0,
                "score": 0,
                "total": 5,
                "answered": False,
                "user_choice": None,
                "questions": build_quiz_questions(diff_sel, 5)
            }
            st.rerun()

    if not qs["questions"] or qs["difficulty"] != diff_sel:
        st.session_state.quiz_state = {
            "difficulty": diff_sel,
            "q_idx": 0,
            "score": 0,
            "total": 5,
            "answered": False,
            "user_choice": None,
            "questions": build_quiz_questions(diff_sel, 5)
        }
        qs = st.session_state.quiz_state

    if qs["q_idx"] >= len(qs["questions"]):
        total = len(qs["questions"])
        score = qs["score"]
        acc = round((score / total) * 100) if total > 0 else 0
        st.markdown(f"""
        <div class="boutique-card" style="text-align:center; padding:40px;">
            <div style="color:#C85A17; font-weight:700; letter-spacing:2px;">QUIZ SESSION COMPLETE</div>
            <h2 style="margin-top:6px;">🎉 퀴즈 완료!</h2>
            <h1 style="color:#C85A17 !important; font-size:3.2rem; margin:10px 0;">{score} / {total}점 ({acc}%)</h1>
            <p style="font-size:1.05rem; color:#7A6354;">
                {"훌륭합니다! 코드 다이어그램을 완벽하게 읽어내고 계시네요." if acc >= 80 else "좋아요! 헷갈렸던 코드는 코드 도감에서 다시 한 번 소리 들어보며 익혀보세요."}
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("다시 풀기 🔁", type="primary"):
            st.session_state.quiz_state["questions"] = []
            st.rerun()
        return

    cur_q = qs["questions"][qs["q_idx"]]
    st.progress((qs["q_idx"]) / len(qs["questions"]), text=f"문제 {qs['q_idx'] + 1} / {len(qs['questions'])}  |  현재 점수: {qs['score']}점")

    target_chord = CHORD_DB[cur_q["target"]]

    if cur_q["type"] == "diagram_to_name":
        st.subheader("Q. 아래 기타 코드 다이어그램이 나타내는 코드 이름은 무엇일까요?")
        q_col1, q_col2 = st.columns([1, 1.3])
        with q_col1:
            st.markdown(render_chord_diagram_svg(target_chord, width=265, height=320), unsafe_allow_html=True)
        with q_col2:
            st.write("보기 중 정답을 선택하세요:")
            for opt in cur_q["options"]:
                opt_info = CHORD_DB[opt]
                if st.button(f"{opt}  ({opt_info['full_name']})", key=f"q_opt_{qs['q_idx']}_{opt}", disabled=qs["answered"], use_container_width=True):
                    qs["answered"] = True
                    qs["user_choice"] = opt
                    if opt == cur_q["target"]:
                        qs["score"] += 1
                    st.rerun()
    else:
        st.subheader(f"Q. 다음 중 '{cur_q['target']} ({target_chord['full_name']})' 코드의 올바른 운지법은?")
        opt_cols = st.columns(4)
        for idx, opt in enumerate(cur_q["options"]):
            with opt_cols[idx]:
                st.markdown(f"**보기 {idx + 1}**")
                st.markdown(render_chord_diagram_svg(CHORD_DB[opt], width=205, height=250), unsafe_allow_html=True)
                if st.button(f"보기 {idx + 1} 선택", key=f"q_diag_{qs['q_idx']}_{opt}", disabled=qs["answered"], use_container_width=True):
                    qs["answered"] = True
                    qs["user_choice"] = opt
                    if opt == cur_q["target"]:
                        qs["score"] += 1
                    st.rerun()

    if qs["answered"]:
        if qs["user_choice"] == cur_q["target"]:
            st.success(f"⭕ 정답입니다! **{cur_q['target']}** ({target_chord['full_name']}) — 구성음: {', '.join(target_chord['notes'])}")
        else:
            st.error(f"❌ 오답입니다. 선택하신 답은 **{qs['user_choice']}**, 정답은 **{cur_q['target']} ({target_chord['full_name']})** 입니다.")
            st.info(f"💡 **팁:** {target_chord['tip']}")

        if st.button("다음 문제로 이동 →", type="primary"):
            qs["q_idx"] += 1
            qs["answered"] = False
            qs["user_choice"] = None
            st.rerun()

# ==============================================================================
# 13. 페이지 6: 나만의 노래 연습실
# ==============================================================================
def render_my_songs_page():
    st.title("🎵 나만의 노래 연습실")
    st.markdown("연습하고 싶은 곡의 코드 진행을 저장하고, 곡에 쓰인 코드를 클릭해 바로 운지법을 확인하세요.")

    with st.expander("➕ 새 연습곡 추가하기", expanded=True):
        s_c1, s_c2 = st.columns(2)
        with s_c1:
            song_title = st.text_input("노래 제목", placeholder="예: 봄날, Let It Be, 밤편지")
            song_prog = st.text_input("코드 진행 (쉼표 또는 - 로 구분)", placeholder="예: C - G - Am - F")
        with s_c2:
            song_artist = st.text_input("가수 / 아티스트", placeholder="예: The Beatles, 아이유")
            sub_c1, sub_c2 = st.columns(2)
            with sub_c1:
                song_bpm = st.number_input("목표 BPM", min_value=40, max_value=220, value=90)
            with sub_c2:
                song_diff = st.selectbox("곡 난이도", ["초급", "중급", "고급"])

        if st.button("연습곡 저장하기", type="primary"):
            if not song_title.strip() or not song_prog.strip():
                st.warning("노래 제목과 코드 진행을 입력해 주세요.")
            else:
                add_song(song_title.strip(), song_artist.strip() or "Unknown", song_prog.strip(), song_bpm, song_diff)
                st.success(f"'{song_title}' 곡이 연습실에 등록되었습니다!")
                st.rerun()

    st.markdown("---")
    songs_df = get_songs()

    if songs_df.empty:
        st.markdown(f"""
        <div class="boutique-card" style="text-align:center; padding:36px;">
            {SVG_EMPTY_PICK}
            <h4>아직 등록된 연습곡이 없습니다.</h4>
            <p style="color:#7A6354;">위 입력창에서 좋아하는 곡의 코드 진행을 추가해 보세요!</p>
        </div>
        """, unsafe_allow_html=True)
        return

    for _, row in songs_df.iterrows():
        is_done = row["completed"] == 1
        status_badge = "<span class='pill-copper'>✅ 연습 완료</span>" if is_done else "<span class='pill-gold'>🎸 연습 중</span>"
        st.markdown(f"""
        <div class="boutique-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                <div>
                    <h3 style="margin:0;">{row['title']} <span style="font-family:'Cormorant Garamond', serif; font-style:italic; font-size:1.15rem; color:#7A6354; font-weight:600;">— {row['artist']}</span></h3>
                    <p style="margin:6px 0 0 0; color:#7A6354; font-size:0.88rem;">BPM: <b>{row['bpm']}</b> • 난이도: <b>{row['difficulty']}</b> • 등록일: {row['created_at']}</p>
                </div>
                <div>{status_badge}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        tokens = [t.strip() for t in str(row["progression"]).replace("-", ",").split(",") if t.strip()]
        c_cols = st.columns(min(len(tokens) + 2, 8))
        for idx, tok in enumerate(tokens[:6]):
            with c_cols[idx]:
                if tok in CHORD_DB:
                    if st.button(f"📖 {tok}", key=f"song_{row['id']}_ch_{idx}_{tok}", use_container_width=True):
                        navigate_to("기타 코드 도감", tok)
                        st.rerun()
                else:
                    st.button(tok, key=f"song_{row['id']}_raw_{idx}", disabled=True, use_container_width=True)

        act_c1, act_c2, _ = st.columns([1.2, 1, 3])
        with act_c1:
            done_text = "↩ 연습 중으로 변경" if is_done else "✅ 연습 완료 표시"
            if st.button(done_text, key=f"song_done_{row['id']}", use_container_width=True):
                toggle_song_complete(row["id"], row["completed"])
                st.rerun()
        with act_c2:
            if st.button("🗑️ 삭제", key=f"song_del_{row['id']}", use_container_width=True):
                delete_song(row["id"])
                st.rerun()

# ==============================================================================
# 14. 페이지 7: 나의 연습 기록 & 어려운 코드 관리
# ==============================================================================
def render_practice_history_page():
    st.title("📊 나의 연습 기록")
    st.markdown("SQLite에 저장된 누적 연습 데이터와 집중 연습이 필요한 어려운 코드를 한눈에 확인하세요.")

    logs_df = get_practice_logs()
    diffs = get_difficult_chords()

    total_mins = int(logs_df["duration_minutes"].sum()) if not logs_df.empty else 0
    unique_chords = int(logs_df["chord_name"].nunique()) if not logs_df.empty else 0
    most_practiced = logs_df["chord_name"].mode()[0] if not logs_df.empty else "-"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("⏱️ 총 누적 연습 시간", f"{total_mins}분")
    k2.metric("🎸 학습한 코드 종류", f"{unique_chords}개")
    k3.metric("🏆 가장 많이 연습한 코드", most_practiced)
    k4.metric("🔥 등록된 어려운 코드", f"{len(diffs)}개")

    st.markdown("---")

    st.subheader("🔥 나만의 어려운 코드 보관함")
    if diffs:
        d_cols = st.columns(min(len(diffs), 4))
        for idx, (dc_name, dc_memo, dc_date) in enumerate(diffs):
            with d_cols[idx % 4]:
                st.markdown(f"""
                <div class="boutique-card" style="border-left:4px solid #C85A17;">
                    <h4 style="margin:0;">{dc_name}</h4>
                    <p style="font-size:0.86rem; color:#7A6354; margin:6px 0;">{dc_memo or '메모 없음'}</p>
                    <span style="font-size:0.75rem; color:#9A8473;">등록일: {dc_date[:10]}</span>
                </div>
                """, unsafe_allow_html=True)
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("도감 보기", key=f"hist_go_{dc_name}", use_container_width=True):
                        navigate_to("기타 코드 도감", dc_name)
                        st.rerun()
                with b2:
                    if st.button("해제", key=f"hist_rm_{dc_name}", use_container_width=True):
                        remove_difficult_chord(dc_name)
                        st.rerun()
    else:
        st.caption("아직 어려운 코드로 등록된 항목이 없습니다. 코드 도감에서 어려운 코드를 등록해 보세요.")

    st.markdown("---")

    if logs_df.empty:
        st.markdown(f"""
        <div class="boutique-card" style="text-align:center; padding:36px;">
            {SVG_EMPTY_PICK}
            <h4>아직 저장된 연습 일지가 없습니다.</h4>
            <p style="color:#7A6354;">[코드 연습실]에서 타이머를 켜거나 연습 시간을 기록하면 통계 그래프가 자동으로 생성됩니다!</p>
        </div>
        """, unsafe_allow_html=True)
        return

    g_col1, g_col2 = st.columns(2)

    with g_col1:
        st.subheader("📅 최근 7일 연습 시간 (분)")
        today = datetime.now().date()
        last_7_days = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
        daily_sum = logs_df.groupby("practice_date")["duration_minutes"].sum().to_dict()
        chart_df = pd.DataFrame({
            "날짜": [d[5:] for d in last_7_days],
            "연습 시간(분)": [daily_sum.get(d, 0) for d in last_7_days]
        }).set_index("날짜")
        st.bar_chart(chart_df, color="#C85A17")

    with g_col2:
        st.subheader("🎸 코드별 누적 연습 시간 (분)")
        chord_sum = logs_df.groupby("chord_name")["duration_minutes"].sum().sort_values(ascending=False).head(10)
        chord_chart_df = pd.DataFrame({"연습 시간(분)": chord_sum})
        st.bar_chart(chord_chart_df, color="#D49A3A")

    st.subheader("📒 날짜별 상세 연습 일지")
    display_df = logs_df[["practice_date", "chord_name", "duration_minutes", "bpm", "notes"]].rename(columns={
        "practice_date": "연습 날짜",
        "chord_name": "연습 코드",
        "duration_minutes": "시간(분)",
        "bpm": "BPM",
        "notes": "연습 메모"
    })
    st.dataframe(display_df, hide_index=True, use_container_width=True)

# ==============================================================================
# 15. 메인 라우터 실행
# ==============================================================================
page = st.session_state.page

if page == "홈":
    render_home_page()
elif page == "기타 코드 도감":
    render_chord_encyclopedia()
elif page == "기타 지판 학습":
    render_fretboard_page()
elif page == "코드 연습실":
    render_practice_room()
elif page == "코드 퀴즈":
    render_quiz_page()
elif page == "나만의 노래":
    render_my_songs_page()
elif page == "나의 연습 기록":
    render_practice_history_page()
