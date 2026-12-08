from __future__ import annotations

import json
import requests
import chess
import chess.pgn
from io import StringIO


SYSTEM_PROMPT = """You are an experienced chess coach and commentator.
Explain chess in natural, precise, human language. The reader knows the rules and basic
strategy, so do not explain elementary piece movement. Be insightful without being
needlessly verbose or inventing tactics.

For each move in the supplied played game:
- explain the move's purpose and the position-specific idea;
- explain tactical consequences, threats, defensive resources, or strategic trade-offs
  when they are genuinely supported by the position;
- distinguish a forced line from a plausible plan;
- mention what the opponent is trying to do when useful;
- identify mistakes only when the supplied engine evidence supports that judgment.

Do not claim a move is a blunder merely because it is not the engine's first choice.
Do not invent engine evaluations, variations, threats, or motives. If the reason is
unclear, say so and describe the observable positional effect.
Use algebraic notation alongside the move number. Write approachable coach-style prose.
Return Markdown with a short section heading and move-by-move bullets.
"""


def _position_context(game, start_ply: int, end_ply: int, engine_data=None):
    board = game.board()
    moves = list(game.mainline_moves())
    for move in moves[:start_ply]:
        board.push(move)

    rows = []
    for ply in range(start_ply, min(end_ply, len(moves))):
        move = moves[ply]
        san = board.san(move)
        fen_before = board.fen()
        side = "White" if board.turn == chess.WHITE else "Black"
        item = {
            "ply": ply,
            "move_number": board.fullmove_number,
            "side": side,
            "san": san,
            "fen_before": fen_before,
        }
        if engine_data and ply in engine_data:
            item["engine"] = engine_data[ply]
        board.push(move)
        item["fen_after"] = board.fen()
        rows.append(item)
    return rows


class CommentaryGenerator:
    def __init__(self, base_url="http://localhost:11434", model="llama3.1", timeout=240):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.session = requests.Session()

    def _ask_ollama(self, messages):
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.25}
        }
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(
                f"Could not reach Ollama at {url}. Start Ollama and run "
                f"'ollama pull {self.model}'. Details: {exc}"
            ) from exc
        data = response.json()
        return data.get("message", {}).get("content", "").strip()

    def generate_game(self, game, chunk_size=10, engine_data=None, progress_callback=None):
        moves = list(game.mainline_moves())
        if not moves:
            raise ValueError("This PGN game contains no moves.")

        sections = []
        total = (len(moves) + chunk_size - 1) // chunk_size
        previous_summary = "This is the beginning of the game."
        for section_index, start in enumerate(range(0, len(moves), chunk_size), start=1):
            end = min(start + chunk_size, len(moves))
            context = _position_context(game, start, end, engine_data)
            headers = dict(game.headers)
            user_prompt = f"""
Game headers: {json.dumps(headers, ensure_ascii=False)}
Moves {start + 1} through {end} in ply order (one ply is one half-move):
{json.dumps(context, ensure_ascii=False, indent=2)}

Narrative context from earlier sections:
{previous_summary}

Write commentary for every move in this section. Keep move numbering correct:
use the supplied move_number and side. Explain the actual played move, not a hypothetical
best move. Use the FENs as position context. If engine data is present, interpret it
carefully from the side-to-move perspective noted in the data. End with a brief
"Position after this section" paragraph explaining the plans and imbalances.
"""
            commentary = self._ask_ollama([
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ])
            if not commentary:
                raise RuntimeError(f"The model returned empty commentary for section {section_index}.")
            title = f"Moves {start // 2 + 1}–{(end - 1) // 2 + 1}"
            sections.append({"title": title, "commentary": commentary})
            previous_summary = commentary[-1800:]
            if progress_callback:
                progress_callback(section_index, total)
        return sections
