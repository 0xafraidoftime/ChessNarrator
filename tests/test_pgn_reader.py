from chessnarrator.pgn_reader import load_games

def test_loads_single_game():
    pgn = """[Event "Test"]
[White "Alice"]
[Black "Bob"]
[Result "1-0"]

1. e4 e5 2. Nf3 Nc6 1-0
"""
    games = load_games(pgn)
    assert len(games) == 1
    assert games[0].headers["White"] == "Alice"
    assert len(list(games[0].mainline_moves())) == 4


def test_loads_multiple_games():
    pgn = """[Event "One"]
[Result "*"]

1. e4 *

[Event "Two"]
[Result "*"]

1. d4 *
"""
    assert len(load_games(pgn)) == 2
