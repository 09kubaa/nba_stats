from nba_api.stats.static import players
from nba_api.stats.library.parameters import SeasonAll
from nba_api.stats.endpoints import LeagueGameFinder, BoxScoreTraditionalV2
from datetime import datetime, timedelta
import sqlite3, json, pandas as pd

all_players = players.get_players()

#Lista graczy NBA
conn = sqlite3.connect('players.db')
cur = conn.cursor()
cur.execute('CREATE TABLE IF NOT EXISTS players (player_id INTEGER PRIMARY KEY, full_name TEXT, first_name TEXT, last_name TEXT, is_active BOOLEAN)')
'''
for p in all_players:
    cur.execute("""
    INSERT INTO players (player_id, full_name, first_name, last_name, is_active)
    VALUES (?, ?, ?, ?, ?)
    """, (p["id"], p["full_name"], p["first_name"], p["last_name"], p["is_active"]))
    conn.commit()
'''
conn.close()
game_id = "2022400503"  # przykładowy GAME_ID
boxscore = BoxScoreTraditionalV2(game_id=game_id)
players_stats = boxscore.get_data_frames()[0]
print(players_stats.head())
best_player = players_stats.sort_values("PTS", ascending=False).iloc[0]
print(f"Najlepszy zawodnik: {best_player['PLAYER_NAME']}, punkty: {best_player['PTS']}")
#Terminarz spotkań
conn1 = sqlite3.connect('games.db')
cur1 = conn1.cursor()


# Zakres sezonu
start_date = datetime(2024, 10, 22)
end_date = datetime(2024, 10, 31)
delta = timedelta(days=1)
current_date = start_date

df = LeagueGameFinder(season_nullable="2024-25").get_data_frames()[0]
print(df[['GAME_ID','GAME_DATE','MATCHUP', 'WL','PTS']].head()) 
df_home = df[df['MATCHUP'].str.contains("vs.", na=False)]
conn1 = sqlite3.connect("games.db")
cur1 = conn1.cursor()
cur1.execute("""
UPDATE games
SET mvp_name = ?, mvp_points = ?
WHERE game_id = ?
""", (best_player['PLAYER_NAME'], best_player['PTS'], game_id))
for _, row in df_home.iterrows():
    home_team, away_team = row["MATCHUP"].split(" vs. ")
    cur1.execute('''
    INSERT OR IGNORE INTO games (game_id, game_date, home_team, away_team, home_score, away_score)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        row["GAME_ID"],
        row["GAME_DATE"],
        home_team,
        away_team,
        row["PTS"],            # punkty gospodarzy
        None                   # tu potem wstawimy punkty gości
    ))
df_away = df[df['MATCHUP'].str.contains("@", na=False)]
for _, row in df_away.iterrows():
    away_team, home_team = row["MATCHUP"].split(" @ ")
    cur1.execute('''
    UPDATE games
    SET away_score = ?
    WHERE game_id = ? AND away_team = ?
    ''', (row["PTS"], row["GAME_ID"], away_team))
conn1.commit()
conn1.close()
