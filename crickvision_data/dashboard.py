import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CrickVision",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    batting = pd.read_csv("batting_summary.csv")
    bowling = pd.read_csv("bowling_summary.csv")
    matches = pd.read_csv("match_schedule_results.csv")
    players = pd.read_csv("world_cup_players_info.csv")

    # Convert batting columns to numeric
    batting["Runs"] = pd.to_numeric(
        batting["Runs"], errors="coerce"
    ).fillna(0)

    batting["Balls"] = pd.to_numeric(
        batting["Balls"], errors="coerce"
    ).fillna(0)

    batting["4s"] = pd.to_numeric(
        batting["4s"], errors="coerce"
    ).fillna(0)

    batting["6s"] = pd.to_numeric(
        batting["6s"], errors="coerce"
    ).fillna(0)

    batting["Strike_Rate"] = pd.to_numeric(
        batting["Strike_Rate"], errors="coerce"
    )

    # Convert bowling columns to numeric
    bowling["Overs"] = pd.to_numeric(
        bowling["Overs"], errors="coerce"
    ).fillna(0)

    bowling["Maidens"] = pd.to_numeric(
        bowling["Maidens"], errors="coerce"
    ).fillna(0)

    bowling["Runs"] = pd.to_numeric(
        bowling["Runs"], errors="coerce"
    ).fillna(0)

    bowling["Wickets"] = pd.to_numeric(
        bowling["Wickets"], errors="coerce"
    ).fillna(0)

    bowling["Economy"] = pd.to_numeric(
        bowling["Economy"], errors="coerce"
    )

    return batting, bowling, matches, players


batting, bowling, matches, players = load_data()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🏏 CrickVision")
st.sidebar.caption("ODI World Cup 2023 Analytics")

st.sidebar.divider()

st.sidebar.subheader("🔎 Filters")


# =========================================================
# TEAM LIST
# Removes duplicate values such as "India" and "India "
# =========================================================

team_list = sorted(
    set(
        pd.concat([
            batting["Team_Innings"],
            bowling["Bowling_Team"],
            matches["Team1"],
            matches["Team2"]
        ])
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
    )
)


selected_team = st.sidebar.selectbox(
    "Select Team",
    ["All Teams"] + team_list
)


# =========================================================
# TEAM FILTER
# =========================================================

if selected_team == "All Teams":

    batting_filtered = batting.copy()
    bowling_filtered = bowling.copy()
    matches_filtered = matches.copy()

else:

    batting_filtered = batting[
        batting["Team_Innings"].astype(str).str.strip()
        == selected_team
    ].copy()

    bowling_filtered = bowling[
        bowling["Bowling_Team"].astype(str).str.strip()
        == selected_team
    ].copy()

    matches_filtered = matches[
        (matches["Team1"].astype(str).str.strip() == selected_team)
        |
        (matches["Team2"].astype(str).str.strip() == selected_team)
    ].copy()


# =========================================================
# PLAYER FILTER
# =========================================================

player_list = sorted(
    batting_filtered["Batsman_Name"]
    .dropna()
    .astype(str)
    .str.strip()
    .unique()
)


selected_player = st.sidebar.selectbox(
    "Select Player",
    ["All Players"] + player_list
)


st.sidebar.divider()

st.sidebar.info(
    "Use the filters above to explore team "
    "and player performance."
)


# =========================================================
# MAIN HEADER
# =========================================================

st.title("🏏 CrickVision")

st.caption(
    "ODI World Cup 2023 • Interactive Cricket Analytics Dashboard"
)


