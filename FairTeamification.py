import numpy as np
from pymoo.core.problem import ElementwiseProblem

# Input: List of name and skill level
# Output: Array of group indices, index = person id, value = group id
# Constraint: Overhead team count not being surpassed
# (Constraint: Every player only being in one team) -> implicit by data structure

class FairTeamification(ElementwiseProblem):
    def __init__(self, skill_levels, team_count):
        self.skill_levels = skill_levels
        self.player_count = len(skill_levels)
        self.team_count = team_count
        self.team_size = int(self.player_count / team_count)
        self.overhead_team_count = self.player_count % team_count  # Number of teams that will have an overhead of 1

        super().__init__(
            n_var=self.player_count,
            n_obj=1,
            n_constr=1,
            xl=np.zeros(self.player_count),
            xu=np.ones(self.player_count) * (team_count - 1),
            vtype=int
        )

    def _evaluate(self, x, out, *args, **kwargs):

        # x = [player 0 is part of team ..., player 1 is part of team ...]
        # Objective

        team_skills = []
        for cur_team in range(self.team_count):
            cur_team_skill = sum(self.skill_levels[cur_player] for cur_player in range(self.player_count) if x[cur_player] == cur_team)
            team_skills.append(cur_team_skill)

        best_team = max(team_skills)
        worst_team = min(team_skills)
        f = (best_team - worst_team) / (self.team_count - 1)

        # Constraint

        overhead_teams = 0
        x_list = x.tolist()
        for cur_team in range(self.team_count):
            if x_list.count(cur_team) > self.team_size:
                overhead_teams += 1

        g = overhead_teams - self.overhead_team_count

        out["F"] = f  # Pymoo knows that this is the objective function
        out["G"] = g  # Pymoo knows that > 0 would mean infeasible
