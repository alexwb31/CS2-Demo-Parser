"""Compute per-player statistics from an awpy parsed CS2 demo"""

import polars as pl
from awpy import stats as awpy_stats

from cs2demo.models import PlayerData


def _get_coach_steamids(ticks: pl.DataFrame, threshold: float = 0.5) -> set[int]:
    """Return steamids classified as coaches.

    A steamid is a coach if the fraction of its ticks with a blank/null
    'place' value meets or exceeds 'threshold'. Real players occupy the
    map and have 'place' populated almost every tick; coaches never do.
    """
    empty_place_df = ticks.group_by("steamid").agg(
        (pl.col("place") == "").sum().alias("empty_places"),
        pl.len().alias("total_ticks"),
    )
    coaches = empty_place_df.filter(
        (pl.col("empty_places") / pl.col("total_ticks")) >= threshold
    )
    return set(coaches["steamid"])



def _get_start_sides(ticks: pl.DataFrame) -> dict[int, str]:
    """Return each steamid's 'side' value during the first round.

    Used to derive 'start_side' on PlayerData, and stable team grouping.
    """
    first_round_df = ticks.filter(pl.col("round_num") == 1).sort("tick")
    first_player_df = first_round_df.group_by("steamid").first()
    return dict(first_player_df.select("steamid", "side").rows())



def _get_kill_counts(kills: pl.DataFrame) -> dict[int, int]:
    """Return {steamid: kill count}, grouped on attacker_steamid.

    Steamids with zero kills won't appear in the grouped result;
    callers should default missing keys to 0.
    """
    real_kills = kills.filter(pl.col("attacker_steamid").is_not_null())
    kill_count_df = real_kills.group_by("attacker_steamid").agg(pl.len().alias("kills"))
    return dict(kill_count_df.select("attacker_steamid", "kills").rows())


def _get_death_counts(kills: pl.DataFrame) -> dict[int, int]:
    """Return {steamid: death count}, grouped on victim_steamid.

    Steamids with zero deaths won't appear in the grouped result;
    callers should default missing keys to 0.
    """
    death_count_df = kills.group_by("victim_steamid").agg(pl.len().alias("deaths"))
    return dict(death_count_df.select("victim_steamid", "deaths").rows())


def _get_assist_counts(kills: pl.DataFrame) -> dict[int, int]:
    """Return {steamid: assist count}, grouped on assister_steamid.

    Filter out null assister_steamid rows before grouping (not every
    kill has an assist). Same missing steamid means zero caveat.
    """
    real_assists = kills.filter(pl.col("assister_steamid").is_not_null())
    assist_count_df = real_assists.group_by("assister_steamid").agg(pl.len().alias("assists"))
    return dict(assist_count_df.select("assister_steamid", "assists").rows())

def _get_opening_duels(kills: pl.DataFrame) -> tuple[dict[int, list[int]], dict[int, list[int]]]:
    """Return (rounds_won, rounds_lost) dicts keyed by steamid.

    An opening duel is the first kill of each round, by tick. Get one
    row per round_num (sort by tick, group_by round_num, take first)
    before looping, rather than scanning every kill per round.
    """
    ...


def build_scoreboard(dem) -> list[PlayerData]:
    """Build one PlayerData per steamid present in the parsed demo.

    Pulls dmg/n_rounds from awpy_stats.adr(dem) (side == "all"
    rows only), rating from awpy_stats.rating(dem), kast from
    awpy_stats.kast(dem), and merges with all the lookups above,
    keyed by steamid throughout.
    """
    ...

