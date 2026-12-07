import os
import re
import io
import json
import math
import time
import base64
import sqlite3
import tempfile
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

import cv2
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# 선택적 오디오/유튜브 라이브러리 안전 임포트
try:
    import librosa
    LIBROSA_AVAILABLE = True
except Exception:
    LIBROSA_AVAILABLE = False

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    YT_TRANSCRIPT_AVAILABLE = True
except Exception:
    YT_TRANSCRIPT_AVAILABLE = False

# ==============================================================================
# 1. 페이지 설정 및 프리미엄 음악 스튜디오 테마 CSS
# ==============================================================================
st.set_page_config(
    page_title="GUITAR LAB | AI 기타 학습 스튜디오",
    page_icon="🎸",
    layout="wide",
    initial_sidebar_state="expanded",
)

STUDIO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --bg-dark: #120E0B;
    --bg-card: #1E1713;
    --bg-card-hover: #281F19;
    --wood-deep: #3B2416;
    --wood-warm: #5C3A21;
    --beige-light: #F3E9DC;
    --beige-muted: #CBBBA6;
    --amber-glow: #F59E0B;
    --amber-bright: #FBBF24;
    --emerald-ok: #10B981;
    --border-wood: #4A3222;
}

html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
    background-color: var(--bg-dark);
    color: var(--beige-light);
}

.stApp {
    background: radial-gradient(circle at top right, #261911 0%, #120E0B 55%, #0D0A08 100%);
}

/* 사이드바 스타일 */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1B130E 0%, #120C09 100%);
    border-right: 1px solid var(--border-wood);
}

section[data-testid="stSidebar"] .stRadio > label {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: var(--amber-bright) !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: rgba(59, 36, 22, 0.35);
    border: 1px solid rgba(92, 58, 33, 0.45);
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 6px;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: rgba(245, 158, 11, 0.18);
    border-color: var(--amber-glow);
    transform: translateX(3px);
}

