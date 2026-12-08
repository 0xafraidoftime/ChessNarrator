from io import StringIO
import chess.pgn


def load_games(pgn_text: str):
    """Parse every game in a PGN string, preserving headers and variations."""
    stream = StringIO(pgn_text)
    games = []
    while True:
        game = chess.pgn.read_game(stream)
        if game is None:
            break
        if game.errors:
            messages = "; ".join(str(error) for error in game.errors)
            raise ValueError(f"PGN contains parsing errors: {messages}")
        games.append(game)
    return games