st.markdown(
    """
    <div style="
        padding: 18px;
        border-radius: 12px;
        background-color: #f5f7fa;
        margin-bottom: 20px;
    ">
        <h3 style="margin:0;">
            📊 Cricket Performance Overview
        </h3>

        <p style="margin:6px 0 0 0;">
            Explore batting, bowling, player and match performance
            from the ODI World Cup 2023 dataset.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# PLAYER FILTER DATA
# =========================================================

if selected_player != "All Players":

    player_batting = batting_filtered[
        batting_filtered["Batsman_Name"].astype(str).str.strip()
        == selected_player
    ].copy()

else:

    player_batting = batting_filtered.copy()


# =========================================================
# KPI METRICS
# =========================================================

total_matches = matches_filtered["Match_no"].nunique()

total_runs = int(
    player_batting["Runs"].sum()
)

total_wickets = int(
    bowling_filtered["Wickets"].sum()
)

avg_strike = player_batting["Strike_Rate"].mean()


col1, col2, col3, col4 = st.columns(4)


col1.metric(
    "🏏 Total Matches",
    total_matches
)

col2.metric(
    "🏃 Total Runs",
    f"{total_runs:,}"
)

col3.metric(
    "🎯 Total Wickets",
    total_wickets
)

col4.metric(
    "⚡ Avg Strike Rate",
    f"{avg_strike:.2f}"
    if pd.notna(avg_strike)
    else "0.00"
)


st.divider()


# =========================================================
# TABS
# =========================================================

tab1, tab2, tab3 = st.tabs(
    [
        "📊 Dashboard",
        "💡 Insights",
        "📋 Raw Data"
    ]
)


# =========================================================
# DASHBOARD TAB
# =========================================================

with tab1:

    st.subheader("📊 Performance Overview")


    # =====================================================
    # TOP PERFORMERS
    # =====================================================

    left, right = st.columns(2)


    # ---------------- TOP RUN SCORERS ----------------

    with left:

        st.markdown("### 🏏 Top 10 Run Scorers")

        top_batters = (
            batting_filtered
            .groupby("Batsman_Name")["Runs"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .sort_values(ascending=True)
        )

        if not top_batters.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.barh(
                top_batters.index,
                top_batters.values
            )

            ax.set_xlabel("Runs")
            ax.set_ylabel("Player")
            ax.set_title("Top 10 Run Scorers")

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No batting data available.")


    # ---------------- TOP WICKET TAKERS ----------------

    with right:

        st.markdown("### 🎯 Top 10 Wicket Takers")

        top_bowlers = (
            bowling_filtered
            .groupby("Bowler_Name")["Wickets"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .sort_values(ascending=True)
        )

        if not top_bowlers.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.barh(
                top_bowlers.index,
                top_bowlers.values
            )

            ax.set_xlabel("Wickets")
            ax.set_ylabel("Player")
            ax.set_title("Top 10 Wicket Takers")

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No bowling data available.")


    st.divider()


    # =====================================================
    # BATTING ANALYSIS
    # =====================================================

    st.subheader("🏏 Batting Analysis")

    left, right = st.columns(2)


    # ---------------- RUNS VS STRIKE RATE ----------------

    with left:

        st.markdown("### 📈 Runs vs Strike Rate")

        player_summary = (
            batting_filtered
            .groupby("Batsman_Name")
            .agg(
                Runs=("Runs", "sum"),
                Strike_Rate=("Strike_Rate", "mean")
            )
            .dropna()
        )

        if not player_summary.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.scatter(
                player_summary["Runs"],
                player_summary["Strike_Rate"],
                alpha=0.7
            )

            ax.set_xlabel("Total Runs")
            ax.set_ylabel("Average Strike Rate")
            ax.set_title("Runs vs Strike Rate")

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No batting data available.")


    # ---------------- TEAM WINS ----------------

    with right:

        st.markdown("### 🏆 Team Wins")

        team_wins = (
            matches_filtered["Winner"]
            .value_counts()
            .sort_values(ascending=False)
        )

        if not team_wins.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.bar(
                team_wins.index,
                team_wins.values
            )

            ax.set_xlabel("Team")
            ax.set_ylabel("Wins")
            ax.set_title("Wins in Selected Matches")

            plt.xticks(
                rotation=45,
                ha="right"
            )

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No match result data available.")


    st.divider()


    # =====================================================
    # ADDITIONAL ANALYSIS
    # =====================================================

    st.subheader("📊 Additional Analysis")

    left, right = st.columns(2)


    # ---------------- TOP 5 BY FOURS ----------------

    with left:

        st.markdown("### 4️⃣ Top 5 Players by Fours")

        top_fours = (
            batting_filtered
            .groupby("Batsman_Name")["4s"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        if not top_fours.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.pie(
                top_fours.values,
                labels=top_fours.index,
                autopct="%1.1f%%"
            )

            ax.set_title(
                "Share of Fours – Top 5 Players"
            )

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No fours data available.")


    # ---------------- WICKETS VS ECONOMY ----------------

    with right:

        st.markdown("### 🎯 Wickets vs Economy")

        bowler_summary = (
            bowling_filtered
            .groupby("Bowler_Name")
            .agg(
                Wickets=("Wickets", "sum"),
                Economy=("Economy", "mean")
            )
            .dropna()
        )

        if not bowler_summary.empty:

            fig, ax = plt.subplots(figsize=(7, 4))

            ax.scatter(
                bowler_summary["Wickets"],
                bowler_summary["Economy"],
                alpha=0.7
            )

            ax.set_xlabel("Total Wickets")
            ax.set_ylabel("Average Economy")
            ax.set_title("Wickets vs Economy")

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No bowling data available.")


    st.divider()


    # =====================================================
    # PLAYER ANALYSIS
    # =====================================================

    st.subheader("👤 Player Analysis")


    if selected_player == "All Players":

        st.info(
            "Select a player from the sidebar "
            "to view detailed player analysis."
        )

    else:

        player_name = selected_player


        # Player batting data
        selected_batting = batting[
            batting["Batsman_Name"].astype(str).str.strip()
            == player_name
        ].copy()


        # Player bowling data
        selected_bowling = bowling[
            bowling["Bowler_Name"].astype(str).str.strip()
            == player_name
        ].copy()


        # Player statistics
        player_runs = int(
            selected_batting["Runs"].sum()
        )

        player_fours = int(
            selected_batting["4s"].sum()
        )

        player_sixes = int(
            selected_batting["6s"].sum()
        )

        player_sr = selected_batting[
            "Strike_Rate"
        ].mean()

        player_wickets = int(
            selected_bowling["Wickets"].sum()
        )


        # Player KPI cards
        p1, p2, p3, p4, p5 = st.columns(5)


        p1.metric(
            "🏃 Runs",
            f"{player_runs:,}"
        )

        p2.metric(
            "4️⃣ Fours",
            player_fours
        )

        p3.metric(
            "6️⃣ Sixes",
            player_sixes
        )

        p4.metric(
            "⚡ Strike Rate",
            f"{player_sr:.2f}"
            if pd.notna(player_sr)
            else "0.00"
        )

        p5.metric(
            "🎯 Wickets",
            player_wickets
        )


        st.divider()


        # Player charts
        left, right = st.columns(2)


        # ---------------- PLAYER BATTING ----------------

        with left:

            st.markdown("### 🏏 Batting Performance")

            if not selected_batting.empty:

                batting_chart = selected_batting[
                    ["Runs", "4s", "6s"]
                ].sum()

                fig, ax = plt.subplots(
                    figsize=(7, 4)
                )

                ax.bar(
                    batting_chart.index,
                    batting_chart.values
                )

                ax.set_ylabel("Count")

                ax.set_title(
                    f"{player_name} – Batting Statistics"
                )

                plt.tight_layout()

                st.pyplot(fig)

                plt.close(fig)

            else:

                st.info("No batting data available.")


        # ---------------- PLAYER BOWLING ----------------

        with right:

            st.markdown("### 🎯 Bowling Performance")

            if not selected_bowling.empty:

                bowling_chart = selected_bowling[
                    ["Wickets", "Maidens"]
                ].sum()

                fig, ax = plt.subplots(
                    figsize=(7, 4)
                )

                ax.bar(
                    bowling_chart.index,
                    bowling_chart.values
                )

                ax.set_ylabel("Count")

                ax.set_title(
                    f"{player_name} – Bowling Statistics"
                )

                plt.tight_layout()

                st.pyplot(fig)

                plt.close(fig)

            else:

                st.info(
                    "No bowling data available for this player."
                )


# =========================================================
# INSIGHTS TAB
# =========================================================

with tab2:

    st.subheader("💡 Key Insights")

    st.write(
        "Important performance insights from the selected data."
    )

    st.divider()


    # ---------------- HIGHEST RUN SCORER ----------------

    if not batting_filtered.empty:

        run_table = (
            batting_filtered
            .groupby("Batsman_Name")["Runs"]
            .sum()
        )

        if not run_table.empty:

            top_run_player = run_table.idxmax()
            top_run_value = int(run_table.max())

            st.success(
                f"🏏 **Highest Run Scorer:** "
                f"{top_run_player} with "
                f"**{top_run_value:,} runs**."
            )


        # ---------------- HIGHEST STRIKE RATE ----------------

        highest_sr_player = (
            batting_filtered
            .groupby("Batsman_Name")["Strike_Rate"]
            .mean()
            .dropna()
        )

        if not highest_sr_player.empty:

            player = highest_sr_player.idxmax()
            value = highest_sr_player.max()

            st.info(
                f"⚡ **Highest Average Strike Rate:** "
                f"{player} with **{value:.2f}**."
            )


    # ---------------- BOWLING INSIGHTS ----------------

    if not bowling_filtered.empty:

        wicket_table = (
            bowling_filtered
            .groupby("Bowler_Name")["Wickets"]
            .sum()
        )

        if not wicket_table.empty:

            top_wicket_bowler = wicket_table.idxmax()
            top_wicket_value = int(
                wicket_table.max()
            )

            st.success(
                f"🎯 **Highest Wicket Taker:** "
                f"{top_wicket_bowler} with "
                f"**{top_wicket_value} wickets**."
            )


        economy_table = (
            bowling_filtered
            .groupby("Bowler_Name")["Economy"]
            .mean()
            .dropna()
        )

        if not economy_table.empty:

            best_economy_bowler = economy_table.idxmin()
            best_economy = economy_table.min()

            st.info(
                f"📉 **Best Average Economy:** "
                f"{best_economy_bowler} at "
                f"**{best_economy:.2f}**."
            )


    # ---------------- MATCH INSIGHTS ----------------

    if not matches_filtered.empty:

        win_counts = (
            matches_filtered["Winner"]
            .value_counts()
        )

        if not win_counts.empty:

            top_team = win_counts.index[0]

            top_team_wins = int(
                win_counts.iloc[0]
            )

            st.success(
                f"🏆 **Most Wins in Selected Matches:** "
                f"{top_team} with "
                f"**{top_team_wins} wins**."
            )


# =========================================================
# RAW DATA TAB
# =========================================================

with tab3:

    st.subheader("📋 Raw Data")

    st.write(
        "Explore the filtered datasets used in the dashboard."
    )


    # ---------------- BATTING DATA ----------------

    st.markdown("### 🏏 Batting Data")

    st.dataframe(
        batting_filtered,
        use_container_width=True,
        height=400
    )


    st.divider()


    # ---------------- BOWLING DATA ----------------

    st.markdown("### 🎯 Bowling Data")

    st.dataframe(
        bowling_filtered,
        use_container_width=True,
        height=400
    )


    st.divider()


    # ---------------- MATCH RESULTS ----------------

    st.markdown("### 🏆 Match Results")

    st.dataframe(
        matches_filtered,
        use_container_width=True,
        height=400
    )