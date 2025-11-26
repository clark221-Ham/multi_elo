from models.user import UserModel
from models.queue import MatchQueue
import random
from models.match import Match, MatchPlayer
from datetime import datetime
GAME_LIST = ['Overwatch', 'League of Legends', 'Valorant', 'Counterstrike', 'Siege']
WIN_LOSS_POINTS = 20
if __name__ == "__main__":
    users = UserModel.all()

    for user in users:
        user.queue_user()

    queue = MatchQueue.all()
    if len(queue) >= 10:
        print("creating lobby")

        game = random.choice(GAME_LIST)
        print(game)
        players = [UserModel.load_by_id(user.user_id) for user in queue[:10]]
        for player in players:
            player.dequeue_user()


        team_a = []
        team_b = []

        sorted_players = sorted(players, key=lambda x: x.ranks[game], reverse=True)
        for i,player in enumerate(sorted_players):
            print(player.name, player.ranks[game])
            if i % 2 == 0:
                team_a.append(player)
            else:
                team_b.append(player)
        print(f"Team A: {[player.name for player in team_a]}")
        print(f"Team B: {[player.name for player in team_b]}")

        match = Match(
            id=None,
            game=game,
            winning_team_id=None,
            date=datetime.now(),
            ongoing=True
        )
        for player in team_a:
            match.players.append(MatchPlayer(
                id=None,
                match_id=None,
                user_id=player.id,
                team_id=1
            ))
        for player in team_b:
            match.players.append(MatchPlayer(
                id=None,
                match_id=None,
                user_id=player.id,
                team_id=2
            ))

        match.save()

        winning_team={}
        losing_team={}

        winning_team_id = ""
        while winning_team_id.upper() != "A" and winning_team_id.upper() != "B":
            winning_team_id = input("Winning team ID? (A or B): ")
            if winning_team_id.upper() == "A":
                match.winning_team_id = 1
                winning_team = team_a
                losing_team = team_b
            elif winning_team_id.upper() == "B":
                match.winning_team_id = 2
                winning_team = team_b
                losing_team = team_a
        match.ongoing = False
        match.save()

    winning_team_avg_rank = sum([p.ranks[game] for p in winning_team]) / len(losing_team)
    losing_team_avg_rank = sum([p.ranks[game] for p in losing_team]) / len(winning_team)
    winning_team_avg_rank_sq = winning_team_avg_rank ** 2
    losing_team_avg_rank_sq = losing_team_avg_rank ** 2

    print(f"Winning team avg rank: {winning_team_avg_rank} win odds:{round(100*(winning_team_avg_rank_sq/(losing_team_avg_rank_sq+winning_team_avg_rank_sq)))}%")
    print(f"Losing team avg rank: {losing_team_avg_rank} win odds:{round(100*(losing_team_avg_rank_sq/(losing_team_avg_rank_sq+winning_team_avg_rank_sq)))}%")
    players_winnings = (WIN_LOSS_POINTS*(1-winning_team_avg_rank_sq/(losing_team_avg_rank_sq+winning_team_avg_rank_sq)))


    print(f"players_winnings:{round(players_winnings,2)})")
    print(f"players_losings:{players_winnings})")

    for player in winning_team:
        old_rank = player.ranks[game]
        new_rank = round(old_rank + players_winnings,2)
        player.update_rank(game, new_rank)
        print(f"{player.name} won! {old_rank} -> {new_rank}")

    for player in losing_team:
        old_rank = player.ranks[game]
        new_rank = round(old_rank - players_winnings,2)
        if new_rank < 0:
            new_rank = 0
        player.update_rank(game, new_rank)
        print(f"{player.name} lost! {old_rank} -> {new_rank}")




