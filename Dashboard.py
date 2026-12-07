import json
from pathlib import Path

import pandas as pd
import streamlit as st
import altair as alt

from models.drivers import DRIVERS, GRID_SIZE


DRIVER_COLORS = {
    # Red Bull
    "Verstappen": "#62A8FF",
    "Hadjar": "#8DC2FF",

    # Ferrari
    "Hamilton": "#B60017",
    "Leclerc": "#FF1E2D",

    # McLaren
    "Piastri": "#FF8C1A",
    "Norris": "#FF6A00",

    # Mercedes
    "Russell": "#00D2BE",
    "Antonelli": "#00A894",

    # Aston Martin
    "Alonso": "#00B894",
    "Cpt. Franz Hermann": "#00E0A8",

    # Alpine
    "Colapinto": "#FF3DFF",
    "Gasly": "#FF66CC",

    # Haas
    "Bearman": "#BFC4C9",
    "Ocon": "#555C63",
    "Raciik53": "#858C93",

    # Williams
    "Sainz": "#1746D6",
    "Albon": "#203C9F",

    # Audi
    "Luky ladič ^^": "#FF8A8A",
    "Bortoleto": "#D95F5F",

    # Racing Bulls
    "Lawson": "#F2F2F2",
    "Lindblad": "#8C8C8C",

    # Cadillac
    "Perez": "#D9C900",
    "Marshall": "#FFF04A"
}


DATA_FILE = Path("data/championship.json")


st.set_page_config(
    page_title="F1 Championship Manager",
    page_icon="🏁",
    layout="wide"
)


def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "season": 2026,
        "current_race": 0,
        "races": []
    }


def calculate_driver_standings(data):
    standings = {
        driver: {
            "Jezdec": driver,
            "Tým": team,
            "Body": 0,
            "Výhry": 0,
            "Pódia": 0,
            **{f"_R_P{position}": 0 for position in range(1, GRID_SIZE + 1)},
            **{f"_S_P{position}": 0 for position in range(1, GRID_SIZE + 1)}
        }
        for driver, team in DRIVERS.items()
    }

    for race in data.get("races", []):
        for result in race.get("results", []):
            driver = result.get("Jezdec", "")
            team = result.get("Tým", DRIVERS.get(driver, ""))
            position = result.get("Pozice", 0)
            points = result.get("Body", 0)

            if driver not in standings:
                standings[driver] = {
                    "Jezdec": driver,
                    "Tým": team,
                    "Body": 0,
                    "Výhry": 0,
                    "Pódia": 0,
                    **{f"_R_P{position}": 0 for position in range(1, GRID_SIZE + 1)},
                    **{f"_S_P{position}": 0 for position in range(1, GRID_SIZE + 1)}
                }

            standings[driver]["Body"] += points

            if position == 1:
                standings[driver]["Výhry"] += 1

            if position <= 3:
                standings[driver]["Pódia"] += 1

            if 1 <= position <= GRID_SIZE:
                standings[driver][f"_R_P{position}"] += 1

        for sprint_result in race.get("sprint_results", []):
            sprint_driver = sprint_result.get("Jezdec", "")
            sprint_position = sprint_result.get("Sprint pozice", 0)

            if sprint_driver not in standings:
                continue

            if 1 <= sprint_position <= GRID_SIZE:
                standings[sprint_driver][f"_S_P{sprint_position}"] += 1

    table = pd.DataFrame(standings.values())

    race_tiebreak_columns = [
        f"_R_P{position}" for position in range(1, GRID_SIZE + 1)
    ]
    sprint_tiebreak_columns = [
        f"_S_P{position}" for position in range(1, GRID_SIZE + 1)
    ]

    table = table.sort_values(
        by=["Body"] + race_tiebreak_columns + sprint_tiebreak_columns,
        ascending=[False] * (1 + len(race_tiebreak_columns) + len(sprint_tiebreak_columns)),
        kind="stable"
    )

    table.insert(0, "Pořadí", range(1, len(table) + 1))
    table = table.drop(columns=race_tiebreak_columns + sprint_tiebreak_columns)

    return table

