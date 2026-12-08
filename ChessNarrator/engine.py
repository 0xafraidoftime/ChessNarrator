from __future__ import annotations

import chess
import chess.engine


def analyse_game(game, engine_path: str = "stockfish", depth: int = 14):
    """
    Analyse positions before each played move.
    Returns lightweight per-ply metadata; Stockfish is optional.
    """
    results = {}
    board = game.board()
    try:
        engine = chess.engine.SimpleEngine.popen_uci(engine_path)
    except (OSError, chess.engine.EngineError) as exc:
        raise RuntimeError(f"Could not start Stockfish at '{engine_path}': {exc}") from exc

    try:
        for ply, move in enumerate(game.mainline_moves()):
            info = engine.analyse(board, chess.engine.Limit(depth=depth))
            score = info.get("score")
            if score is not None:
                pov_score = score.pov(board.turn).score(mate_score=100000)
                results[ply] = {
                    "score_cp": pov_score,
                    "best_move": board.variation_san([info["pv"][0]]) if info.get("pv") else None,
                    "played_move": board.san(move),
                }
            board.push(move)
    finally:
        engine.quit()
    return results
