from __future__ import annotations

import streamlit as st
from ChessNarrator.pgn_reader import load_games
from ChessNarrator.commentary import CommentaryGenerator
from ChessNarrator.engine import analyse_game
from ChessNarrator.exporters import commentary_to_markdown

st.set_page_config(page_title="ChessNarrator", page_icon="♟️", layout="wide")
st.title("♟️ ChessNarrator")
st.caption("Turn PGN files and engine variations into understandable chess commentary.")

with st.sidebar:
    st.header("Commentary settings")
    model = st.text_input("Ollama model", value="llama3.1")
    ollama_url = st.text_input("Ollama URL", value="http://localhost:11434")
    chunk_size = st.slider("Moves per commentary section", 4, 20, 10, 2)
    st.divider()
    st.header("Optional engine analysis")
    use_engine = st.checkbox("Analyse with Stockfish", value=False)
    stockfish_path = st.text_input("Stockfish executable path", value="stockfish")
    engine_depth = st.slider("Engine depth", 8, 24, 14) if use_engine else 14

uploaded = st.file_uploader("Upload a PGN file", type=["pgn"])
if uploaded:
    raw = uploaded.getvalue().decode("utf-8-sig", errors="replace")
    try:
        games = load_games(raw)
    except Exception as exc:
        st.error(f"Could not read this PGN: {exc}")
        st.stop()

    if not games:
        st.warning("No games were found in this PGN file.")
        st.stop()

    labels = []
    for i, game in enumerate(games):
        headers = game.headers
        white = headers.get("White", "White")
        black = headers.get("Black", "Black")
        date = headers.get("Date", "Unknown date")
        labels.append(f"{i + 1}. {white} vs {black} ({date})")
    selected = st.selectbox("Choose a game", range(len(games)), format_func=lambda i: labels[i])
    game = games[selected]

    c1, c2, c3 = st.columns(3)
    c1.metric("Moves", game.end().ply() // 2 + (1 if game.end().ply() % 2 else 0))
    c2.metric("Result", game.headers.get("Result", "*"))
    c3.metric("Players", f"{game.headers.get('White', 'White')} / {game.headers.get('Black', 'Black')}")

    if st.button("Generate chess commentary", type="primary", use_container_width=True):
        progress = st.progress(0, text="Preparing the game...")
        engine_data = None
        if use_engine:
            try:
                engine_data = analyse_game(game, stockfish_path, engine_depth)
            except Exception as exc:
                st.warning(f"Stockfish analysis was unavailable: {exc}. Continuing without engine evaluations.")

        generator = CommentaryGenerator(base_url=ollama_url, model=model)
        try:
            sections = generator.generate_game(game, chunk_size=chunk_size, engine_data=engine_data,
                                               progress_callback=lambda n, total: progress.progress(
                                                   min(n / max(total, 1), 1.0),
                                                   text=f"Writing commentary: section {n} of {total}"))
            st.session_state["commentary"] = sections
            st.session_state["game_headers"] = dict(game.headers)
            st.session_state["game_pgn"] = raw
            progress.progress(1.0, text="Commentary complete!")
        except Exception as exc:
            st.error(str(exc))
            st.info("Make sure Ollama is running and the selected model has been downloaded.")
            st.stop()

if "commentary" in st.session_state:
    st.divider()
    headers = st.session_state.get("game_headers", {})
    st.subheader(f"{headers.get('White', 'White')} vs {headers.get('Black', 'Black')}")
    all_md = commentary_to_markdown(headers, st.session_state["commentary"])
    st.download_button("Download commentary (.md)", all_md, file_name="chess-commentary.md",
                       mime="text/markdown")
    for section in st.session_state["commentary"]:
        with st.expander(section["title"], expanded=True):
            st.markdown(section["commentary"])
