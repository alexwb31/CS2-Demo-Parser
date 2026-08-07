"""Compute per-player statistics from an awpy parsed CS2 demo"""
from collections import defaultdict
import polars as pl
from awpy import stats as awpy_stats

from cs2demo.models import PlayerData

def _get_canonical_names(ticks: pl.DataFrame) -> dict[int, str]:
    """Return each steamid's earliest-seen display name.

    """
    first_seen_df = ticks.sort("tick").group_by("steamid").first()
    return dict(first_seen_df.select("steamid", "name").rows())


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
    """Return (duels_won, duels_lost) dicts keyed by steamid.

    An opening duel is the first kill of each round, by tick. Get one
    row per round_num (sort by tick, group_by round_num, take first)
    before looping, rather than scanning every kill per round.
    """
    opening_duels_df = kills.sort("tick").group_by("round_num").first().sort("round_num").select("attacker_steamid","victim_steamid","round_num")

    duels_won = defaultdict(list)
    duels_lost = defaultdict(list)

    for row in opening_duels_df.iter_rows(named=True):
        duels_won[row["attacker_steamid"]].append(row["round_num"])
        duels_lost[row["victim_steamid"]].append(row["round_num"])

    return (dict(duels_won), dict(duels_lost))


def build_scoreboard(dem) -> list[PlayerData]:
    """Build one PlayerData per steamid present in the parsed demo.

    Pulls dmg/n_rounds from awpy_stats.adr(dem) (side == "all"
    rows only), rating from awpy_stats.rating(dem), kast from
    awpy_stats.kast(dem), and merges with all the lookups above,
    keyed by steamid throughout.
    """
    adr_data = awpy_stats.adr(dem).filter(pl.col("side") == "all")
    dmg_lookup = dict(adr_data.select("steamid", "dmg").rows())
    rounds_lookup = dict(adr_data.select("steamid", "n_rounds").rows())

    rating_data = awpy_stats.rating(dem).filter(pl.col("side") == "all")
    rating_lookup = dict(rating_data.select("steamid", "rating").rows())

    kast_data = awpy_stats.kast(dem).filter(pl.col("side") == "all")
    kast_lookup = dict(kast_data.select("steamid", "kast").rows())

    name_lookup = _get_canonical_names(dem.ticks)
    start_side_lookup = _get_start_sides(dem.ticks)
    coach_ids = _get_coach_steamids(dem.ticks)

    kills_lookup = _get_kill_counts(dem.kills)
    deaths_lookup = _get_death_counts(dem.kills)
    assists_lookup = _get_assist_counts(dem.kills)

    rounds_openers_won_lookup, rounds_openers_lost_lookup = _get_opening_duels(dem.kills)

    scoreboard = []

    for steamid in name_lookup:
        player = PlayerData(
            name = name_lookup[steamid],
            steamid = steamid,
            start_side = start_side_lookup[steamid],
            is_coach = steamid in coach_ids,
            kills = kills_lookup.get(steamid, 0),
            assists = assists_lookup.get(steamid, 0),
            deaths = deaths_lookup.get(steamid, 0),
            total_dmg = dmg_lookup[steamid],
            rounds_played = rounds_lookup[steamid],
            not_hltv_rating = rating_lookup.get(steamid, 0.0),
            kast = kast_lookup[steamid],
            rounds_openers_won = rounds_openers_won_lookup.get(steamid, []),
            rounds_openers_lost = rounds_openers_lost_lookup.get(steamid, [])
        )
        scoreboard.append(player)

    return scoreboard


def main():
    pass
    # dem = load_demo("DEMOS/aura.dem")
    # print("loaded aura dem")
    # sb = build_scoreboard(dem)
    # for player in sb:
    #     print(player)
    #     print(player.adr)

if __name__ == "__main__":
    main()