/* 카드 컨테이너 */
.studio-card {
    background: linear-gradient(145deg, #211813 0%, #18110D 100%);
    border: 1px solid var(--border-wood);
    border-radius: 14px;
    padding: 20px 22px;
    margin-bottom: 16px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
}

.studio-hero {
    background: linear-gradient(125deg, #3B2416 0%, #24160E 55%, #160F0B 100%);
    border: 1px solid #6E472B;
    border-radius: 16px;
    padding: 26px 30px;
    margin-bottom: 22px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
}

.studio-badge {
    display: inline-block;
    background: rgba(245, 158, 11, 0.2);
    color: var(--amber-bright);
    border: 1px solid var(--amber-glow);
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.8rem;
    font-weight: 700;
    margin-bottom: 8px;
}

/* 활성 코드 타임라인 칩 */
.chord-pill {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: #231914;
    border: 1px solid #4A3222;
    border-radius: 12px;
    padding: 10px 16px;
    margin: 4px;
    min-width: 82px;
    transition: all 0.25s ease;
}

.chord-pill.active {
    background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
    color: #120E0B;
    border-color: #FEF3C7;
    transform: scale(1.07);
    box-shadow: 0 0 18px rgba(245, 158, 11, 0.55);
}

.chord-pill .time-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    opacity: 0.85;
}

.chord-pill .chord-name {
    font-size: 1.25rem;
    font-weight: 900;
}

/* 버튼 강조 */
.stButton > button {
    background: linear-gradient(135deg, #5C3A21 0%, #3B2416 100%);
    color: #F3E9DC;
    border: 1px solid #855836;
    border-radius: 10px;
    font-weight: 700;
    padding: 0.5rem 1.1rem;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #F59E0B 0%, #B45309 100%);
    color: #120E0B;
    border-color: #FDE68A;
}

/* 타브 악보 박스 */
.tab-viewer {
    font-family: 'JetBrains Mono', monospace;
    background: #140F0C;
    color: #FDE68A;
    border: 1px solid #5C3A21;
    border-radius: 12px;
    padding: 18px;
    overflow-x: auto;
    line-height: 1.55;
    font-size: 0.92rem;
    white-space: pre;
}

/* 메트릭 카드 */
div[data-testid="stMetric"] {
    background: #1E1713;
    border: 1px solid #4A3222;
    border-radius: 12px;
    padding: 14px 16px;
}

div[data-testid="stMetricValue"] {
    color: #FBBF24 !important;
    font-weight: 900 !important;
}
</style>
"""
st.markdown(STUDIO_CSS, unsafe_allow_html=True)

# ==============================================================================
# 2. 데이터베이스 (SQLite 영구 저장소) 초기화 및 헬퍼
# ==============================================================================
DB_PATH = "guitar_lab.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS practice_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            practice_date TEXT NOT NULL,
            minutes INTEGER NOT NULL,
            chord_name TEXT NOT NULL,
            activity_type TEXT NOT NULL,
            difficulty_felt TEXT DEFAULT '보통'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS user_songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            progression TEXT NOT NULL,
            bpm INTEGER NOT NULL,
            difficulty TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    # 초기 샘플 데이터가 비어있을 경우 기본 곡 2곡 등록
    cur.execute("SELECT COUNT(*) FROM user_songs")
    if cur.fetchone()[0] == 0:
        sample_songs = [
            ("Stand By Me (입문 스트로크)", "Ben E. King", "G - Em - C - D", 118, "초급", 0, datetime.now().strftime("%Y-%m-%d")),
            ("Let It Be (기본 코드 진행)", "The Beatles", "C - G - Am - F", 76, "초급", 1, datetime.now().strftime("%Y-%m-%d")),
            ("벚꽃 엔딩 (셔플 리듬)", "버스커 버스커", "G - Em7 - Am7 - D7", 104, "초중급", 0, datetime.now().strftime("%Y-%m-%d")),
        ]
        cur.executemany(
            "INSERT INTO user_songs (title, artist, progression, bpm, difficulty, completed, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            sample_songs,
        )
    conn.commit()
    conn.close()


def log_practice(minutes: int, chord_name: str, activity_type: str, difficulty_felt: str = "보통"):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    today_str = datetime.now().strftime("%Y-%m-%d")
    cur.execute(
        "INSERT INTO practice_logs (practice_date, minutes, chord_name, activity_type, difficulty_felt) VALUES (?, ?, ?, ?, ?)",
        (today_str, max(1, int(minutes)), chord_name, activity_type, difficulty_felt),
    )
    conn.commit()
    conn.close()


def fetch_practice_df() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM practice_logs ORDER BY id DESC", conn)
    conn.close()
    return df


def fetch_songs_df() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM user_songs ORDER BY id DESC", conn)
    conn.close()
    return df


def add_user_song(title: str, artist: str, progression: str, bpm: int, difficulty: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO user_songs (title, artist, progression, bpm, difficulty, completed, created_at) VALUES (?, ?, ?, ?, ?, 0, ?)",
        (title.strip(), artist.strip() or "미상", progression.strip(), int(bpm), difficulty, datetime.now().strftime("%Y-%m-%d")),
    )
    conn.commit()
    conn.close()


def toggle_song_complete(song_id: int, current_status: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE user_songs SET completed = ? WHERE id = ?", (0 if current_status else 1, int(song_id)))
    conn.commit()
    conn.close()


def delete_user_song(song_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM user_songs WHERE id = ?", (int(song_id),))
    conn.commit()
    conn.close()


init_db()

# ==============================================================================
# 3. 기타 코드 데이터베이스 및 음악 이론 엔진
# ==============================================================================
# frets 배열 순서: [6번줄(Low E), 5번줄(A), 4번줄(D), 3번줄(G), 2번줄(B), 1번줄(High E)]
# -1: 뮤트(X), 0: 개방현(0), 1~12: 누르는 프렛 번호
# fingers 배열 순서: 동일 6개 줄, 0: 안 누름, 1: 검지, 2: 중지, 3: 약지, 4: 새끼손가락
CHORD_DB = {
    "C": {
        "full_name": "C Major (C 메이저)",
        "frets": [-1, 3, 2, 0, 1, 0],
        "fingers": [0, 3, 2, 0, 1, 0],
        "notes": ["C", "E", "G"],
        "difficulty": "초급",
        "alternatives": ["Cmaj7", "Cadd9", "Am"],
        "tips": "6번줄은 엄지로 살짝 닿게 하여 뮤트하고, 1번줄 개방현 소리가 2번줄 약지에 닿아 막히지 않도록 손가락을 세워 잡으세요.",
    },
    "D": {
        "full_name": "D Major (D 메이저)",
        "frets": [-1, -1, 0, 2, 3, 2],
        "fingers": [0, 0, 0, 1, 3, 2],
        "notes": ["D", "F#", "A"],
        "difficulty": "초급",
        "alternatives": ["Dsus4", "Dsus2", "Dmaj7"],
        "tips": "5번·6번줄은 치지 않고 4번줄부터 아래로 스트로크합니다. 3번 약지가 1번줄을 건드리지 않게 주의하세요.",
    },
    "E": {
        "full_name": "E Major (E 메이저)",
        "frets": [0, 2, 2, 1, 0, 0],
        "fingers": [0, 2, 3, 1, 0, 0],
        "notes": ["E", "G#", "B"],
        "difficulty": "초급",
        "alternatives": ["Em", "E7", "Emaj7"],
        "tips": "6개 줄을 모두 시원하게 울릴 수 있는 코드입니다. Em 코드 모양에서 3번줄 1프렛에 검지만 추가하면 됩니다.",
    },
    "F": {
        "full_name": "F Major (F 메이저 - 바레)",
        "frets": [1, 3, 3, 2, 1, 1],
        "fingers": [1, 3, 4, 2, 1, 1],
        "notes": ["F", "A", "C"],
        "difficulty": "중급",
        "alternatives": ["Fmaj7", "Dm7", "C"],
        "tips": "초보자의 첫 번째 관문인 바레 코드입니다. 검지 옆날로 1프렛 전체를 누르고 엄지는 넥 뒤 중앙에 위치시켜 지렛대 힘을 활용하세요.",
    },
    "G": {
        "full_name": "G Major (G 메이저)",
        "frets": [3, 2, 0, 0, 0, 3],
        "fingers": [2, 1, 0, 0, 0, 3],
        "notes": ["G", "B", "D"],
        "difficulty": "초급",
        "alternatives": ["G6", "G7", "Em"],
        "tips": "중지(6번줄 3프렛)와 검지(5번줄 2프렛)를 먼저 위치시킨 뒤 약지(또는 새끼손가락)로 1번줄 3프렛을 누르면 안정적입니다.",
    },
    "A": {
        "full_name": "A Major (A 메이저)",
        "frets": [-1, 0, 2, 2, 2, 0],
        "fingers": [0, 0, 1, 2, 3, 0],
        "notes": ["A", "C#", "E"],
        "difficulty": "초급",
        "alternatives": ["Asus2", "Asus4", "A7"],
        "tips": "2프렛 한 칸에 세 손가락이 모이므로 손가락 끝을 세워 1번줄 개방현이 울리도록 공간을 확보하세요.",
    },
    "B": {
        "full_name": "B Major (B 메이저 - 바레)",
        "frets": [-1, 2, 4, 4, 4, 2],
        "fingers": [0, 1, 2, 3, 4, 1],
        "notes": ["B", "D#", "F#"],
        "difficulty": "중급",
        "alternatives": ["B7", "Bsus4", "G#m"],
        "tips": "검지로 2프렛(1~5번줄)을 바레로 잡고, 4프렛의 4·3·2번줄을 약지 하나로 눕혀 잡는 방식도 많이 쓰입니다.",
    },
    "Cm": {
        "full_name": "C Minor (C 마이너)",
        "frets": [-1, 3, 5, 5, 4, 3],
        "fingers": [0, 1, 3, 4, 2, 1],
        "notes": ["C", "D#", "G"],
        "difficulty": "중급",
        "alternatives": ["Cm7", "Ab", "Fm"],
        "tips": "Am 코드 모양을 그대로 3프렛으로 평행 이동한 바레 코드입니다. 6번줄은 검지 끝으로 살짝 뮤트하세요.",
    },
    "Dm": {
        "full_name": "D Minor (D 마이너)",
        "frets": [-1, -1, 0, 2, 3, 1],
        "fingers": [0, 0, 0, 2, 3, 1],
        "notes": ["D", "F", "A"],
        "difficulty": "초급",
        "alternatives": ["Dm7", "F", "Bb"],
        "tips": "4번줄 개방현이 근음(D)입니다. 1번줄 1프렛 검지가 다른 줄을 건드리지 않게 손목을 약간 앞으로 내밀어 보세요.",
    },
    "Em": {
        "full_name": "E Minor (E 마이너)",
        "frets": [0, 2, 2, 0, 0, 0],
        "fingers": [0, 2, 3, 0, 0, 0],
        "notes": ["E", "G", "B"],
        "difficulty": "초급",
        "alternatives": ["Em7", "G", "C"],
        "tips": "기타에서 가장 배우기 쉬운 기본 코드입니다. 중지와 약지로 5·4번줄 2프렛을 누르고 6줄 모두 연주합니다.",
    },
    "Fm": {
        "full_name": "F Minor (F 마이너)",
        "frets": [1, 3, 3, 1, 1, 1],
        "fingers": [1, 3, 4, 1, 1, 1],
        "notes": ["F", "G#", "C"],
        "difficulty": "중급",
        "alternatives": ["Fm7", "Db", "Ab"],
        "tips": "F 메이저에서 중지(3번줄 2프렛)만 떼면 됩니다. 중지로 검지 위를 살짝 눌러 바레 힘을 보강할 수 있습니다.",
    },
    "Gm": {
        "full_name": "G Minor (G 마이너)",
        "frets": [3, 5, 5, 3, 3, 3],
        "fingers": [1, 3, 4, 1, 1, 1],
        "notes": ["G", "A#", "D"],
        "difficulty": "중급",
        "alternatives": ["Gm7", "Bb", "Eb"],
        "tips": "Fm 바레 코드를 그대로 3프렛으로 이동한 형태입니다. 3번줄 3프렛 소리가 깔끔하게 나는지 한 줄씩 확인하세요.",
    },
    "Am": {
        "full_name": "A Minor (A 마이너)",
        "frets": [-1, 0, 2, 2, 1, 0],
        "fingers": [0, 0, 2, 3, 1, 0],
        "notes": ["A", "C", "E"],
        "difficulty": "초급",
        "alternatives": ["Am7", "C", "Fmaj7"],
        "tips": "E 메이저와 손가락 모양이 완전히 같고 한 줄씩 아래로 내린 형태입니다. 6번줄은 뮤트하고 5번줄부터 연주합니다.",
    },
    "Bm": {
        "full_name": "B Minor (B 마이너)",
        "frets": [-1, 2, 4, 4, 3, 2],
        "fingers": [0, 1, 3, 4, 2, 1],
        "notes": ["B", "D", "F#"],
        "difficulty": "중급",
        "alternatives": ["Bm7", "D", "G"],
        "tips": "2프렛 바레 코드입니다. 처음엔 6번줄을 제외한 약식(x-x-4-4-3-2)으로 연습한 뒤 바레로 확장하면 훨씬 수월합니다.",
    },
    "C7": {
        "full_name": "C Dominant 7 (C 세븐)",
        "frets": [-1, 3, 2, 3, 1, 0],
        "fingers": [0, 3, 2, 4, 1, 0],
        "notes": ["C", "E", "G", "Bb"],
        "difficulty": "초중급",
        "alternatives": ["C", "C9", "F"],
        "tips": "기본 C 코드에 새끼손가락으로 3번줄 3프렛(Bb)만 추가하면 블루지하고 긴장감 있는 C7 사운드가 완성됩니다.",
    },
    "D7": {
        "full_name": "D Dominant 7 (D 세븐)",
        "frets": [-1, -1, 0, 2, 1, 2],
        "fingers": [0, 0, 0, 2, 1, 3],
        "notes": ["D", "F#", "A", "C"],
        "difficulty": "초급",
        "alternatives": ["D", "G", "Am7"],
        "tips": "D 코드와 삼각형 방향이 반대입니다. 검지가 2번줄 1프렛을 기준으로 중심을 잡아줍니다.",
    },
    "E7": {
        "full_name": "E Dominant 7 (E 세븐)",
        "frets": [0, 2, 0, 1, 0, 0],
        "fingers": [0, 2, 0, 1, 0, 0],
        "notes": ["E", "G#", "B", "D"],
        "difficulty": "초급",
        "alternatives": ["E", "Em7", "A"],
        "tips": "E 코드에서 약지(4번줄 2프렛)만 떼어 개방현 D음을 울려주면 됩니다.",
    },
    "G7": {
        "full_name": "G Dominant 7 (G 세븐)",
        "frets": [3, 2, 0, 0, 0, 1],
        "fingers": [3, 2, 0, 0, 0, 1],
        "notes": ["G", "B", "D", "F"],
        "difficulty": "초급",
        "alternatives": ["G", "C", "Dm7"],
        "tips": "C 코드와 손가락 이동 동선이 매우 비슷해 C ↔ G7 전환 연습에 최적입니다.",
    },
    "A7": {
        "full_name": "A Dominant 7 (A 세븐)",
        "frets": [-1, 0, 2, 0, 2, 0],
        "fingers": [0, 0, 2, 0, 3, 0],
        "notes": ["A", "C#", "E", "G"],
        "difficulty": "초급",
        "alternatives": ["A", "Asus4", "D"],
        "tips": "4번줄과 2번줄의 2프렛만 누르고 3번줄 개방현(G)을 울려 시원한 울림을 만듭니다.",
    },
    "Cmaj7": {
        "full_name": "C Major 7 (C 메이저 세븐)",
        "frets": [-1, 3, 2, 0, 0, 0],
        "fingers": [0, 3, 2, 0, 0, 0],
        "notes": ["C", "E", "G", "B"],
        "difficulty": "초급",
        "alternatives": ["C", "Am7", "Fmaj7"],
        "tips": "C 코드에서 검지만 떼면 몽환적이고 세련된 발라드 사운드의 Cmaj7이 됩니다.",
    },
    "Dmaj7": {
        "full_name": "D Major 7 (D 메이저 세븐)",
        "frets": [-1, -1, 0, 2, 2, 2],
        "fingers": [0, 0, 0, 1, 2, 3],
        "notes": ["D", "F#", "A", "C#"],
        "difficulty": "초급",
        "alternatives": ["D", "Bm7", "Gmaj7"],
        "tips": "검지 하나로 1·2·3번줄 2프렛을 살짝 눕혀 잡으면 코드 전환이 훨씬 빨라집니다.",
    },
    "Fmaj7": {
        "full_name": "F Major 7 (F 메이저 세븐)",
        "frets": [-1, -1, 3, 2, 1, 0],
        "fingers": [0, 0, 3, 2, 1, 0],
        "notes": ["F", "A", "C", "E"],
        "difficulty": "초급",
        "alternatives": ["F", "Dm7", "Am"],
        "tips": "바레 F 코드가 어려운 초보자가 C 코드에서 약지·중지만 한 줄씩 내려 바로 대체할 수 있는 효자 코드입니다.",
    },
    "Am7": {
        "full_name": "A Minor 7 (A 마이너 세븐)",
        "frets": [-1, 0, 2, 0, 1, 0],
        "fingers": [0, 0, 2, 0, 1, 0],
        "notes": ["A", "C", "E", "G"],
        "difficulty": "초급",
        "alternatives": ["Am", "C", "Fmaj7"],
        "tips": "Am 코드에서 약지(3번줄 2프렛)만 떼어 개방현 G음을 더해줍니다.",
    },
    "Em7": {
        "full_name": "E Minor 7 (E 마이너 세븐)",
        "frets": [0, 2, 2, 0, 3, 0],
        "fingers": [0, 1, 2, 0, 3, 0],
        "notes": ["E", "G", "B", "D"],
        "difficulty": "초급",
        "alternatives": ["Em", "G", "Cadd9"],
        "tips": "Em 코드에 2번줄 3프렛(D)을 더해 풍성한 어쿠스틱 팝 사운드를 냅니다.",
    },
    "Csus2": {
        "full_name": "C Suspended 2 (C 서스포)",
        "frets": [-1, 3, 0, 0, 1, 0],
        "fingers": [0, 3, 0, 0, 1, 0],
        "notes": ["C", "D", "G"],
        "difficulty": "초급",
        "alternatives": ["C", "Cmaj7", "G"],
        "tips": "3음(E) 대신 2음(D, 4번줄 개방현)을 울려 맑고 열린 느낌을 줍니다.",
    },
    "Csus4": {
        "full_name": "C Suspended 4 (C 서스포)",
        "frets": [-1, 3, 3, 0, 1, 0],
        "fingers": [0, 3, 4, 0, 1, 0],
        "notes": ["C", "F", "G"],
        "difficulty": "초중급",
        "alternatives": ["C", "F", "G7"],
        "tips": "C 코드 상태에서 새끼손가락으로 4번줄 3프렛을 눌러 Csus4 → C 해결 진행을 연습해 보세요.",
    },
    "Dsus4": {
        "full_name": "D Suspended 4 (D 서스포)",
        "frets": [-1, -1, 0, 2, 3, 3],
        "fingers": [0, 0, 0, 1, 3, 4],
        "notes": ["D", "G", "A"],
        "difficulty": "초급",
        "alternatives": ["D", "Dsus2", "G"],
        "tips": "D 코드를 잡은 상태에서 새끼손가락으로 1번줄 3프렛만 추가하면 됩니다. 어쿠스틱 반주의 필수 장식 코드입니다.",
    },
    "F#m": {
        "full_name": "F# Minor (F샵 마이너)",
        "frets": [2, 4, 4, 2, 2, 2],
        "fingers": [1, 3, 4, 1, 1, 1],
        "notes": ["F#", "A", "C#"],
        "difficulty": "중급",
        "alternatives": ["F#m7", "A", "Dmaj7"],
        "tips": "A 키 곡에서 매우 자주 등장하는 2프렛 바레 코드입니다. 검지를 살짝 바깥쪽으로 굴려 뼈 부분으로 줄을 누르면 힘이 덜 듭니다.",
    },
    "C#m": {
        "full_name": "C# Minor (C샵 마이너)",
        "frets": [-1, 4, 6, 6, 5, 4],
        "fingers": [0, 1, 3, 4, 2, 1],
        "notes": ["C#", "E", "G#"],
        "difficulty": "중급",
        "alternatives": ["C#m7", "E", "A"],
        "tips": "E 키 곡의 대표 단조 코드입니다. 4프렛에서 5번줄부터 1번줄까지 검지로 바레를 잡습니다.",
    },
    "Bb": {
        "full_name": "Bb Major (B플랫 메이저)",
        "frets": [-1, 1, 3, 3, 3, 1],
        "fingers": [0, 1, 2, 3, 4, 1],
        "notes": ["Bb", "D", "F"],
        "difficulty": "중급",
        "alternatives": ["Bbmaj7", "Gm", "F"],
        "tips": "1프렛 바레 코드입니다. 손목에 과도한 힘을 주지 말고 팔 전체를 몸쪽으로 살짝 당기는 느낌으로 줄을 누르세요.",
    },
    "Eb": {
        "full_name": "Eb Major (E플랫 메이저)",
        "frets": [-1, -1, 1, 3, 4, 3],
        "fingers": [0, 0, 1, 2, 4, 3],
        "notes": ["Eb", "G", "Bb"],
        "difficulty": "중급",
        "alternatives": ["Ebmaj7", "Cm", "Ab"],
        "tips": "D 코드 모양을 1프렛 올리고 4번줄 1프렛을 검지로 짚는 형태입니다. 5·6번줄은 뮤트합니다.",
    },
    "Ab": {
        "full_name": "Ab Major (A플랫 메이저)",
        "frets": [4, 6, 6, 5, 4, 4],
        "fingers": [1, 3, 4, 2, 1, 1],
        "notes": ["Ab", "C", "Eb"],
        "difficulty": "중급",
        "alternatives": ["Abmaj7", "Fm", "Db"],
        "tips": "F 메이저 바레 코드 모양을 그대로 4프렛으로 이동한 코드입니다.",
    },
}

NOTE_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
OPEN_STRING_MIDI = [40, 45, 50, 55, 59, 64]  # E2, A2, D3, G3, B3, E4 (6번줄 -> 1번줄)
STRING_LABELS = ["6(E)", "5(A)", "4(D)", "3(G)", "2(B)", "1(e)"]

FINGER_COLORS = {
    1: "#FBBF24",  # 검지: 밝은 앰버 골드
    2: "#34D399",  # 중지: 에메랄드 민트
    3: "#60A5FA",  # 약지: 스카이 블루
    4: "#F472B6",  # 새끼: 코랄 핑크
}


def get_note_at(string_idx: int, fret: int) -> str:
    """string_idx: 0(6번줄 E) ~ 5(1번줄 e), fret: 0 ~ 15"""
    midi_val = OPEN_STRING_MIDI[string_idx] + fret
    return NOTE_NAMES_SHARP[midi_val % 12]


# ==============================================================================
# 4. SVG 코드 다이어그램 렌더러 (첨부 이미지 스타일: 로즈우드 지판 + 손가락 번호 원)
# ==============================================================================
def render_chord_diagram_svg(chord_name: str, width: int = 230, height: int = 285) -> str:
    data = CHORD_DB.get(chord_name)
    if not data:
        # 미등록 코드인 경우 기본 C 형태로 안내
        data = {"full_name": chord_name, "frets": [-1, 0, 0, 0, 0, 0], "fingers": [0, 0, 0, 0, 0, 0]}

    frets = data["frets"]
    fingers = data["fingers"]
    positive_frets = [f for f in frets if f > 0]
    min_fret = min(positive_frets) if positive_frets else 1
    max_fret = max(positive_frets) if positive_frets else 4
    base_fret = 1 if max_fret <= 4 else min_fret

    margin_left = 44
    margin_top = 42
    board_w = width - 72
    board_h = height - 92
    num_frets = 4
    string_gap = board_w / 5.0
    fret_gap = board_h / float(num_frets)

    svg = [f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">']
    svg.append(
        """
        <defs>
            <linearGradient id="rosewoodGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#5C3822"/>
                <stop offset="35%" stop-color="#75472B"/>
                <stop offset="70%" stop-color="#593520"/>
                <stop offset="100%" stop-color="#472918"/>
            </linearGradient>
            <filter id="dotShadow" x="-20%" y="-20%" width="140%" height="140%">
                <feDropShadow dx="1" dy="2" stdDeviation="1.5" flood-color="#000000" flood-opacity="0.65"/>
            </filter>
        </defs>
        """
    )

    # 나무 질감 지판 배경
    svg.append(
        f'<rect x="{margin_left}" y="{margin_top}" width="{board_w}" height="{board_h}" '
        f'rx="4" fill="url(#rosewoodGrad)" stroke="#2A180D" stroke-width="2"/>'
    )

    # 너트(상현주) 또는 시작 프렛 표시
    if base_fret == 1:
        svg.append(
            f'<rect x="{margin_left - 1}" y="{margin_top - 4}" width="{board_w + 2}" height="6" rx="2" fill="#EFE6D8"/>'
        )
    else:
        svg.append(
            f'<text x="{margin_left - 12}" y="{margin_top + fret_gap * 0.65}" fill="#FBBF24" '
            f'font-size="13" font-weight="bold" text-anchor="end">{base_fret}fr</text>'
        )

    # 프렛 가로선 및 왼쪽 프렛 번호
    for f_idx in range(num_frets + 1):
        y = margin_top + f_idx * fret_gap
        stroke_w = 3 if f_idx == 0 else 2.2
        stroke_col = "#D6C7B2" if f_idx > 0 else "#EFE6D8"
        svg.append(
            f'<line x1="{margin_left}" y1="{y}" x2="{margin_left + board_w}" y2="{y}" '
            f'stroke="{stroke_col}" stroke-width="{stroke_w}"/>'
        )
        if f_idx < num_frets:
            label_num = base_fret + f_idx
            svg.append(
                f'<text x="{margin_left - 14}" y="{y + fret_gap * 0.62}" fill="#E5D7C3" '
                f'font-size="13" font-weight="700" text-anchor="middle">{label_num}</text>'
            )

    # 6개 기타 줄 세로선 (굵기 차등)
    string_widths = [3.0, 2.5, 2.1, 1.7, 1.3, 1.0]
    for s_idx in range(6):
        x = margin_left + s_idx * string_gap
        svg.append(
            f'<line x1="{x}" y1="{margin_top}" x2="{x}" y2="{margin_top + board_h}" '
            f'stroke="#E2D8C8" stroke-width="{string_widths[s_idx]}" stroke-dasharray="2,0.5"/>'
        )

        # 상단 개방현(0) / 뮤트(X) 표시
        fret_val = frets[s_idx]
        if fret_val == 0:
            svg.append(
                f'<text x="{x}" y="{margin_top - 12}" fill="#F3E9DC" font-size="14" '
                f'font-weight="900" text-anchor="middle">0</text>'
            )
        elif fret_val == -1:
            svg.append(
                f'<text x="{x}" y="{margin_top - 12}" fill="#F87171" font-size="14" '
                f'font-weight="900" text-anchor="middle">X</text>'
            )

    # 손가락 운지 원형 마커
    for s_idx in range(6):
        fret_val = frets[s_idx]
        finger_num = fingers[s_idx]
        if fret_val > 0:
            rel_fret = fret_val - base_fret + 1
            if 1 <= rel_fret <= num_frets:
                cx = margin_left + s_idx * string_gap
                cy = margin_top + (rel_fret - 0.5) * fret_gap
                fill_col = FINGER_COLORS.get(finger_num, "#FFFFFF")
                svg.append(
                    f'<circle cx="{cx}" cy="{cy}" r="11.5" fill="{fill_col}" stroke="#1A120D" '
                    f'stroke-width="2" filter="url(#dotShadow)"/>'
                )
                label_txt = str(finger_num) if finger_num > 0 else "●"
                svg.append(
                    f'<text x="{cx}" y="{cy + 4.5}" fill="#120E0B" font-size="13" '
                    f'font-weight="900" text-anchor="middle">{label_txt}</text>'
                )

    # 하단 코드 이름
    svg.append(
        f'<text x="{margin_left + board_w / 2}" y="{height - 14}" fill="#FBBF24" '
        f'font-size="18" font-weight="900" text-anchor="middle">{chord_name}</text>'
    )
    svg.append("</svg>")
    return "".join(svg)


# ==============================================================================
# 5. 인터랙티브 12프렛 기타 지판 HTML/JS 위젯
# ==============================================================================
def render_interactive_fretboard_html(selected_chord: str, show_all_notes: bool = True):
    chord_info = CHORD_DB.get(selected_chord, {"frets": [-1, -1, -1, -1, -1, -1], "fingers": [0, 0, 0, 0, 0, 0]})
    frets_json = json.dumps(chord_info["frets"])
    fingers_json = json.dumps(chord_info["fingers"])
    show_notes_js = "true" if show_all_notes else "false"

    html_code = f"""
    <div id="fretboard-wrap" style="background:#1A130F; border:1px solid #5C3A21; border-radius:14px; padding:16px; color:#F3E9DC; font-family:'Noto Sans KR',sans-serif;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:12px;">
            <div>
                <span style="background:#F59E0B; color:#120E0B; font-weight:900; padding:3px 10px; border-radius:8px; font-size:0.85rem;">선택 코드: {selected_chord}</span>
                <span id="clicked-note-readout" style="margin-left:12px; color:#FBBF24; font-weight:700; font-size:0.95rem;">지판 위의 프렛을 클릭해 음을 확인하고 나만의 코드를 조합해 보세요!</span>
            </div>
            <button onclick="clearCustomNotes()" style="background:#3B2416; color:#F3E9DC; border:1px solid #855836; border-radius:8px; padding:6px 12px; cursor:pointer; font-weight:700;">커스텀 선택 초기화</button>
        </div>
        <div style="overflow-x:auto;">
            <canvas id="guitarFretboard" width="940" height="260" style="border-radius:10px; cursor:pointer; display:block; margin:0 auto;"></canvas>
        </div>
        <div id="custom-chord-panel" style="margin-top:12px; padding:10px 14px; background:#120E0B; border:1px solid #4A3222; border-radius:10px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div style="font-size:0.9rem;">🎸 <b>직접 선택한 구성음:</b> <span id="selected-notes-list" style="color:#34D399; font-weight:700;">없음 (지판을 클릭하세요)</span></div>
            <div style="font-size:0.9rem;">🎵 <b>추정 코드 후보:</b> <span id="guessed-chord-name" style="color:#FBBF24; font-weight:900;">-</span></div>
        </div>
    </div>

    <script>
    const canvas = document.getElementById('guitarFretboard');
    const ctx = canvas.getContext('2d');
    const numFrets = 12;
    const numStrings = 6;
    const openMidi = [64, 59, 55, 50, 45, 40]; // 위에서부터 1번줄(e) -> 6번줄(E) 시각 배치
    const stringNames = ['1번줄 (e)', '2번줄 (B)', '3번줄 (G)', '4번줄 (D)', '5번줄 (A)', '6번줄 (E)'];
    const noteNames = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
    const noteColors = {{
        'C': '#F59E0B', 'C#': '#D97706', 'D': '#10B981', 'D#': '#059669',
        'E': '#3B82F6', 'F': '#EC4899', 'F#': '#DB2777', 'G': '#8B5CF6',
        'G#': '#7C3AED', 'A': '#EF4444', 'A#': '#DC2626', 'B': '#14B8A6'
    }};
    const fingerColors = {{1: '#FBBF24', 2: '#34D399', 3: '#60A5FA', 4: '#F472B6'}};

    // DB는 [6번줄..1번줄] 순서이므로 화면 표시용 [1번줄..6번줄]로 뒤집기
    const presetFrets = {frets_json}.slice().reverse();
    const presetFingers = {fingers_json}.slice().reverse();
    const showAllNotes = {show_notes_js};

    // 사용자 클릭 선택 상태: stringIdx(0..5) -> fret(0..12)
    let customSelections = {{}};

    const padLeft = 72;
    const padTop = 28;
    const padRight = 24;
    const padBottom = 34;
    const boardW = canvas.width - padLeft - padRight;
    const boardH = canvas.height - padTop - padBottom;
    const fretW = boardW / (numFrets + 1); // 0프렛(개방현) 포함
    const stringH = boardH / (numStrings - 1);

    function playPluck(midiNote) {{
        try {{
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            const freq = 440 * Math.pow(2, (midiNote - 69) / 12);
            osc.type = 'triangle';
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.28, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 1.1);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + 1.1);
        }} catch(e) {{}}
    }}

    function drawBoard() {{
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // 나무 지판 그라데이션
        const grad = ctx.createLinearGradient(padLeft + fretW, 0, canvas.width - padRight, 0);
        grad.addColorStop(0, '#5C3822');
        grad.addColorStop(0.5, '#73462A');
        grad.addColorStop(1, '#4B2C1A');
        ctx.fillStyle = grad;
        ctx.fillRect(padLeft + fretW, padTop - 10, boardW - fretW, boardH + 20);

        // 개방현 영역 배경
        ctx.fillStyle = '#231914';
        ctx.fillRect(padLeft, padTop - 10, fretW, boardH + 20);

        // 포지션 마커 인레이 (3, 5, 7, 9, 12프렛)
        const inlays = [3, 5, 7, 9, 12];
        ctx.fillStyle = 'rgba(243, 233, 220, 0.25)';
        inlays.forEach(f => {{
            const cx = padLeft + (f + 0.5) * fretW;
            if (f === 12) {{
                ctx.beginPath(); ctx.arc(cx, padTop + stringH * 1.5, 6, 0, Math.PI * 2); ctx.fill();
                ctx.beginPath(); ctx.arc(cx, padTop + stringH * 3.5, 6, 0, Math.PI * 2); ctx.fill();
            }} else {{
                ctx.beginPath(); ctx.arc(cx, padTop + boardH / 2, 6.5, 0, Math.PI * 2); ctx.fill();
            }}
        }});

        // 프렛 세로선 및 하단 프렛 번호
        for (let f = 0; f <= numFrets + 1; f++) {{
            const x = padLeft + f * fretW;
            ctx.strokeStyle = (f === 1) ? '#F3E9DC' : '#B8A894';
            ctx.lineWidth = (f === 1) ? 5 : 2;
            ctx.beginPath();
            ctx.moveTo(x, padTop - 10);
            ctx.lineTo(x, padTop + boardH + 10);
            ctx.stroke();

            if (f <= numFrets) {{
                ctx.fillStyle = '#CBBBA6';
                ctx.font = 'bold 12px JetBrains Mono, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(f === 0 ? 'OPEN' : f + 'fr', padLeft + (f + 0.5) * fretW, padTop + boardH + 26);
            }}
        }}

        // 6개 기타 줄 가로선 및 왼쪽 줄 이름
        for (let s = 0; s < numStrings; s++) {{
            const y = padTop + s * stringH;
            ctx.fillStyle = '#E5D7C3';
            ctx.font = 'bold 11px Noto Sans KR, sans-serif';
            ctx.textAlign = 'right';
            ctx.fillText(stringNames[s], padLeft - 8, y + 4);

            ctx.strokeStyle = '#E6DCCD';
            ctx.lineWidth = 1.2 + s * 0.42;
            ctx.beginPath();
            ctx.moveTo(padLeft, y);
            ctx.lineTo(padLeft + boardW, y);
            ctx.stroke();

            // 전체 음계 표시 옵션
            if (showAllNotes) {{
                for (let f = 0; f <= numFrets; f++) {{
                    const midi = openMidi[s] + f;
                    const nName = noteNames[midi % 12];
                    const cx = padLeft + (f + 0.5) * fretW;
                    ctx.fillStyle = noteColors[nName] || '#888';
                    ctx.globalAlpha = 0.28;
                    ctx.beginPath();
                    ctx.arc(cx, y, 10, 0, Math.PI * 2);
                    ctx.fill();
                    ctx.globalAlpha = 0.85;
                    ctx.fillStyle = '#F3E9DC';
                    ctx.font = '10px JetBrains Mono, sans-serif';
                    ctx.textAlign = 'center';
                    ctx.fillText(nName, cx, y + 3.5);
                    ctx.globalAlpha = 1.0;
                }}
            }}

            // 선택된 프리셋 코드 운지 표시
            const pf = presetFrets[s];
            const pFinger = presetFingers[s];
            if (pf >= 0) {{
                const cx = padLeft + (pf + 0.5) * fretW;
                ctx.fillStyle = pf === 0 ? '#10B981' : (fingerColors[pFinger] || '#FBBF24');
                ctx.beginPath();
                ctx.arc(cx, y, 13, 0, Math.PI * 2);
                ctx.fill();
                ctx.strokeStyle = '#120E0B';
                ctx.lineWidth = 2;
                ctx.stroke();

                ctx.fillStyle = '#120E0B';
                ctx.font = '900 12px Noto Sans KR, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(pf === 0 ? '0' : (pFinger > 0 ? pFinger : '●'), cx, y + 4);
            }}

            // 사용자 직접 클릭 음 표시 (이중 테두리 강조)
            if (customSelections[s] !== undefined) {{
                const cf = customSelections[s];
                const cx = padLeft + (cf + 0.5) * fretW;
                const midi = openMidi[s] + cf;
                const nName = noteNames[midi % 12];
                ctx.fillStyle = '#FFFFFF';
                ctx.beginPath();
                ctx.arc(cx, y, 14, 0, Math.PI * 2);
                ctx.fill();
                ctx.strokeStyle = '#EF4444';
                ctx.lineWidth = 3;
                ctx.stroke();

                ctx.fillStyle = '#120E0B';
                ctx.font = '900 11px JetBrains Mono, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(nName, cx, y + 4);
            }}
        }}
    }}

    function analyzeCustomChord() {{
        const notes = [];
        Object.keys(customSelections).forEach(s => {{
            const f = customSelections[s];
            const n = noteNames[(openMidi[s] + f) % 12];
            if (!notes.includes(n)) notes.push(n);
        }});
        const listEl = document.getElementById('selected-notes-list');
        const guessEl = document.getElementById('guessed-chord-name');
        if (notes.length === 0) {{
            listEl.textContent = '없음 (지판을 클릭하세요)';
            guessEl.textContent = '-';
            return;
        }}
        listEl.textContent = notes.join(' - ');

        // 간단한 메이저/마이너 트라이어드 매칭
        let matched = [];
        for (let r = 0; r < 12; r++) {{
            const root = noteNames[r];
            const maj3 = noteNames[(r + 4) % 12];
            const min3 = noteNames[(r + 3) % 12];
            const perf5 = noteNames[(r + 7) % 12];
            if (notes.includes(root) && notes.includes(maj3) && notes.includes(perf5)) matched.push(root + ' Major');
            if (notes.includes(root) && notes.includes(min3) && notes.includes(perf5)) matched.push(root + 'm');
        }}
        guessEl.textContent = matched.length > 0 ? matched.join(', ') : (notes.length < 3 ? '3음 이상 선택 시 코드 판별' : notes[0] + ' 기반 커스텀 보이싱');
    }}

    function clearCustomNotes() {{
        customSelections = {{}};
        document.getElementById('clicked-note-readout').textContent = '커스텀 선택이 초기화되었습니다.';
        analyzeCustomChord();
        drawBoard();
    }}

    canvas.addEventListener('click', function(e) {{
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        const x = (e.clientX - rect.left) * scaleX;
        const y = (e.clientY - rect.top) * scaleY;

        const f = Math.floor((x - padLeft) / fretW);
        const s = Math.round((y - padTop) / stringH);

        if (f >= 0 && f <= numFrets && s >= 0 && s < numStrings) {{
            const midi = openMidi[s] + f;
            const nName = noteNames[midi % 12];
            const octave = Math.floor(midi / 12) - 1;
            playPluck(midi);

            if (customSelections[s] === f) {{
                delete customSelections[s];
            }} else {{
                customSelections[s] = f;
            }}
            document.getElementById('clicked-note-readout').textContent =
                `클릭 위치: ${{stringNames[s]}} ${{f}}프렛 → 음이름: ${{nName}}${{octave}}`;
            analyzeCustomChord();
            drawBoard();
        }}
    }});

    drawBoard();
    </script>
    """
    components.html(html_code, height=345)


# ==============================================================================
# 6. Web Audio API 실시간 메트로놈 위젯
# ==============================================================================
def render_metronome_widget(default_bpm: int = 90):
    metro_html = f"""
    <div style="background:linear-gradient(135deg,#241913,#160F0B); border:1px solid #5C3A21; border-radius:14px; padding:18px; color:#F3E9DC; font-family:'Noto Sans KR',sans-serif;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div>
                <div style="font-size:1.1rem; font-weight:900; color:#FBBF24;">⏱️ 스튜디오 정밀 메트로놈</div>
                <div style="font-size:0.85rem; color:#CBBBA6;">강박(1박)과 약박을 구분하여 정확한 리듬감을 훈련합니다.</div>
            </div>
            <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                <label style="font-size:0.85rem;">BPM:
                    <input id="metroBpm" type="number" min="40" max="220" value="{default_bpm}" style="width:68px; background:#120E0B; color:#FBBF24; border:1px solid #855836; border-radius:6px; padding:5px; font-weight:900; text-align:center;">
                </label>
                <label style="font-size:0.85rem;">박자:
                    <select id="metroBeats" style="background:#120E0B; color:#F3E9DC; border:1px solid #855836; border-radius:6px; padding:5px; font-weight:700;">
                        <option value="4" selected>4/4 박자</option>
                        <option value="3">3/4 박자</option>
                        <option value="6">6/8 박자</option>
                    </select>
                </label>
                <button id="metroToggleBtn" onclick="toggleMetronome()" style="background:#F59E0B; color:#120E0B; border:none; border-radius:8px; padding:8px 18px; font-weight:900; cursor:pointer;">▶ 시작</button>
            </div>
        </div>
        <div id="beatLights" style="display:flex; gap:12px; margin-top:14px; justify-content:center;"></div>
    </div>

    <script>
    let isRunning = false;
    let timerId = null;
    let currentBeat = 0;
    let audioCtx = null;

    function renderLights() {{
        const beats = parseInt(document.getElementById('metroBeats').value);
        const container = document.getElementById('beatLights');
        container.innerHTML = '';
        for (let i = 0; i < beats; i++) {{
            const dot = document.createElement('div');
            dot.id = 'beat-dot-' + i;
            dot.style.width = '36px';
            dot.style.height = '36px';
            dot.style.borderRadius = '50%';
            dot.style.background = '#2A1E17';
            dot.style.border = '2px solid #5C3A21';
            dot.style.display = 'flex';
            dot.style.alignItems = 'center';
            dot.style.justifyContent = 'center';
            dot.style.fontWeight = '900';
            dot.style.color = '#CBBBA6';
            dot.textContent = (i + 1);
            container.appendChild(dot);
        }}
    }}

    function playClick(isAccent) {{
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(isAccent ? 1050 : 720, audioCtx.currentTime);
        gain.gain.setValueAtTime(isAccent ? 0.35 : 0.2, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.08);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.08);
    }}

    function tick() {{
        const beats = parseInt(document.getElementById('metroBeats').value);
        for (let i = 0; i < beats; i++) {{
            const el = document.getElementById('beat-dot-' + i);
            if (el) {{
                el.style.background = '#2A1E17';
                el.style.color = '#CBBBA6';
                el.style.transform = 'scale(1.0)';
            }}
        }}
        const activeEl = document.getElementById('beat-dot-' + currentBeat);
        if (activeEl) {{
            activeEl.style.background = currentBeat === 0 ? '#F59E0B' : '#10B981';
            activeEl.style.color = '#120E0B';
            activeEl.style.transform = 'scale(1.18)';
        }}
        playClick(currentBeat === 0);
        currentBeat = (currentBeat + 1) % beats;
    }}

    function toggleMetronome() {{
        const btn = document.getElementById('metroToggleBtn');
        if (isRunning) {{
            clearInterval(timerId);
            isRunning = false;
            btn.textContent = '▶ 시작';
            btn.style.background = '#F59E0B';
        }} else {{
            renderLights();
            currentBeat = 0;
            const bpm = Math.max(40, Math.min(220, parseInt(document.getElementById('metroBpm').value) || 90));
            const intervalMs = 60000 / bpm;
            tick();
            timerId = setInterval(tick, intervalMs);
            isRunning = true;
            btn.textContent = '⏹ 정지';
            btn.style.background = '#EF4444';
            btn.style.color = '#FFFFFF';
        }}
    }}

    document.getElementById('metroBeats').addEventListener('change', renderLights);
    renderLights();
    </script>
    """
    components.html(metro_html, height=145)


# ==============================================================================
# 7. AI 영상 및 오디오 분석 엔진 (OpenCV + Librosa + 크로마 템플릿 매칭)
# ==============================================================================
def build_chord_templates():
    """12음 크로마 벡터 기반 코드 템플릿 생성 (Major, Minor, 7th)"""
    templates = {}
    for root_idx, root_name in enumerate(NOTE_NAMES_SHARP):
        # Major (1, 3, 5)
        vec_maj = np.zeros(12)
        vec_maj[root_idx] = 1.0
        vec_maj[(root_idx + 4) % 12] = 0.85
        vec_maj[(root_idx + 7) % 12] = 0.85
        templates[root_name] = vec_maj / np.linalg.norm(vec_maj)

        # Minor (1, b3, 5)
        vec_min = np.zeros(12)
        vec_min[root_idx] = 1.0
        vec_min[(root_idx + 3) % 12] = 0.85
        vec_min[(root_idx + 7) % 12] = 0.85
        templates[f"{root_name}m"] = vec_min / np.linalg.norm(vec_min)

        # Dominant 7 (1, 3, 5, b7)
        vec_7 = np.zeros(12)
        vec_7[root_idx] = 1.0
        vec_7[(root_idx + 4) % 12] = 0.8
        vec_7[(root_idx + 7) % 12] = 0.8
        vec_7[(root_idx + 10) % 12] = 0.7
        templates[f"{root_name}7"] = vec_7 / np.linalg.norm(vec_7)
    return templates


CHORD_TEMPLATES = build_chord_templates()


def format_mmss(seconds: float) -> str:
    sec = max(0, int(round(seconds)))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def analyze_video_and_audio(video_bytes: bytes, file_ext: str, segment_sec: float = 2.0):
    """
    업로드된 동영상 파일을 임시 저장 후:
    1) OpenCV로 영상 메타데이터, 프레임 샘플링, 기타 넥(직선 에지/프렛) 및 피부톤(왼손 운지 영역) 탐지
    2) Librosa로 오디오 추출, 크로마그램(음정 에너지) 기반 시간대별 코드 추정, BPM/박자 분석
    """
    result = {
        "duration": 0.0,
        "fps": 0.0,
        "resolution": "알 수 없음",
        "bpm": 100,
        "time_signature": "4/4",
        "timeline": [],
        "sampled_frames": [],
        "vision_notes": [],
        "chroma_summary": None,
        "audio_analyzed": False,
        "error": None,
    }

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_ext}") as tmp:
            tmp.write(video_bytes)
            tmp_path = tmp.name

        # --- A. OpenCV 영상 프레임 및 기타 넥/운지 영역 분석 ---
        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            raise RuntimeError("동영상 디코더를 열 수 없습니다. MP4(H.264) 형식으로 변환 후 다시 시도해 주세요.")

        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration = total_frames / fps if fps > 0 else 0.0

        result["fps"] = round(fps, 2)
        result["resolution"] = f"{width}x{height}"
        result["duration"] = round(duration, 2)

        # 최대 6개 대표 프레임 샘플링 (넥 직선 구조 및 피부톤 ROI 검출)
        sample_count = min(6, max(1, int(duration // 3) + 1))
        sample_times = np.linspace(0.5, max(0.5, duration - 0.5), sample_count) if duration > 1 else [0.0]

        hand_x_positions = []
        neck_detected_count = 0

        for t_sec in sample_times:
            frame_idx = min(max(0, int(t_sec * fps)), max(0, total_frames - 1))
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if not ret or frame is None:
                continue

            # 리사이즈 (메모리 최적화)
            scale = 480.0 / max(1, frame.shape[1])
            small = cv2.resize(frame, (480, max(180, int(frame.shape[0] * scale))))
            annotated = small.copy()

            # 1) Canny Edge + HoughLinesP로 기타 넥/줄 직선 탐지
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 60, 160)
            lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=70, minLineLength=90, maxLineGap=12)
            if lines is not None and len(lines) >= 2:
                neck_detected_count += 1
                for line in lines[:5]:
                    x1, y1, x2, y2 = line[0]
                    cv2.line(annotated, (x1, y1), (x2, y2), (11, 158, 245), 2)

            # 2) YCrCb 피부색 영역 기반 왼손 운지 ROI 탐지
            ycrcb = cv2.cvtColor(small, cv2.COLOR_BGR2YCrCb)
            skin_mask = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
            skin_mask = cv2.GaussianBlur(skin_mask, (7, 7), 0)
            contours, _ = cv2.findContours(skin_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours:
                largest = max(contours, key=cv2.contourArea)
                if cv2.contourArea(largest) > 600:
                    x, y, w_box, h_box = cv2.boundingRect(largest)
                    cv2.rectangle(annotated, (x, y), (x + w_box, y + h_box), (129, 185, 16), 2)
                    cv2.putText(
                        annotated,
                        "Fretting Hand ROI",
                        (x, max(16, y - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.48,
                        (129, 185, 16),
                        1,
                    )
                    hand_x_positions.append(x / float(small.shape[1]))

            rgb_frame = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            result["sampled_frames"].append((format_mmss(t_sec), rgb_frame))

        cap.release()

        # 영상 분석 인사이트 생성
        if neck_detected_count > 0:
            result["vision_notes"].append(f"샘플 프레임 {len(result['sampled_frames'])}장 중 {neck_detected_count}장에서 기타 넥/현의 직선 구조가 탐지되었습니다.")
        else:
            result["vision_notes"].append("카메라 각도 또는 조명으로 인해 기타 넥 직선 구조가 명확히 검출되지 않았습니다 (오디오 크로마 분석 비중 상향).")

        if hand_x_positions:
            avg_x = float(np.mean(hand_x_positions))
            pos_desc = "로우 프렛(개방 코드 영역)" if avg_x > 0.55 or avg_x < 0.45 else "미들 프렛(바레/하이 코드 영역)"
            result["vision_notes"].append(f"운지 손 영역(ROI) 검출 결과: 주로 **{pos_desc}** 중심의 운지가 추정됩니다.")

        # --- B. Librosa 오디오 주파수/크로마/BPM 분석 ---
        if LIBROSA_AVAILABLE:
            try:
                y, sr = librosa.load(tmp_path, sr=22050, mono=True, duration=180.0)
                if len(y) > sr * 0.5:
                    result["audio_analyzed"] = True
                    # 하모닉 성분 분리로 타악기/피킹 노이즈 제거
                    y_harmonic, _ = librosa.effects.hpss(y)

                    # BPM 추정
                    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
                    bpm_val = float(tempo[0]) if isinstance(tempo, (list, np.ndarray)) else float(tempo)
                    result["bpm"] = int(round(bpm_val)) if 45 <= bpm_val <= 210 else 100

                    # CQT 크로마그램 추출
                    chroma = librosa.feature.chroma_cqt(y=y_harmonic, sr=sr, hop_length=512)
                    result["chroma_summary"] = np.mean(chroma, axis=1)
                    times = librosa.frames_to_time(np.arange(chroma.shape[1]), sr=sr, hop_length=512)

                    total_dur = max(duration, float(times[-1]) if len(times) > 0 else 1.0)
                    result["duration"] = round(total_dur, 2)

                    timeline_rows = []
                    cur_t = 0.0
                    prev_chord = None
                    while cur_t < total_dur - 0.3:
                        end_t = min(total_dur, cur_t + segment_sec)
                        idx_mask = (times >= cur_t) & (times < end_t)
                        if np.any(idx_mask):
                            seg_chroma = np.mean(chroma[:, idx_mask], axis=1)
                            norm = np.linalg.norm(seg_chroma)
                            if norm > 1e-6:
                                seg_chroma = seg_chroma / norm
                                scores = {c_name: float(np.dot(seg_chroma, tmpl)) for c_name, tmpl in CHORD_TEMPLATES.items()}
                                sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                                best_chord, best_score = sorted_scores[0]
                                second_chord, second_score = sorted_scores[1]

                                margin = best_score - second_score
                                if best_score >= 0.84 and margin >= 0.035:
                                    conf_label = "높음"
                                elif best_score >= 0.76:
                                    conf_label = "보통"
                                else:
                                    conf_label = "낮음(추정)"

                                # 연속 동일 코드 병합 처리
                                if prev_chord == best_chord and timeline_rows:
                                    timeline_rows[-1]["종료(초)"] = round(end_t, 1)
                                else:
                                    timeline_rows.append(
                                        {
                                            "시작(초)": round(cur_t, 1),
                                            "종료(초)": round(end_t, 1),
                                            "시간": format_mmss(cur_t),
                                            "추정 코드": best_chord,
                                            "보조 후보": second_chord,
                                            "신뢰도": conf_label,
                                            "유사도 점수": round(best_score, 3),
                                            "구간 특징": "메인 코드 유지" if conf_label == "높음" else "전환/패싱 음 포함 추정",
                                        }
                                    )
                                    prev_chord = best_chord
                        cur_t += segment_sec

                    result["timeline"] = timeline_rows
            except Exception as audio_err:
                result["vision_notes"].append(f"오디오 트랙 직접 추출 제한({audio_err}): 영상 기반 구조 분석 결과만 표시합니다.")

    except Exception as e:
        result["error"] = str(e)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    return result


# ==============================================================================
# 8. 유튜브 학습 정보 및 자막 기반 코드 추출기 (공식 공개 정보만 안전하게 활용)
# ==============================================================================
def extract_youtube_id(url: str) -> str:
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url.strip())
        if m:
            return m.group(1)
    return ""


def fetch_youtube_study_info(url: str):
    vid = extract_youtube_id(url)
    if not vid:
        return {"error": "올바른 유튜브 URL 형식이 아닙니다. (예: https://www.youtube.com/watch?v=...)"}

    info = {"video_id": vid, "title": "제목 정보 없음", "author": "채널 정보 없음", "chords_timeline": [], "transcript_preview": "", "error": None}

    # 1) 공개 oEmbed API로 영상 제목/채널명 조회
    try:
        oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
        req = urllib.request.Request(oembed_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            meta = json.loads(resp.read().decode("utf-8"))
            info["title"] = meta.get("title", info["title"])
            info["author"] = meta.get("author_name", info["author"])
    except Exception:
        pass

    # 2) 공개 자막이 존재하는 경우 자막에서 코드 기호와 타임스탬프 추출
    if YT_TRANSCRIPT_AVAILABLE:
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(vid, languages=["ko", "en", "ja"])
            chord_pattern = re.compile(r"\b([A-G](?:#|b)?(?:m|maj7|m7|7|sus2|sus4|add9)?)\b")
            preview_lines = []
            for entry in transcript_list:
                txt = entry.get("text", "")
                start_sec = float(entry.get("start", 0.0))
                preview_lines.append(f"[{format_mmss(start_sec)}] {txt}")
                found_chords = chord_pattern.findall(txt)
                # 자막 내 유효 코드 필터링
                valid_found = [c for c in found_chords if c in CHORD_DB]
                if valid_found:
                    info["chords_timeline"].append(
                        {
                            "시작(초)": round(start_sec, 1),
                            "시간": format_mmss(start_sec),
                            "추정 코드": valid_found[0],
                            "신뢰도": "높음(자막 표기)",
                            "자막 원문": txt,
                        }
                    )
            info["transcript_preview"] = "\n".join(preview_lines[:35])
        except Exception:
            info["transcript_preview"] = "이 영상은 공개 자막이 비활성화되어 있거나 자동 추출이 제한되어 있습니다. 영상을 직접 내려받아 [AI 영상 분석] 탭에 업로드하시면 오디오·프레임 정밀 분석이 가능합니다."
    else:
        info["transcript_preview"] = "youtube-transcript-api 패키지가 로드되지 않아 자막 추출을 건너뛰었습니다."

    return info


# ==============================================================================
# 9. 타브 악보 생성기
# ==============================================================================
def generate_ascii_tab(chord_sequence: list, pattern_style: str = "기본 8비트 스트로크") -> str:
    if not chord_sequence:
        chord_sequence = ["C", "G", "Am", "F"]

    lines = ["e|", "B|", "G|", "D|", "A|", "E|"]
    header = "  "

    for ch in chord_sequence:
        data = CHORD_DB.get(ch, CHORD_DB["C"])
        # frets는 [6(E), 5(A), 4(D), 3(G), 2(B), 1(e)] -> 타브는 위에서부터 1(e)~6(E)
        rev_frets = list(reversed(data["frets"]))
        f_strs = ["x" if f == -1 else str(f) for f in rev_frets]

        header += f"{ch:<14}"
        if pattern_style == "기본 8비트 스트로크":
            for i in range(6):
                v = f_strs[i].ljust(2, "-")
                lines[i] += f"-{v}--{v}--{v}--{v}-|"
        elif pattern_style == "감성 아르페지오 (P-i-m-a)":
            # 근음 -> 3번줄 -> 2번줄 -> 1번줄 순차 아르페지오
            bass_idx = 5 if rev_frets[5] != -1 else (4 if rev_frets[4] != -1 else 3)
            for i in range(6):
                step1 = f_strs[i].ljust(2, "-") if i == bass_idx else "--"
                step2 = f_strs[i].ljust(2, "-") if i == 2 else "--"
                step3 = f_strs[i].ljust(2, "-") if i == 1 else "--"
                step4 = f_strs[i].ljust(2, "-") if i == 0 else "--"
                lines[i] += f"-{step1}-{step2}-{step3}-{step4}-|"
        else:  # 파워 코드 / 뮤트 리듬
            for i in range(6):
                v = f_strs[i].ljust(2, "-") if i >= 3 else "--"
                lines[i] += f"-{v}-x--{v}-x--|"

    return header + "\n" + "\n".join(lines)


# ==============================================================================
# 10. 세션 상태 초기화
# ==============================================================================
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "video_bytes" not in st.session_state:
    st.session_state["video_bytes"] = None
if "video_name" not in st.session_state:
    st.session_state["video_name"] = ""
if "video_seek_sec" not in st.session_state:
    st.session_state["video_seek_sec"] = 0
if "selected_dict_chord" not in st.session_state:
    st.session_state["selected_dict_chord"] = "C"
if "practice_step_idx" not in st.session_state:
    st.session_state["practice_step_idx"] = 0
if "api_keys" not in st.session_state:
    st.session_state["api_keys"] = {"openai": "", "gemini": ""}

# ==============================================================================
# 11. 왼쪽 사이드바 메뉴 구성
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; padding:12px 6px 18px 6px;">
            <div style="font-size:2.1rem;">🎸</div>
            <div style="font-size:1.35rem; font-weight:900; color:#FBBF24; letter-spacing:1px;">GUITAR LAB</div>
            <div style="font-size:0.8rem; color:#CBBBA6;">AI 기타 학습 스튜디오</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    menu = st.radio(
        "스튜디오 메뉴",
        [
            "① 홈",
            "② AI 영상 분석",
            "③ 기타 코드 사전",
            "④ 코드 연습실",
            "⑤ 타브 악보",
            "⑥ 나만의 노래 연습",
            "⑦ 학습 기록 및 통계",
            "⑧ 설정",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    df_logs_side = fetch_practice_df()
    total_mins = int(df_logs_side["minutes"].sum()) if not df_logs_side.empty else 0
    practiced_chords_cnt = int(df_logs_side["chord_name"].nunique()) if not df_logs_side.empty else 0
    st.markdown(
        f"""
        <div class="studio-card" style="padding:14px;">
            <div style="font-size:0.8rem; color:#CBBBA6; margin-bottom:6px;">📊 나의 스튜디오 요약</div>
            <div style="font-size:0.95rem; font-weight:700;">누적 연습: <span style="color:#FBBF24;">{total_mins}분</span></div>
            <div style="font-size:0.95rem; font-weight:700;">학습 코드: <span style="color:#34D399;">{practiced_chords_cnt}종</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==============================================================================
