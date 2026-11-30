from pathlib import Path
import pickle
import cv2
import mediapipe as mp
import numpy as np
import streamlit as st

st.set_page_config(layout='wide')

BASE_DIR = Path(__file__).resolve().parent
LANDMARKS_DIR = BASE_DIR / 'landmarks'
SERVES_DIR = BASE_DIR / 'serves'

if 'idx' not in st.session_state:
    st.session_state.idx = 0
if 'idx2' not in st.session_state:
    st.session_state.idx2 = 0
if 'is_playing' not in st.session_state:
    st.session_state.is_playing = False


def draw_sidebar(landmarks, landmarks2):
    expander_frame = st.sidebar.expander('Frame Controller', True)
    slider_play = expander_frame.empty()
    slider_play2 = expander_frame.empty()
    col1, col2 = expander_frame.columns(2)
    col3, col4 = st.sidebar.columns(2)

    max_idx1 = max(0, len(landmarks) - 1)
    max_idx2 = max(0, len(landmarks2) - 1)

    st.session_state.idx = min(st.session_state.idx, max_idx1)
    st.session_state.idx2 = min(st.session_state.idx2, max_idx2)

    if col1.button('-1'):
        st.session_state.idx = max(0, st.session_state.idx - 1)
    if col2.button('+1'):
        st.session_state.idx = min(max_idx1, st.session_state.idx + 1)
    if col1.button('-1 R'):
        st.session_state.idx2 = max(0, st.session_state.idx2 - 1)
    if col2.button('+1 R'):
        st.session_state.idx2 = min(max_idx2, st.session_state.idx2 + 1)

    if col1.button('Voltar'):
        st.session_state.is_playing = False
        st.session_state.idx = max(0, st.session_state.idx - 1)
        st.session_state.idx2 = max(0, st.session_state.idx2 - 1)

    if col2.button('Avançar'):
        st.session_state.is_playing = False
        st.session_state.idx = min(max_idx1, st.session_state.idx + 1)
        st.session_state.idx2 = min(max_idx2, st.session_state.idx2 + 1)

    if col3.button('Play'):
        st.session_state.is_playing = True
    if col4.button('Pause'):
        st.session_state.is_playing = False

    st.session_state.idx = slider_play.slider('Video 1', 0, max_idx1, st.session_state.idx)
    st.session_state.idx2 = slider_play2.slider('Video 2', 0, max_idx2, st.session_state.idx2)


def load_pickle_file(filepath: Path):
    if not filepath.exists():
        st.error(f'Arquivo não encontrado: {filepath}')
        st.stop()
    with open(filepath, 'rb') as f:
        return pickle.load(f)


@st.cache_data()
def load_data(video_name: str, video2_name: str):
    land_data = load_pickle_file(LANDMARKS_DIR / f'landmarks_{video_name}.pickle')
    land_data2 = load_pickle_file(LANDMARKS_DIR / f'landmarks_{video2_name}.pickle')
    ball = load_pickle_file(LANDMARKS_DIR / f'ball_{video_name}.pickle')
    ball2 = load_pickle_file(LANDMARKS_DIR / f'ball_{video2_name}.pickle')
    return land_data, land_data2, ball, ball2


def find_video_path(video_name: str) -> str:
    for ext in ('.mp4', '.avi', '.mov', '.mkv'):
        candidate = SERVES_DIR / f'{video_name}{ext}'
        if candidate.exists():
            return str(candidate)
    return str(SERVES_DIR / f'{video_name}.mp4')


@st.cache_resource
def load_video(video_name: str, video2_name: str):
    return {
        1: cv2.VideoCapture(find_video_path(video_name)),
        2: cv2.VideoCapture(find_video_path(video2_name)),
    }


def get_available_videos(landmarks_dir: Path) -> list[str]:
    if not landmarks_dir.exists():
        return []
    videos = []
    for file_path in landmarks_dir.glob('ball_*.pickle'):
        name = file_path.stem.replace('ball_', '', 1)
        if (landmarks_dir / f'landmarks_{name}.pickle').exists():
            videos.append(name)
    return sorted(videos)


video_files = get_available_videos(LANDMARKS_DIR)

if not video_files:
    st.error(
        f"Nenhum par de arquivos 'ball_<nome>.pickle' e 'landmarks_<nome>.pickle' foi encontrado em: {LANDMARKS_DIR}"
    )
    st.stop()

video1 = st.sidebar.selectbox('Selecione o video 1', video_files)
video2 = st.sidebar.selectbox('Selecione video 2', video_files, index=len(video_files) - 1)

render_ball = st.checkbox('Render Ball?')

body_parts = {
    'right_upper': 16,
    'left_upper': 15,
    'right_lower': 28,
    'left_lower': 27,
}

bp = st.multiselect('Shadow on', list(body_parts.keys()), ['right_upper'])

cap = load_video(video1, video2)
lands_data, lands_data2, ball, ball2 = load_data(video1, video2)

draw_sidebar(lands_data, lands_data2)