def calculate_constructor_standings(data):
    teams = sorted(set(DRIVERS.values()))

    standings = {
        team: {
            "Tým": team,
            "Body": 0,
            "Výhry": 0,
            "Pódia": 0
        }
        for team in teams
    }

    for race in data.get("races", []):
        for result in race.get("results", []):
            team = result.get("Tým", "")
            position = result.get("Pozice", 0)
            points = result.get("Body", 0)

            if team not in standings:
                standings[team] = {
                    "Tým": team,
                    "Body": 0,
                    "Výhry": 0,
                    "Pódia": 0
                }

            standings[team]["Body"] += points

            if position == 1:
                standings[team]["Výhry"] += 1

            if position <= 3:
                standings[team]["Pódia"] += 1

    table = pd.DataFrame(standings.values())

    table = table.sort_values(
        by=["Body", "Výhry", "Pódia"],
        ascending=False
    )

    table.insert(0, "Pořadí", range(1, len(table) + 1))

    return table


def calculate_driver_points_history(data):
    totals = {
        driver: 0
        for driver in DRIVERS.keys()
    }

    rows = []

    for race in data.get("races", []):
        for result in race.get("results", []):
            driver = result.get("Jezdec")
            points = result.get("Body", 0)

            if driver not in totals:
                totals[driver] = 0

            totals[driver] += points

        row = {
            "Závod": race.get("race", ""),
            "Číslo závodu": race.get("race_number", len(rows) + 1)
        }

        for driver, points in totals.items():
            row[driver] = points

        rows.append(row)

    columns = ["Závod", "Číslo závodu"] + list(totals.keys())

    if not rows:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(rows, columns=columns)


