from otree.api import *


doc = """
Repeated Public Goods Game: Each player gets an endowment at each round. 
They decide how much to contribute to the group project. 
Total contribution is summed, multiplied and split equally. 
Each player's round payoff = endowment - contribution + share.
"""

# 1, Constants: game parameters that are ready to tweak
class C(BaseConstants):
    NAME_IN_URL = 'repeated_pgg'
    PLAYERS_PER_GROUP = 3
    NUM_ROUNDS = 5 # Configurable number of repeated rounds
    ENDOWMENT = cu(100)  # Endowment each player gets per round
    MULTIPLIER = 2  # Efficiency factor applied to total group contribution


# 2, Models: set up variables
class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    total_contribution = models.CurrencyField(initial=cu(0))
    individual_share = models.CurrencyField(initial=cu(0))


class Player(BasePlayer):
    contribution = models.CurrencyField(
        min=cu(0),
        max=C.ENDOWMENT,
        label='how much do you want to contribute?',
    )

    # Store how much each player kept each round
    kept = models.CurrencyField(initial=cu(0), doc="endowment - contribution for this round")


# 3. Functions: define payoff functions which are the core game logic
def set_payoffs(group: Group):
    """
    Calculate totals and assign payoffs for the group in the current round.
    Important: reset group totals at start of the function to avoid accumulation across rounds.
    """

    # a) Sum contributions and record 'kept' for each player
    for p in group.get_players():
        # contribution is already a CurrencyField -> cu arithmetic works
        group.total_contribution += p.contribution
        p.kept = C.ENDOWMENT - p.contribution

    # b) Compute each player's share from the multiplied public pool
    group.individual_share = (group.total_contribution * C.MULTIPLIER) / C.PLAYERS_PER_GROUP

    # c) Assign round payoff to each player (overwrites player.payoff for the round)
    for p in group.get_players():
        # Round payoff = kept + equal share
        p.payoff = p.kept + group.individual_share


# 4, Pages: we set up 6 pages in total

# Welcome page: Introductory page shown once
class WelcomePage(Page):

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1  # Display this page only in the first round

# Instructions page: Display game rules and examples
class InstructionPage(Page):

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

    def vars_for_template(self):
        # Show small help text including number of rounds and endowment.
        # The worked example assumes everyone contributes their full endowment.
        # Deriving it from C keeps the numbers in the instructions consistent
        # with the actual parameters if those are ever changed.
        example_pool = C.ENDOWMENT * C.PLAYERS_PER_GROUP
        example_multiplied = example_pool * C.MULTIPLIER
        example_share = example_multiplied / C.PLAYERS_PER_GROUP
        return dict(
            num_rounds=C.NUM_ROUNDS,
            endowment=C.ENDOWMENT,
            multiplier=C.MULTIPLIER,
            example_pool=example_pool,
            example_multiplied=example_multiplied,
            example_share=example_share,
        )

# Contribution page: Player decide how much to contribute.
class ContributionPage(Page):
    form_model = 'player'
    form_fields = ['contribution']

    # Provide context for template rendering
    def vars_for_template(self):
        return {
            'round_number': self.round_number,
            'total_round': C.NUM_ROUNDS,
            'endowment': C.ENDOWMENT
        }



# Results Wait page: Ensures all players have submitted before payoff calculation
class ResultsWaitPage(WaitPage):
    after_all_players_arrive = set_payoffs

    @staticmethod
    def vars_for_template(player: Player):
        # The template reports which round the group is waiting on.
        return dict(round_number=player.round_number)


# Results page: Show round results including own contribution, group total, share, round payoff.
class ResultsPage(Page):
    @staticmethod
    def vars_for_template(player: Player):
        others = player.get_others_in_group()

        # Pass variables to HTML page for reference
        return dict(
            others=player.get_others_in_group(),
            round_number=player.round_number,
            total_rounds=C.NUM_ROUNDS,
            contribution=player.contribution,
            others_contributions=[p.contribution for p in others],
            total_contribution=player.group.total_contribution,
            individual_share=player.group.individual_share,
            kept=player.kept,
            round_payoff=player.payoff,
            total_payoff=player.participant.payoff
            )


# Summary page：showing the total earning across all rounds.
class SummaryPage(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS  # Only show on the last round

    @staticmethod
    def vars_for_template(player: Player):
        all_rounds = player.in_all_rounds()
        total_earning = sum([p.payoff for p in all_rounds], start=cu(0)) # Sum the payoffs from all rounds for this player

        # Show the number of rounds and last round payoff for reference
        return dict(
            total_rounds=C.NUM_ROUNDS,
            total_earning=total_earning
        )


# 5, View: define the sequence of displayed pages
page_sequence = [WelcomePage,
                 InstructionPage,
                 ContributionPage,
                 ResultsWaitPage,
                 ResultsPage,
                 SummaryPage]
