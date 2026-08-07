from cs2demo.parser import load_demo
from cs2demo.stats import build_scoreboard
from cs2demo.models import PlayerData
from tabulate import tabulate
import argparse
import sys

SORT_FIELDS = {
    "kills": "kills",
    "deaths": "deaths",
    "adr": "adr",
    "rating": "not_hltv_rating",
    "kast": "kast",
    "entries": "openers_won"
}

def build_parser():
    parser = argparse.ArgumentParser(
        description="Parses a CS2 demo and prints or exports a match scoreboard."
    )
    parser.add_argument("demo_path", help="Location of .dem file to analyze")
    parser.add_argument(
        "--export",
        choices=["csv", "json"],
        help="Exports a scoreboard as a selected filetype rather than printing it"
    )
    parser.add_argument(
        "--show-coaches",
        action="store_true",
        help="Displays coaches in the printed scoreboard"
    )
    parser.add_argument(
        "--top",
        type=int,
        help="Shows the top N players by rating"
    )
    parser.add_argument(
        "--sort",
        choices=list(SORT_FIELDS),
        help="Sorts scoreboard by specified stat"
    )
    return parser


def _to_table_rows(players, name_width=None):
    """Convert PlayerData objects into tabulate-ready row dicts.

    If name_width is given, names are left-padded to that width so
    multiple separately-printed tables can share consistent alignment.
    """
    return [
        {"Name": p.name.ljust(name_width) if name_width else p.name,
         "K": p.kills, "D": p.deaths, "A": p.assists,
         "ADR": p.adr, "Rating": p.not_hltv_rating, "KAST": p.kast}
        for p in players
    ]


def _print_team_scoreboard(players, show_coaches=False):
    """Default view: real players grouped by start_side, kill sorted
    within each group. Coaches excluded unless show_coaches is True.
    """
    visible = [p for p in players if not p.is_coach or show_coaches]
    name_width = max(len(p.name) for p in visible)

    team_a = sorted(
        (p for p in visible if p.start_side == "ct"),
        key=lambda p: p.kills, reverse=True,
    )
    team_b = sorted(
        (p for p in visible if p.start_side == "t"),
        key=lambda p: p.kills, reverse=True,
    )

    print("Team A (started CT)")
    print(tabulate(_to_table_rows(team_a, name_width), headers="keys", floatfmt=".2f", preserve_whitespace=True))
    print()
    print("Team B (started T)")
    print(tabulate(_to_table_rows(team_b, name_width), headers="keys", floatfmt=".2f", preserve_whitespace=True))


def _print_flat_scoreboard(players, args):
    """One flat list, sorted by args.sort (default 'kills' if not
    given) via SORT_FIELDS, truncated to args.top if given. Coaches
    excluded unless args.show_coaches is True.
    """
    sort_key = SORT_FIELDS[args.sort or "kills"]
    visible = [p for p in players if not p.is_coach or args.show_coaches]
    sorted_players = sorted(visible, key=lambda p: getattr(p, sort_key), reverse=True)
    if args.top != None:
        sorted_players = sorted_players[(-args.top):]

    print(tabulate(_to_table_rows(sorted_players), headers="keys", floatfmt=".2f"))


def _export_scoreboard(players, export_format, demo_path):
    """Write every player (coaches included, no sort/top applied) to
    CSV or JSON, filename derived from demo_path's stem.
    """
    ...

def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        dem = load_demo(args.demo_path)
    except (ValueError, FileNotFoundError, RuntimeError) as e:
        sys.exit(f"Error: {e}")

    players = build_scoreboard(dem)

    if args.export:
        _export_scoreboard(players, args.export, args.demo_path)
        return

    if args.sort or args.top:
        _print_flat_scoreboard(players, args)

    else:
        _print_team_scoreboard(players, args.show_coaches)


if __name__ == "__main__":
    main()