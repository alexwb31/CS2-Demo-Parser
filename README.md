# CS2 Demo Data and Analytics tool

## WARNING: Python 3.13 REQUIRED or awpy gets ANGRY ( ｡ •̀ ᴖ •́ ｡)

A small CLI Demo parsing utility built on awpy.

Parses demos with typed error handling. Stores full match stats (kills, deaths, assists, ADR, KAST, rating, opening duels) as CSV or JSON exports. Can display a team wise or flat sortable scoreboard to the console.

## To Setup

```
py install 3.13 #IF NEEDED
py -3.13 -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

## To Use

`python main.py --help`

## Example

`python main.py DEMOS/match.dem`

Will output something like:
```
Team A (started CT)
Name        K    D    A     ADR    Rating    KAST
--------  ---  ---  ---  ------  --------  ------
m0NESY     22   10    5   97.81      1.71   90.48
kyousuke   19   15    7  110.76      1.44   80.95
NiKo       18   11    6   80.62      1.40   80.95
TeSeS       7   14    4   42.43      0.74   80.95
karrigan    6   16    5   37.24      0.53   66.67

Team B (started T)
Name        K    D    A    ADR    Rating    KAST
--------  ---  ---  ---  -----  --------  ------
FalleN     18   15    4  85.48      1.24   71.43
YEKINDAR   16   17    5  86.24      1.14   76.19
molodoy    12   14    4  56.52      0.99   80.95
yuurih     10   15    7  68.43      0.87   71.43
KSCERATO   10   13    2  47.95      0.79   66.67
```

`python main.py DEMOS/match.dem --export json`

Will export a json file containing player stats (See example.json)

## TODOs

- TODO: Add support for tracking stats regarding clutches and grenades

- TODO: Add a list that tracks which side won each round and display this information inbetween the teams on _print_team_scoreboard()