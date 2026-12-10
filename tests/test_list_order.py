"""list_order: sorted keeps the frozen behaviour; shuffled varies the order per player but keeps the same names."""
from mafia_lab import game as engine
from mafia_lab.schema import Start


def make(order):
    return engine.Game(Start(players=12, provider="mock", learning="off", seed=2000, list_order=order))


def test_sorted_is_default_and_alphabetical():
    g = Start(players=12)
    assert g.list_order == "sorted"
    game = make("sorted")
    assert game.observation("Nico")["living_players"] == sorted(game.players)


def test_shuffled_same_names_different_orders():
    game = make("shuffled")
    a, b = game.observation("Nico")["living_players"], game.observation("Omar")["living_players"]
    assert sorted(a) == sorted(b) == sorted(game.players)
    assert a != sorted(a) or b != sorted(b)
    assert a != b


def test_shuffle_does_not_change_roles():
    assert make("sorted").roles == make("shuffled").roles
