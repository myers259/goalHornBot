from nhlpy import NHLClient
import schedule
from datetime import datetime
import time
import pytz
import numpy as np

def runGoalHorn(teamName):
    # Game started, now search to see if there's a new goal
    print("running goal horn")
    currentGame, homeOrAway = getGame(teamName)
    gameStatus = currentGame["gameState"]
    currentTeamGoals = currentGame[homeOrAway]["score"]

    while(gameStatus != "OFF" and gameStatus != "FINAL"):
        currentGame, homeOrAway = getGame(teamName)
        if (currentTeamGoals != currentGame[homeOrAway]["score"]):
            print('play goal horn')
            currentTeamGoals = currentGame[homeOrAway]["score"]
        gameStatus = currentGame["gameState"]
    print('game over')

    return schedule.CancelJob

def getGame(teamName):
    gameClient = NHLClient()
    games = gameClient.schedule.daily_schedule(date = datetime.today().strftime('%Y-%m-%d'))
    for game in games.get('games', []):
        if game['awayTeam']['abbrev'] == teamName:
            return game, "awayTeam"
        elif game['homeTeam']['abbrev'] == teamName:
            return game, "homeTeam"


client = NHLClient()

team = "NSH"
weeklySchedule = client.schedule.team_weekly_schedule(team_abbr=team)
gameId = weeklySchedule[0]["id"]
gameStartTime = weeklySchedule[0]["startTimeUTC"]
dt = datetime.strptime(gameStartTime,"%Y-%m-%dT%H:%M:%S%z")

tz = pytz.timezone('US/Central')
dtCst = dt.astimezone(tz)

schedule.every().day.at(dtCst.time().strftime('%H:%M:%S')).do(runGoalHorn(team))

while True:
    schedule.run_pending()
    time.sleep(1)
    break

