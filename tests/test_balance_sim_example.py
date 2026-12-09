"""Seeded headless balance test for three waves, with combat and an economy."""

from collections import Counter
from dataclasses import dataclass
from random import Random
from time import perf_counter


WAVES = ((8, "flank"), (9, "heavy"), (10, "light"))
COST = {"light": 0, "heavy": 2, "flank": 1, "guard": 0}
TRIALS = 1_000
TURN_LIMIT = 6


@dataclass(frozen=True)
class State:
    wave: int = 0
    coins: int = 1
    defeated: bool = False


def legal_actions(state):
    return [action for action, cost in COST.items() if cost <= state.coins]


def damage(state, action):
    enemy_hp, weakness = WAVES[state.wave]
    return enemy_hp - 1 if action == weakness else 2


def step(state, action, rng):
    """Apply one turn. The caller supplies the combat roll, from 0 through 99."""
    if state.defeated or state.wave == len(WAVES):
        return state
    if action not in legal_actions(state):
        raise ValueError(f"Unaffordable action: {action}")

    enemy_hp, _ = WAVES[state.wave]
    coins = state.coins - COST[action]
    dealt = damage(state, action) + (rng < 87)
    if dealt < enemy_hp:
        return State(state.wave, coins, defeated=True)
    return State(state.wave + 1, coins + 2)


def random_bot(_state, actions, rng):
    return rng.choice(actions)


def greedy_bot(state, actions, _rng):
    return max(actions, key=lambda action: (damage(state, action), -COST[action]))


def simulate(bot, seed):
    combat_rng = Random(seed)
    bot_rng = Random(seed + TRIALS)
    state = State()
    for _ in range(TURN_LIMIT):
        actions = legal_actions(state)
        if not actions:
            return "softlock"
        next_state = step(state, bot(state, actions, bot_rng), combat_rng.randrange(100))
        if next_state.defeated:
            return "defeat"
        if next_state.wave == len(WAVES):
            return "clear"
        if next_state == state:
            return "softlock"
        state = next_state
    return "softlock"


def test_monte_carlo_balance():
    start = perf_counter()
    for bot, minimum, maximum in ((random_bot, 0, 100), (greedy_bot, 550, 750)):
        results = Counter()
        softlock_seed = None
        for seed in range(TRIALS):
            outcome = simulate(bot, seed)
            results[outcome] += 1
            if outcome == "softlock" and softlock_seed is None:
                softlock_seed = seed
        assert results["softlock"] == 0, (bot.__name__, softlock_seed, results)
        assert minimum <= results["clear"] <= maximum, (bot.__name__, results)
    assert perf_counter() - start < 2
