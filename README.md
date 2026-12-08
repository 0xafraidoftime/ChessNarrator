# ♟️ ChessNarrator

**Turn PGN files and engine variations into human chess commentary.**

ChessNarrator is a local-first Streamlit application that reads PGN games and uses an
LLM to explain the moves in natural chess language. It aims to explain *why* moves matter,
not merely rewrite algebraic notation.

## Features

- Upload PGN files containing one or multiple games.
- Select a game and generate coach-style, move-by-move commentary.
- Explain plans, threats, tactical ideas, positional consequences and turning points.
- Optional Stockfish analysis to provide engine context.
- Export the finished commentary as Markdown.
- Run locally with Ollama; your PGN does not need to be sent to a hosted service.

## Example commentary style

**12. Nf3 — White develops**

White brings the knight into the game, improving control over central squares and
supporting future kingside coordination.

**Why it matters:** Development is useful when it improves piece activity while
supporting a concrete plan. The move also prepares White to contest key central squares.

**What to watch:** Black may challenge White's central control or seek counterplay
before White consolidates.

The exact explanation depends on the position; the application sends the actual board
positions to the model rather than relying on a generic move dictionary.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running
- A model downloaded in Ollama, such as `llama3.1`
- Optional: [Stockfish](https://stockfishchess.org/) installed for engine analysis

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ChessNarrator.git
cd ChessNarrator
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Ollama and download a model

Install Ollama from https://ollama.com/, then run:

```bash
ollama pull llama3.1
```

Make sure the Ollama service is running. The default local endpoint is
`http://localhost:11434`.

### 5. Run ChessNarrator

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, upload a `.pgn` file, select a game, and
click **Generate chess commentary**.

## Optional Stockfish analysis

Install Stockfish and make its executable available on your PATH, or enter its full
path in the app's sidebar. Enable **Analyse with Stockfish** to attach an evaluation
and best-move context to each position before the played move.

Stockfish is optional. ChessNarrator still generates commentary without it.

## Project structure

```text
ChessNarrator/
├── app.py
├── chessnarrator/
│   ├── __init__.py
│   ├── commentary.py
│   ├── engine.py
│   ├── exporters.py
│   └── pgn_reader.py
├── tests/
│   └── test_pgn_reader.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## How it works

1. `pgn_reader.py` parses PGN games using `python-chess`.
2. `engine.py` optionally analyses each pre-move position with Stockfish.
3. `commentary.py` builds position-aware chunks and asks the configured Ollama model
   to explain the played moves.
4. `exporters.py` formats the result as a downloadable Markdown document.
5. `app.py` provides the Streamlit interface.

Long games are split into sections to avoid sending an entire game in one model request.
A short narrative excerpt from the preceding section is included to preserve continuity.

## Run tests

```bash
pytest
```

## Important limitations

- LLM commentary is an interpretation, not a proof. Always verify critical tactical
  claims on a board or with an engine.
- The optional Stockfish evaluation is taken before each played move. This first version
  does not yet classify every move automatically as a blunder, inaccuracy or missed win.
- PGN variations and annotations are preserved by the parser, but commentary currently
  follows the main line only.
- Commentary quality depends on the selected Ollama model and its chess reasoning ability.
- Stockfish must be installed separately; it is not bundled with this repository.

## Roadmap

- [ ] Automatic blunder / inaccuracy / brilliant-move classification
- [ ] Side-by-side interactive board with commentary
- [ ] Explain alternative engine lines and candidate moves
- [ ] Opening recognition and opening-plan summaries
- [ ] PDF export
- [ ] Hosted LLM provider support
- [ ] Downloadable annotated PGN with natural-language comments

## License

MIT. See [LICENSE](LICENSE).
