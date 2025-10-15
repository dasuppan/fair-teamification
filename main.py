from argparse import ArgumentParser
from FairTeamification import FairTeamification

from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.repair.rounding import RoundingRepair
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.optimize import minimize

SKILL_DELIMITER = '-'

if __name__ == '__main__':
    parser = ArgumentParser(prog='Fair Teamification')
    parser.add_argument('-p', '--players', nargs='+', type=str)
    parser.add_argument('-tc', '--team-count', required=True, type=int)
    args = parser.parse_args()

    player_count = len(args.players)
    if player_count < 2:
        raise ValueError("Need at least two players")
    team_count = args.team_count
    if team_count < 2:
        raise ValueError("Team count must be larger than 1")
    if player_count < team_count:
        raise ValueError("There must be at least as many players as teams")

    player_skills = list(map(lambda ps: ps.split(SKILL_DELIMITER), args.players))
    split2 = [x for ps in player_skills for x in ps]  # Flatten
    player_names = split2[::2]
    player_info = dict(zip(player_names, map(lambda s: float(s), split2[1::2])))

    if len(player_names) > len(set(player_names)):
        raise ValueError("Player names must be unique")

    if 0 in list(player_info.values()):
        raise ValueError("All player skills must be above 0")

    print("Parsed {:d} player names".format(len(player_names)))

    # Solve

    problem = FairTeamification(list(player_info.values()), team_count)

    algorithm = GA(
        pop_size=500,
        sampling=IntegerRandomSampling(),
        crossover=SBX(prob=1.0, eta=3.0, vtype=float, repair=RoundingRepair()),
        mutation=PM(prob=1.0, eta=3.0, vtype=float, repair=RoundingRepair()),
        eliminate_duplicates=True
    )

    res = minimize(
        problem,
        algorithm,
        verbose=True
    )

    print("Feasible: %s" % res.feas)
    print("Best solution found: %s" % res.X)
    print("Function value: %s" % res.F)
    print("Constraint violation: %s" % res.CV)

    teams = []

    for t_index in range(team_count):
        team = []
        for p_index, cur_p in enumerate(res.X):
            if cur_p == t_index:
                team.append(player_names[p_index])
        teams.append(team)

    team_total_skill = list(map((lambda members: sum(player_info.get(m) for m in members)), teams))

    print("---- FINAL TEAMS ----\n")

    for t_index, team in enumerate(teams):
        print("---- TEAM {:d} (SKILL: {:.2f}) ----".format(t_index + 1, team_total_skill[t_index]))
        for member in team:
            print(member)
        print("")

    print("---------------------")

    print("Done.")