def render_centered_table(df):
    styled_html = (
        df.to_html(index=False, escape=False)
        .replace(
            '<table border="1" class="dataframe">',
            '<table class="custom-table">'
        )
    )

    st.markdown(
        """
        <style>
        .custom-table {
            width: 100%;
            margin-left: auto;
            margin-right: auto;
            border-collapse: collapse;
            table-layout: auto;
            font-size: 14px;
        }

        .custom-table th {
            text-align: center !important;
            padding: 7px 5px;
            background-color: #1f222b;
            border: 1px solid #333842;
            white-space: normal;
            overflow-wrap: anywhere;
        }

        .custom-table td {
            text-align: center !important;
            padding: 7px 5px;
            border: 1px solid #333842;
            white-space: normal;
            overflow-wrap: anywhere;
        }

        .custom-table tr:nth-child(even) {
            background-color: rgba(255, 255, 255, 0.03);
        }

        .custom-table tr:nth-child(odd) {
            background-color: rgba(255, 255, 255, 0.01);
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(styled_html, unsafe_allow_html=True)


def render_driver_points_chart(data):
    st.subheader("📈 Vývoj bodů jezdců")

    points_history = calculate_driver_points_history(data)

    if points_history.empty:
        st.info("Graf vývoje bodů se zobrazí po prvním uloženém závodě.")
        return

    chart_long = points_history.melt(
        id_vars=["Závod", "Číslo závodu"],
        var_name="Jezdec",
        value_name="Body"
    )

    # V grafu zobrazujeme pouze čtyři lidské jezdce.
    human_drivers = [
        "Marshall",
        "Cpt. Franz Hermann",
        "Luky ladič ^^",
        "Raciik53",
    ]
    chart_long = chart_long[chart_long["Jezdec"].isin(human_drivers)].copy()

    # Raciik53 nastoupil až od 12. závodu, proto dřívější závody
    # z jeho datové řady úplně vynecháme.
    chart_long = chart_long[
        ~(
            (chart_long["Jezdec"] == "Raciik53")
            & (chart_long["Číslo závodu"] < 12)
        )
    ]

    chart = (
        alt.Chart(chart_long)
        .mark_line(
            point=alt.OverlayMarkDef(
                filled=True,
                size=80
            )
        )
        .encode(
            x=alt.X(
                "Číslo závodu:Q",
                title="Závod",
                scale=alt.Scale(
                    domain=[1, 24]
                ),
                axis=alt.Axis(
                    tickMinStep=1
                )
            ),
            y=alt.Y(
                "Body:Q",
                title="Body",
                scale=alt.Scale(
                    domainMin=0,
                    zero=True
                )
            ),
            color=alt.Color(
                "Jezdec:N",
                title="Jezdec",
                scale=alt.Scale(
                    domain=human_drivers,
                    range=[DRIVER_COLORS[driver] for driver in human_drivers]
                ),
                legend=alt.Legend(
                    orient="bottom",
                    direction="horizontal",
                    columns=4,
                    labelLimit=0,
                    symbolSize=120,
                    labelFontSize=15,
                    title="Jezdec",
                    columnPadding=35,
                    labelOffset=6
                )
            ),
            tooltip=[
                "Číslo závodu:Q",
                "Závod:N",
                "Jezdec:N",
                "Body:Q"
            ]
        )
        .properties(
            height=450
        )
    )

    st.altair_chart(
        chart,
        width="stretch"
    )


data = load_data()

driver_table = calculate_driver_standings(data)
constructor_table = calculate_constructor_standings(data)

races_done = len(data.get("races", []))
total_races = 24


st.title("🏁 F1 Championship Manager")
st.subheader(f"Sezóna {data['season']}")

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Odjeté závody", f"{races_done} / {total_races}")

with col2:
    leader_driver = driver_table.iloc[0]
    st.metric(
        "Lídr jezdců",
        leader_driver["Jezdec"],
        f"{leader_driver['Body']} bodů"
    )

with col3:
    leader_team = constructor_table.iloc[0]
    st.metric(
        "Lídr konstruktérů",
        leader_team["Tým"],
        f"{leader_team['Body']} bodů"
    )


st.divider()

if races_done == 0:
    st.info("Zatím není uložený žádný závod.")
else:
    last_race = data["races"][-1]

    st.header("🏆 Poslední závod")
    st.subheader(last_race["race"])

    last_results = pd.DataFrame(last_race["results"])
    podium = last_results.head(3)

    col1, col2, col3 = st.columns(3)

    with col1:
        winner = podium.iloc[0]
        st.metric("🥇 Vítěz", winner["Jezdec"], f"{winner['Body']} bodů")

    with col2:
        second = podium.iloc[1]
        st.metric("🥈 Druhé místo", second["Jezdec"], f"{second['Body']} bodů")

    with col3:
        third = podium.iloc[2]
        st.metric("🥉 Třetí místo", third["Jezdec"], f"{third['Body']} bodů")

    st.divider()

render_driver_points_chart(data)

st.divider()

top_drivers = driver_table.head(5)[
    [
        "Pořadí",
        "Jezdec",
        "Tým",
        "Body",
        "Výhry",
        "Pódia"
    ]
]

top_constructors = constructor_table.head(5)[
    [
        "Pořadí",
        "Tým",
        "Body",
        "Výhry",
        "Pódia"
    ]
]

# Responzivní rozložení: na širších obrazovkách vedle sebe,
# na telefonech pod sebou.
drivers_html = top_drivers.to_html(index=False, escape=False, classes="custom-table")
constructors_html = top_constructors.to_html(index=False, escape=False, classes="custom-table")

st.markdown(
    """
    <style>
    .standings-responsive-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.5rem;
        align-items: start;
        width: 100%;
    }

    .standings-responsive-grid .standings-panel {
        min-width: 0;
        overflow-x: auto;
    }

    .standings-responsive-grid h3 {
        margin-top: 0;
        margin-bottom: 0.8rem;
    }

    .standings-responsive-grid .custom-table {
        width: 100%;
        margin: 0;
        border-collapse: collapse;
        table-layout: auto;
        font-size: 14px;
    }

    .standings-responsive-grid .custom-table th {
        text-align: center !important;
        padding: 7px 5px;
        background-color: #1f222b;
        border: 1px solid #333842;
        white-space: normal;
        overflow-wrap: anywhere;
    }

    .standings-responsive-grid .custom-table td {
        text-align: center !important;
        padding: 7px 5px;
        border: 1px solid #333842;
        white-space: normal;
        overflow-wrap: anywhere;
    }

    .standings-responsive-grid .custom-table tr:nth-child(even) {
        background-color: rgba(255, 255, 255, 0.03);
    }

    .standings-responsive-grid .custom-table tr:nth-child(odd) {
        background-color: rgba(255, 255, 255, 0.01);
    }

    @media (max-width: 768px) {
        .standings-responsive-grid {
            grid-template-columns: minmax(0, 1fr);
            gap: 1.25rem;
        }

        .standings-responsive-grid .custom-table {
            font-size: 12px;
        }

        .standings-responsive-grid .custom-table th,
        .standings-responsive-grid .custom-table td {
            padding: 6px 4px;
        }
    }
    </style>
    <div class="standings-responsive-grid">
        <section class="standings-panel">
            <h3>👤 TOP 5 jezdců</h3>
    """ + drivers_html + """
        </section>
        <section class="standings-panel">
            <h3>🏭 TOP 5 konstruktérů</h3>
    """ + constructors_html + """
        </section>
    </div>
    """,
    unsafe_allow_html=True
)