# 12. 메뉴별 화면 구현
# ==============================================================================

# ------------------------------------------------------------------------------
# ① 홈
# ------------------------------------------------------------------------------
if menu == "① 홈":
    st.markdown(
        """
        <div class="studio-hero">
            <span class="studio-badge">AI GUITAR LEARNING STUDIO</span>
            <h1 style="margin:4px 0 10px 0; font-size:2.1rem; color:#F3E9DC;">GUITAR LAB – AI 기타 학습 플랫폼</h1>
            <p style="font-size:1.05rem; color:#E5D7C3; margin-bottom:0;">
                기타 연주 영상을 업로드하면 AI가 오디오 주파수와 지판 운지 화면을 함께 분석해 <b>실시간 코드 진행, 시간대별 코드 다이어그램, 타브 악보, 맞춤형 연습 가이드</b>까지 한 번에 제공합니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("수록 기타 코드", f"{len(CHORD_DB)}개", "메이저·마이너·7th·sus")
    c2.metric("누적 연습 시간", f"{total_mins}분", "SQLite 영구 저장")
    c3.metric("분석 지원 포맷", "MP4 / MOV", "오디오+프레임 동시 분석")
    c4.metric("API 키 없이 실행", "100% 지원", "로컬 DSP/CV 엔진 내장")

    st.markdown("### 🚀 핵심 스튜디오 워크플로우")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown(
            """
            <div class="studio-card">
                <h4 style="color:#FBBF24;">1. 영상 업로드 & 코드 동기화</h4>
                <p style="font-size:0.92rem; color:#D6C7B2;">
                    연주 영상을 올리면 시간대별 추정 코드와 신뢰도를 표로 정리하고, 영상 재생 시점에 맞춰 하단 코드 다이어그램이 자동으로 연동됩니다.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            """
            <div class="studio-card">
                <h4 style="color:#34D399;">2. 로즈우드 지판 & 운지 시각화</h4>
                <p style="font-size:0.92rem; color:#D6C7B2;">
                    1~4번 손가락 번호를 색상으로 구분한 직관적인 코드 다이어그램과 12프렛 인터랙티브 지판으로 음계와 커스텀 보이싱을 익힙니다.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_c:
        st.markdown(
            """
            <div class="studio-card">
                <h4 style="color:#60A5FA;">3. 메트로놈 전환 연습 & 타브 악보</h4>
                <p style="font-size:0.92rem; color:#D6C7B2;">
                    분석된 코드 진행을 바탕으로 6줄 타브 악보를 즉시 생성하고, 정밀 메트로놈과 함께 코드 전환 속도를 단계별로 끌어올립니다.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 🎸 오늘의 추천 입문 코드 4선 (C - G - F - Am)")
    demo_cols = st.columns(4)
    for idx, ch_name in enumerate(["C", "G", "F", "Am"]):
        with demo_cols[idx]:
            st.markdown(
                f'<div class="studio-card" style="text-align:center; padding:12px;">{render_chord_diagram_svg(ch_name, 200, 255)}</div>',
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------------------------
# ② AI 영상 분석
# ------------------------------------------------------------------------------
elif menu == "② AI 영상 분석":
    st.markdown("## 🎬 AI 기타 연주 영상 & 오디오 분석")
    st.caption("연주 영상(MP4, MOV)을 업로드하면 오디오 크로마그램(화성 주파수)과 영상 프레임(넥·운지 손 영역)을 결합해 코드 진행과 시간대를 추정합니다.")

    tab_upload, tab_yt = st.tabs(["📁 동영상 파일 업로드 분석 (권장)", "📺 유튜브 강의/연주 학습 정보 조회"])

    with tab_upload:
        col_up1, col_up2 = st.columns([2, 1])
        with col_up1:
            uploaded_file = st.file_uploader(
                "기타 연주 영상 업로드 (최대 150MB 권장, MP4 / MOV / AVI)",
                type=["mp4", "mov", "avi", "mkv"],
                key="video_uploader",
            )
        with col_up2:
            seg_sec = st.slider("코드 분석 시간 단위 (초)", min_value=1.0, max_value=4.0, value=2.0, step=0.5)
            max_mb_limit = 150

        if uploaded_file is not None:
            file_size_mb = uploaded_file.size / (1024 * 1024)
            if file_size_mb > max_mb_limit:
                st.error(f"⚠️ 업로드 파일 크기({file_size_mb:.1f}MB)가 메모리 안전 한도({max_mb_limit}MB)를 초과했습니다. 3분 이내로 트리밍한 영상을 업로드해 주세요.")
            else:
                if st.session_state["video_name"] != uploaded_file.name:
                    st.session_state["video_bytes"] = uploaded_file.getvalue()
                    st.session_state["video_name"] = uploaded_file.name
                    st.session_state["analysis_result"] = None
                    st.session_state["video_seek_sec"] = 0

                btn_c1, btn_c2 = st.columns([1, 1])
                with btn_c1:
                    run_btn = st.button("🔍 AI 영상·오디오 통합 분석 시작", use_container_width=True)
                with btn_c2:
                    if st.button("🔄 분석 결과 초기화", use_container_width=True):
                        st.session_state["analysis_result"] = None
                        st.session_state["video_seek_sec"] = 0
                        st.rerun()

                if run_btn:
                    with st.spinner("영상 프레임 추출, 넥/운지 영역 탐지 및 오디오 주파수 화성 분석 중..."):
                        ext = uploaded_file.name.split(".")[-1].lower()
                        res = analyze_video_and_audio(st.session_state["video_bytes"], ext, segment_sec=seg_sec)
                        st.session_state["analysis_result"] = res
                        if not res.get("error"):
                            log_practice(3, "영상분석", "AI 영상 분석", "보통")

        # 분석 결과 및 영상-코드 동기화 뷰어
        res = st.session_state.get("analysis_result")
        if st.session_state.get("video_bytes") is not None:
            st.markdown("---")
            v_col, sync_col = st.columns([1.25, 1])

            with v_col:
                st.markdown("#### 🎥 연주 영상 플레이어 (구간 동기화)")
                st.video(st.session_state["video_bytes"], start_time=int(st.session_state["video_seek_sec"]))
                if res and not res.get("error"):
                    m1, m2, m3 = st.columns(3)
                    m1.metric("영상 길이", format_mmss(res["duration"]))
                    m2.metric("추정 BPM", f"{res['bpm']} BPM")
                    m3.metric("추정 박자", res["time_signature"])

            with sync_col:
                st.markdown("#### 🎸 현재 구간 코드 및 운지 다이어그램")
                if res and res.get("timeline"):
                    timeline_list = res["timeline"]
                    # 현재 seek 시간에 해당하는 코드 찾기
                    cur_seek = st.session_state["video_seek_sec"]
                    active_idx = 0
                    for idx, item in enumerate(timeline_list):
                        if item["시작(초)"] <= cur_seek <= item["종료(초)"] + 0.5:
                            active_idx = idx
                            break

                    active_item = timeline_list[active_idx]
                    active_chord = active_item["추정 코드"]

                    d_col1, d_col2 = st.columns([1, 1.1])
                    with d_col1:
                        st.markdown(render_chord_diagram_svg(active_chord, 210, 265), unsafe_allow_html=True)
                    with d_col2:
                        c_meta = CHORD_DB.get(active_chord, {})
                        st.markdown(
                            f"""
                            <div class="studio-card">
                                <div class="studio-badge">재생 구간 {active_item['시간']}</div>
                                <h3 style="color:#FBBF24; margin:4px 0;">{active_chord}</h3>
                                <p style="font-size:0.88rem; margin-bottom:6px;"><b>신뢰도:</b> {active_item['신뢰도']} (보조 후보: {active_item['보조 후보']})</p>
                                <p style="font-size:0.88rem; margin-bottom:6px;"><b>구성음:</b> {', '.join(c_meta.get('notes', ['추정 음정']))}</p>
                                <p style="font-size:0.84rem; color:#CBBBA6;">{c_meta.get('tips', '영상의 왼손 운지 위치와 오디오 화성 에너지를 결합해 추정한 코드입니다.')}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                else:
                    st.info("상단의 **[🔍 AI 영상·오디오 통합 분석 시작]** 버튼을 누르면 시간대별 코드와 다이어그램이 연동됩니다.")

        if res:
            if res.get("error"):
                st.error(f"분석 중 오류가 발생했습니다: {res['error']}")
                st.info("💡 해결 방법: 코덱 호환성을 위해 표준 H.264 MP4 형식으로 인코딩된 짧은 연주 영상을 사용해 보세요.")
            else:
                st.markdown("### ⏱️ 시간대별 코드 진행 타임라인 (클릭 시 해당 영상 구간으로 이동)")
                if res["timeline"]:
                    btn_cols = st.columns(min(6, len(res["timeline"])))
                    for idx, item in enumerate(res["timeline"]):
                        col_target = btn_cols[idx % len(btn_cols)]
                        is_curr = abs(st.session_state["video_seek_sec"] - item["시작(초)"]) < 0.8
                        btn_label = f"{'▶ ' if is_curr else ''}{item['시간']} | {item['추정 코드']}"
                        if col_target.button(btn_label, key=f"jump_btn_{idx}", use_container_width=True):
                            st.session_state["video_seek_sec"] = int(item["시작(초)"])
                            st.rerun()

                    st.markdown("#### 📋 코드 분석 결과 표 (직접 수정 및 CSV 다운로드 가능)")
                    df_res = pd.DataFrame(res["timeline"])
                    edited_df = st.data_editor(
                        df_res[["시간", "추정 코드", "보조 후보", "신뢰도", "구간 특징"]],
                        use_container_width=True,
                        num_rows="dynamic",
                        key="chord_table_editor",
                    )

                    # 수정 사항 반영 및 내보내기
                    exp_c1, exp_c2, exp_c3 = st.columns(3)
                    with exp_c1:
                        csv_data = edited_df.to_csv(index=False).encode("utf-8-sig")
                        st.download_button(
                            "📥 분석 결과 CSV 다운로드",
                            data=csv_data,
                            file_name=f"guitar_lab_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                    with exp_c2:
                        prog_str = " → ".join(edited_df["추정 코드"].dropna().tolist())
                        st.code(prog_str, language=None)
                    with exp_c3:
                        if st.button("💾 수정된 코드 진행을 내 노래로 저장", use_container_width=True):
                            raw_prog = " - ".join(edited_df["추정 코드"].dropna().tolist()[:12])
                            add_user_song(
                                title=f"영상 분석곡 ({st.session_state['video_name'][:18]})",
                                artist="AI 분석 추출",
                                progression=raw_prog,
                                bpm=res["bpm"],
                                difficulty="초중급",
                            )
                            st.success("⑥ 나만의 노래 연습 목록에 저장되었습니다!")

                # 영상 비전 분석 프레임 및 가이드
                with st.expander("🔬 영상 프레임 넥/운지 ROI 검출 결과 및 초보자 연습 가이드 보기", expanded=True):
                    for note in res["vision_notes"]:
                        st.markdown(f"- {note}")
                    if res["sampled_frames"]:
                        f_cols = st.columns(min(3, len(res["sampled_frames"])))
                        for i, (t_str, rgb_img) in enumerate(res["sampled_frames"]):
                            f_cols[i % len(f_cols)].image(rgb_img, caption=f"샘플 프레임 {t_str} (주황: 넥/줄 직선, 초록: 운지 손 영역)", use_container_width=True)

                    if res["timeline"]:
                        unique_chords = list(dict.fromkeys([r["추정 코드"] for r in res["timeline"]]))
                        st.markdown("#### 🎓 초보자를 위한 단계별 연습 가이드")
                        st.markdown(
                            f"""
                            1. **등장 코드 익히기**: 이 영상에는 총 **{len(unique_chords)}개**의 주요 코드(`{', '.join(unique_chords)}`)가 사용되었습니다. 먼저 ③ 기타 코드 사전에서 각 코드의 개방현·뮤트 줄을 확인하세요.
                            2. **느린 템포 전환 연습**: 원곡 추정 속도는 **{res['bpm']} BPM**입니다. ④ 코드 연습실에서 **60~70 BPM**으로 낮춰 코드 간 손가락 이동 동선을 먼저 익히세요.
                            3. **바레 코드 대체 전략**: 만약 `F`, `Bm`, `F#m` 등이 포함되어 어렵다면 `Fmaj7`, `Bm7` 등 약식 코드로 먼저 리듬을 완성한 뒤 정식 운지로 넘어가세요.
                            """
                        )

    with tab_yt:
        st.markdown("#### 📺 유튜브 강의·연주 영상 학습 정보 & 자막 코드 추출")
        st.info("유튜브 서비스 약관 및 저작권 정책을 준수하여, 공개된 메타데이터와 자막(CC)에 포함된 코드·타임스탬프 정보만 안전하게 정리합니다.")
        yt_url = st.text_input("유튜브 영상 URL 입력", placeholder="https://www.youtube.com/watch?v=...")
        if st.button("🔎 유튜브 학습 정보 불러오기"):
            if not yt_url.strip():
                st.warning("유튜브 URL을 입력해 주세요.")
            else:
                with st.spinner("공개 메타데이터 및 자막 타임스탬프 조회 중..."):
                    yt_data = fetch_youtube_study_info(yt_url)
                    if yt_data.get("error"):
                        st.error(yt_data["error"])
                    else:
                        st.markdown(
                            f"""
                            <div class="studio-card">
                                <div class="studio-badge">YOUTUBE STUDY DATA</div>
                                <h4 style="color:#FBBF24; margin:4px 0;">{yt_data['title']}</h4>
                                <p style="font-size:0.9rem; color:#CBBBA6;">채널: {yt_data['author']} | Video ID: {yt_data['video_id']}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        if yt_data["chords_timeline"]:
                            st.success(f"자막에서 총 {len(yt_data['chords_timeline'])}개의 코드 타임스탬프를 추출했습니다!")
                            st.dataframe(pd.DataFrame(yt_data["chords_timeline"]), use_container_width=True)
                        else:
                            st.warning("자막 텍스트에서 직접적인 코드 기호를 찾지 못했습니다.")
                        with st.expander("📝 추출된 자막 원문 미리보기"):
                            st.text(yt_data["transcript_preview"])

# ------------------------------------------------------------------------------
# ③ 기타 코드 사전 (+ 인터랙티브 12프렛 지판)
# ------------------------------------------------------------------------------
elif menu == "③ 기타 코드 사전":
    st.markdown("## 📖 기타 코드 사전 & 인터랙티브 12프렛 지판")

    f_col1, f_col2, f_col3 = st.columns([1.5, 1, 1])
    with f_col1:
        search_q = st.text_input("코드 검색 (예: C, Am, maj7, sus4, F#, Bb)", "")
    with f_col2:
        diff_filter = st.selectbox("난이도 필터", ["전체", "초급", "초중급", "중급"])
    with f_col3:
        show_all_scale = st.checkbox("지판 위 전체 음계 표시", value=True)

    filtered_chords = []
    for cname, cinfo in CHORD_DB.items():
        if diff_filter != "전체" and cinfo["difficulty"] != diff_filter:
            continue
        if search_q.strip() and search_q.strip().lower() not in cname.lower() and search_q.strip().lower() not in cinfo["full_name"].lower():
            continue
        filtered_chords.append(cname)

    if not filtered_chords:
        st.warning("조건에 일치하는 코드가 없습니다. 검색어나 난이도 필터를 초기화해 주세요.")
        filtered_chords = list(CHORD_DB.keys())

    if st.session_state["selected_dict_chord"] not in filtered_chords:
        st.session_state["selected_dict_chord"] = filtered_chords[0]

    selected_chord = st.selectbox(
        "학습할 코드를 선택하세요",
        filtered_chords,
        index=filtered_chords.index(st.session_state["selected_dict_chord"]),
    )
    st.session_state["selected_dict_chord"] = selected_chord
    c_data = CHORD_DB[selected_chord]

    # 상단 코드 상세 카드
    left_diag, right_info = st.columns([1, 1.8])
    with left_diag:
        st.markdown(
            f'<div class="studio-card" style="text-align:center;">{render_chord_diagram_svg(selected_chord, 250, 310)}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div style="display:flex; justify-content:space-around; font-size:0.82rem; background:#1E1713; padding:8px; border-radius:10px; border:1px solid #4A3222;">
                <span>🟡 <b>1번</b>: 검지</span>
                <span>🟢 <b>2번</b>: 중지</span>
                <span>🔵 <b>3번</b>: 약지</span>
                <span>🩷 <b>4번</b>: 새끼</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_info:
        # 줄별 연주/뮤트 상태 표 생성
        string_rows = []
        for idx in range(6):
            fr = c_data["frets"][idx]
            fg = c_data["fingers"][idx]
            if fr == -1:
                status = "뮤트 (X - 연주 안 함)"
                note_out = "-"
            elif fr == 0:
                status = "개방현 (0 - 누르지 않고 연주)"
                note_out = get_note_at(idx, 0)
            else:
                finger_map = {1: "1번(검지)", 2: "2번(중지)", 3: "3번(약지)", 4: "4번(새끼)"}
                status = f"{fr}프렛 누름 ({finger_map.get(fg, '운지')})"
                note_out = get_note_at(idx, fr)
            string_rows.append({"기타 줄": STRING_LABELS[idx], "연주/운지 상태": status, "소리 나는 음": note_out})

        st.markdown(
            f"""
            <div class="studio-card">
                <span class="studio-badge">난이도: {c_data['difficulty']}</span>
                <h2 style="color:#FBBF24; margin:4px 0 10px 0;">{c_data['full_name']}</h2>
                <p style="font-size:1rem;"><b>🎵 구성음 (Triad/7th):</b> <span style="color:#34D399; font-weight:700;">{' - '.join(c_data['notes'])}</span></p>
                <p style="font-size:1rem;"><b>🔄 비슷한 대체 코드:</b> {', '.join(c_data['alternatives'])}</p>
                <div style="background:#140F0C; border-left:4px solid #F59E0B; padding:10px 14px; border-radius:6px; margin-top:10px;">
                    <b>💡 연습할 때 주의할 점:</b><br>{c_data['tips']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(pd.DataFrame(string_rows), use_container_width=True, hide_index=True)

        if st.button(f"✅ '{selected_chord}' 코드 5분 연습 완료 기록하기"):
            log_practice(5, selected_chord, "코드 사전 학습", "보통")
            st.success(f"{selected_chord} 코드 학습 기록이 저장되었습니다!")

    st.markdown("---")
    st.markdown("### 🎸 인터랙티브 12프렛 기타 지판 (클릭하여 음 들어보기 & 커스텀 코드 조합)")
    render_interactive_fretboard_html(selected_chord, show_all_notes=show_all_scale)

# ------------------------------------------------------------------------------
# ④ 코드 연습실
# ------------------------------------------------------------------------------
elif menu == "④ 코드 연습실":
    st.markdown("## 🎯 단계별 코드 연습실 & 메트로놈")

    # 실시간 메트로놈 상단 배치
    render_metronome_widget(default_bpm=85)
    st.markdown("---")

    mode_tab1, mode_tab2 = st.tabs(["🔄 코드 전환 집중 연습 (Chord Transition)", "🧩 초보자 약점 코드 집중 훈련"])

    with mode_tab1:
        p_col1, p_col2, p_col3 = st.columns([2, 1, 1])
        with p_col1:
            preset_choice = st.selectbox(
                "추천 코드 진행 선택",
                [
                    "C → G → Am → F (발라드/팝 왕도 진행)",
                    "G → Em → C → D (스탠다드 록/포크 진행)",
                    "Am → F → C → G (감성 마이너 진행)",
                    "C → Am7 → Dm7 → G7 (재즈/어쿠스틱 턴어라운드)",
                    "직접 입력",
                ],
            )
            if preset_choice == "직접 입력":
                custom_seq = st.text_input("코드 진행 입력 (쉼표 또는 화살표 구분)", "C, G, Am, F")
                seq_list = [x.strip() for x in re.split(r"[,→\-]+", custom_seq) if x.strip() in CHORD_DB]
            else:
                raw_part = preset_choice.split("(")[0].strip()
                seq_list = [x.strip() for x in raw_part.split("→") if x.strip() in CHORD_DB]

        with p_col2:
            hold_sec = st.number_input("코드 유지 시간(초)", min_value=1, max_value=16, value=4)
        with p_col3:
            trans_sec = st.number_input("전환 준비 시간(초)", min_value=0, max_value=8, value=1)

        if not seq_list:
            seq_list = ["C", "G", "Am", "F"]

        cur_idx = st.session_state["practice_step_idx"] % len(seq_list)
        next_idx = (cur_idx + 1) % len(seq_list)
        curr_ch = seq_list[cur_idx]
        next_ch = seq_list[next_idx]

        # 진행 바 표시
        step_cols = st.columns(len(seq_list))
        for i, ch in enumerate(seq_list):
            if i == cur_idx:
                step_cols[i].markdown(
                    f'<div class="chord-pill active" style="width:100%;"><span class="time-tag">현재 코드 ({hold_sec}초)</span><span class="chord-name">{ch}</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                step_cols[i].markdown(
                    f'<div class="chord-pill" style="width:100%;"><span class="time-tag">대기 {i+1}</span><span class="chord-name">{ch}</span></div>',
                    unsafe_allow_html=True,
                )

        st.markdown("<br>", unsafe_allow_html=True)
        vis_c1, vis_c2, vis_c3 = st.columns([1, 0.6, 1])
        with vis_c1:
            st.markdown(f"<h4 style='text-align:center; color:#FBBF24;'>현재 연주: {curr_ch}</h4>", unsafe_allow_html=True)
            st.markdown(f'<div class="studio-card" style="text-align:center;">{render_chord_diagram_svg(curr_ch, 230, 285)}</div>', unsafe_allow_html=True)
        with vis_c2:
            st.markdown(
                f"""
                <div style="text-align:center; padding-top:85px;">
                    <div style="font-size:2.4rem; color:#F59E0B;">➔</div>
                    <div style="font-size:0.9rem; color:#CBBBA6;">전환 여유: <b>{trans_sec}초</b></div>
                    <div style="font-size:0.82rem; color:#34D399; margin-top:8px;">다음 코드 미리 보기</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("⏭ 다음 코드로 이동", use_container_width=True):
                st.session_state["practice_step_idx"] += 1
                st.rerun()
            if st.button("💾 10분 연습 완료 기록", use_container_width=True):
                for c_item in set(seq_list):
                    log_practice(max(2, 10 // len(set(seq_list))), c_item, "코드 전환 연습", "보통")
                st.success("코드 전환 연습 시간이 학습 통계에 저장되었습니다!")
        with vis_c3:
            st.markdown(f"<h4 style='text-align:center; color:#34D399;'>다음 코드: {next_ch}</h4>", unsafe_allow_html=True)
            st.markdown(f'<div class="studio-card" style="text-align:center;">{render_chord_diagram_svg(next_ch, 230, 285)}</div>', unsafe_allow_html=True)

    with mode_tab2:
        st.markdown("#### 💪 초보자가 가장 어려워하는 핵심 코드 마스터")
        hard_chords = ["F", "Bm", "B", "F#m", "C7", "Bb"]
        sel_hard = st.radio("집중 훈련 코드 선택", hard_chords, horizontal=True)
        h_info = CHORD_DB[sel_hard]
        hc1, hc2 = st.columns([1, 1.6])
        with hc1:
            st.markdown(f'<div class="studio-card" style="text-align:center;">{render_chord_diagram_svg(sel_hard, 235, 290)}</div>', unsafe_allow_html=True)
        with hc2:
            st.markdown(
                f"""
                <div class="studio-card">
                    <h3 style="color:#FBBF24;">{h_info['full_name']} 집중 공략</h3>
                    <p><b>구성음:</b> {' - '.join(h_info['notes'])}</p>
                    <p><b>대체 가능한 쉬운 코드:</b> {', '.join(h_info['alternatives'])}</p>
                    <p><b>교정 포인트:</b> {h_info['tips']}</p>
                    <hr style="border-color:#4A3222;">
                    <p style="font-size:0.9rem; color:#34D399;">✔️ <b>3단계 연습법:</b> ① 6번줄부터 1번줄까지 한 줄씩 뜯어 버징(찌직거리는 소리) 확인 → ② 손을 뗐다가 3초 내로 다시 잡기 10회 반복 → ③ 개방 코드(C 또는 G)와 번갈아 연결하기</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            diff_felt = st.select_slider("방금 연습한 체감 난이도", options=["쉬움", "보통", "어려움"], value="어려움")
            if st.button(f"📝 '{sel_hard}' 집중 연습(5분) 기록 저장"):
                log_practice(5, sel_hard, "약점 코드 집중 훈련", diff_felt)
                st.success(f"'{sel_hard}' 연습 내역(체감 난이도: {diff_felt})이 저장되었습니다.")

# ------------------------------------------------------------------------------
# ⑤ 타브 악보
# ------------------------------------------------------------------------------
elif menu == "⑤ 타브 악보":
    st.markdown("## 🎼 AI 타브 악보 (TAB) 생성기 & 에디터")
    st.caption("영상 분석에서 추출된 코드 진행 또는 사용자가 직접 지정한 코드로 6줄 기타 타브 악보를 생성하고 수정·저장합니다.")

    default_tab_chords = "C, G, Am, F"
    is_from_video = False
    if st.session_state.get("analysis_result") and st.session_state["analysis_result"].get("timeline"):
        extracted = [r["추정 코드"] for r in st.session_state["analysis_result"]["timeline"][:8]]
        if extracted:
            default_tab_chords = ", ".join(extracted)
            is_from_video = True

    if is_from_video:
        st.info("ℹ️ 업로드된 영상의 오디오·프레임 분석 결과를 바탕으로 생성된 **추정 타브 악보**입니다. 실제 주법(하이포지션/슬라이드 등)에 맞게 아래 에디터에서 직접 수정하실 수 있습니다.")

    t_col1, t_col2 = st.columns([2, 1])
    with t_col1:
        tab_chords_input = st.text_input("타브 악보로 변환할 코드 순서", value=default_tab_chords)
    with t_col2:
        strum_style = st.selectbox("주법 패턴 선택", ["기본 8비트 스트로크", "감성 아르페지오 (P-i-m-a)", "파워 코드 / 뮤트 리듬"])

    parsed_chords = [c.strip() for c in re.split(r"[,→\-\s]+", tab_chords_input) if c.strip() in CHORD_DB]
    if not parsed_chords:
        parsed_chords = ["C", "G", "Am", "F"]

    generated_tab = generate_ascii_tab(parsed_chords, pattern_style=strum_style)

    st.markdown("#### 📄 생성된 6줄 타브 악보 미리보기")
    st.markdown(f'<div class="tab-viewer">{generated_tab}</div>', unsafe_allow_html=True)

    st.markdown("#### ✏️ 타브 악보 직접 수정 및 파일 저장")
    edited_tab_text = st.text_area("악보 텍스트 편집기 (프렛 번호나 반복 기호 |: :| 를 자유롭게 수정하세요)", value=generated_tab, height=210)

    dl_c1, dl_c2 = st.columns(2)
    with dl_c1:
        st.download_button(
            "💾 타브 악보 텍스트(.txt) 다운로드",
            data=edited_tab_text.encode("utf-8"),
            file_name=f"GUITAR_LAB_TAB_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with dl_c2:
        # 인쇄용 HTML/악보 시트 다운로드
        printable_html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>GUITAR LAB TAB</title></head>
        <body style='font-family:monospace; padding:30px;'><h2>GUITAR LAB - 타브 악보 시트</h2><p>코드 진행: {' - '.join(parsed_chords)}</p>
        <pre style='background:#f4f4f4; padding:20px; border-radius:8px; font-size:15px;'>{edited_tab_text}</pre></body></html>"""
        st.download_button(
            "🖨️ 인쇄용 악보 시트(.html) 저장",
            data=printable_html.encode("utf-8"),
            file_name=f"GUITAR_LAB_SHEET_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html",
            use_container_width=True,
        )

# ------------------------------------------------------------------------------
# ⑥ 나만의 노래 연습
# ------------------------------------------------------------------------------
elif menu == "⑥ 나만의 노래 연습":
    st.markdown("## 🎵 나만의 노래 연습실")

    with st.expander("➕ 새로운 연습곡 등록하기", expanded=False):
        with st.form("add_song_form"):
            sc1, sc2 = st.columns(2)
            s_title = sc1.text_input("곡 제목 *", placeholder="예: 너에게 난, 나에게 넌")
            s_artist = sc2.text_input("아티스트", placeholder="예: 자전거 탄 풍경")
            sc3, sc4, sc5 = st.columns([2, 1, 1])
            s_prog = sc3.text_input("코드 진행 * (하이픈 - 또는 쉼표 구분)", value="G - D - Em - Bm - C - G - Am - D")
            s_bpm = sc4.number_input("BPM", min_value=40, max_value=220, value=92)
            s_diff = sc5.selectbox("난이도", ["초급", "초중급", "중급", "고급"])

            if st.form_submit_button("🎼 연습 목록에 추가"):
                if not s_title.strip() or not s_prog.strip():
                    st.error("곡 제목과 코드 진행을 입력해 주세요.")
                else:
                    add_user_song(s_title, s_artist, s_prog, int(s_bpm), s_diff)
                    st.success(f"'{s_title}' 곡이 연습 목록에 등록되었습니다!")
                    st.rerun()

    songs_df = fetch_songs_df()
    if songs_df.empty:
        st.info("등록된 곡이 없습니다. 위에서 첫 번째 연습곡을 등록해 보세요!")
    else:
        song_titles = [f"{'✅' if r['completed'] else '🎸'} {r['title']} - {r['artist']} ({r['difficulty']})" for _, r in songs_df.iterrows()]
        sel_song_idx = st.selectbox("연습할 곡을 선택하세요", range(len(song_titles)), format_func=lambda i: song_titles[i])
        song_row = songs_df.iloc[sel_song_idx]

        st.markdown(
            f"""
            <div class="studio-card">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                    <div>
                        <span class="studio-badge">{song_row['difficulty']} | {song_row['bpm']} BPM</span>
                        <h3 style="color:#FBBF24; margin:4px 0;">{song_row['title']} <span style="font-size:1rem; color:#CBBBA6;">- {song_row['artist']}</span></h3>
                    </div>
                    <div>상태: <b>{'🎉 연습 완료' if song_row['completed'] else '🔥 연습 진행 중'}</b></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 노래 코드 진행 인터랙티브 버튼
        song_chords = [c.strip() for c in re.split(r"[,→\-]+", str(song_row["progression"])) if c.strip()]
        if "song_active_chord_idx" not in st.session_state:
            st.session_state["song_active_chord_idx"] = 0

        st.markdown("#### 🎹 코드 진행 순서 (코드를 클릭하면 하단에 운지법 다이어그램이 표시됩니다)")
        ch_cols = st.columns(min(8, max(1, len(song_chords))))
        for idx, ch in enumerate(song_chords):
            is_sel = idx == (st.session_state["song_active_chord_idx"] % len(song_chords))
            if ch_cols[idx % len(ch_cols)].button(f"{'▶ ' if is_sel else ''}{ch}", key=f"song_ch_{song_row['id']}_{idx}", use_container_width=True):
                st.session_state["song_active_chord_idx"] = idx
                st.rerun()

        focused_ch = song_chords[st.session_state["song_active_chord_idx"] % len(song_chords)]
        d_col, act_col = st.columns([1, 1.5])
        with d_col:
            st.markdown(f'<div class="studio-card" style="text-align:center;">{render_chord_diagram_svg(focused_ch, 230, 285)}</div>', unsafe_allow_html=True)
        with act_col:
            c_info = CHORD_DB.get(focused_ch, {"full_name": focused_ch, "notes": ["-"], "tips": "사용자 지정 코드입니다."})
            st.markdown(
                f"""
                <div class="studio-card">
                    <h4 style="color:#FBBF24;">선택된 마디 코드: {c_info.get('full_name', focused_ch)}</h4>
                    <p><b>구성음:</b> {' - '.join(c_info.get('notes', ['-']))}</p>
                    <p><b>연주 팁:</b> {c_info.get('tips', '')}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                if st.button("✅ 완료 상태 전환", use_container_width=True):
                    toggle_song_complete(int(song_row["id"]), int(song_row["completed"]))
                    st.rerun()
            with ac2:
                if st.button("⏱️ 이 곡 10분 연습 기록", use_container_width=True):
                    log_practice(10, focused_ch, f"곡 연습: {song_row['title']}", "보통")
                    st.success("10분 연습 기록이 저장되었습니다!")
            with ac3:
                if st.button("🗑️ 목록에서 삭제", use_container_width=True):
                    delete_user_song(int(song_row["id"]))
                    st.rerun()

# ------------------------------------------------------------------------------
# ⑦ 학습 기록 및 통계
# ------------------------------------------------------------------------------
elif menu == "⑦ 학습 기록 및 통계":
    st.markdown("## 📊 나의 기타 학습 기록 및 성장 통계")

    df_logs = fetch_practice_df()
    songs_df = fetch_songs_df()

    # 수동 연습 기록 추가 폼
    with st.expander("➕ 오늘의 오프라인 기타 연습 시간 직접 기록하기"):
        with st.form("manual_log_form"):
            lc1, lc2, lc3, lc4 = st.columns(4)
            m_chord = lc1.selectbox("연습한 대표 코드", list(CHORD_DB.keys()))
            m_min = lc2.number_input("연습 시간(분)", min_value=1, max_value=240, value=15)
            m_act = lc3.selectbox("연습 유형", ["스트로크 리듬", "코드 전환 연습", "곡 카피 연습", "지판 음계 암기"])
            m_diff = lc4.selectbox("체감 난이도", ["쉬움", "보통", "어려움"])
            if st.form_submit_button("💾 연습 기록 저장"):
                log_practice(int(m_min), m_chord, m_act, m_diff)
                st.success("학습 기록이 SQLite 데이터베이스에 영구 저장되었습니다!")
                st.rerun()

    if df_logs.empty:
        st.info("아직 저장된 연습 기록이 없습니다. 코드 사전·연습실·노래 연습에서 연습 완료 버튼을 누르거나 위에서 직접 기록해 보세요!")
    else:
        total_min = int(df_logs["minutes"].sum())
        unique_cnt = int(df_logs["chord_name"].nunique())
        top_chord = df_logs["chord_name"].value_counts().idxmax()
        hard_df = df_logs[df_logs["difficulty_felt"] == "어려움"]
        hardest_chord = hard_df["chord_name"].value_counts().idxmax() if not hard_df.empty else "없음"

        completed_songs = int(songs_df["completed"].sum()) if not songs_df.empty else 0
        total_songs = len(songs_df) if not songs_df.empty else 1
        progress_pct = min(100, int((completed_songs / max(1, total_songs)) * 50 + min(50, unique_cnt * 3)))

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("총 누적 연습 시간", f"{total_min}분")
        m2.metric("연습한 코드 종류", f"{unique_cnt}개")
        m3.metric("가장 자주 연습한 코드", top_chord)
        m4.metric("집중 보완 필요 코드", hardest_chord)

        st.markdown(f"#### 🏆 종합 학습 진행률: **{progress_pct}%**")
        st.progress(progress_pct / 100.0)

        ch_col1, ch_col2 = st.columns(2)
        with ch_col1:
            st.markdown("#### 📅 최근 7일 일별 연습 시간 (분)")
            last_7_days = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
            daily_sum = df_logs.groupby("practice_date")["minutes"].sum().reindex(last_7_days, fill_value=0)
            st.bar_chart(daily_sum, color="#F59E0B")

        with ch_col2:
            st.markdown("#### 🎸 코드별 누적 연습 분포")
            chord_sum = df_logs.groupby("chord_name")["minutes"].sum().sort_values(ascending=False).head(8)
            st.bar_chart(chord_sum, color="#10B981")

        st.markdown("#### 🗂️ 상세 학습 일지")
        st.dataframe(
            df_logs[["practice_date", "chord_name", "activity_type", "minutes", "difficulty_felt"]].rename(
                columns={
                    "practice_date": "날짜",
                    "chord_name": "연습 코드",
                    "activity_type": "활동 유형",
                    "minutes": "시간(분)",
                    "difficulty_felt": "체감 난이도",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

# ------------------------------------------------------------------------------
# ⑧ 설정
# ------------------------------------------------------------------------------
elif menu == "⑧ 설정":
    st.markdown("## ⚙️ 스튜디오 환경 설정 및 시스템 진단")

    st.markdown(
        """
        <div class="studio-card">
            <h4 style="color:#FBBF24;">🔑 외부 AI API 키 선택 설정 (미입력 시에도 모든 기본 기능 정상 작동)</h4>
            <p style="font-size:0.9rem; color:#CBBBA6;">
                GUITAR LAB은 내장된 Librosa 오디오 주파수 엔진과 OpenCV 프레임 분석기를 통해 <b>API 키 없이도</b> 영상 분석, 코드 사전, 타브 악보 생성이 모두 작동합니다.
                추후 고도화된 LLM 코칭 연동을 원할 경우 아래에 키를 임시 세션에 저장할 수 있습니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("api_settings_form"):
        gemini_key = st.text_input("Google Gemini API Key (선택 사항)", value=st.session_state["api_keys"]["gemini"], type="password")
        openai_key = st.text_input("OpenAI API Key (선택 사항)", value=st.session_state["api_keys"]["openai"], type="password")
        if st.form_submit_button("💾 설정 저장"):
            st.session_state["api_keys"]["gemini"] = gemini_key.strip()
            st.session_state["api_keys"]["openai"] = openai_key.strip()
            st.success("세션 환경 설정이 안전하게 저장되었습니다.")

    st.markdown("### 🛠️ Streamlit Cloud 라이브러리 로드 상태 진단")
    diag_data = [
        {"모듈": "OpenCV (영상 프레임/넥 탐지)", "상태": "✅ 정상 로드됨"},
        {"모듈": "Librosa (오디오 주파수/크로마/BPM)", "상태": "✅ 정상 로드됨" if LIBROSA_AVAILABLE else "⚠️ 미설치 (영상 분석 모드로 동작)"},
        {"모듈": "YouTube Transcript API (자막 추출)", "상태": "✅ 정상 로드됨" if YT_TRANSCRIPT_AVAILABLE else "⚠️ 미설치"},
        {"모듈": "SQLite 로컬 영구 저장소", "상태": f"✅ 연결됨 ({DB_PATH})"},
    ]
    st.table(pd.DataFrame(diag_data))
