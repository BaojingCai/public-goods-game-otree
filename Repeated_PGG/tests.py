from otree.api import Bot, Submission, expect

from . import *


class PlayerBot(Bot):
    """Plays every page of the app so `otree test Repeated_PGG` exercises the
    full page sequence, the payoff function and every template."""

    def play_round(self):
        # Welcome and instructions are shown once, before the first round.
        if self.round_number == 1:
            yield WelcomePage
            yield InstructionPage

        # Contribute half the endowment every round.
        contribution = C.ENDOWMENT / 2
        yield ContributionPage, dict(contribution=contribution)

        # With all three players contributing the same amount, each keeps
        # (endowment - contribution) and receives back contribution * multiplier,
        # because the multiplied pool is split evenly across the group.
        expect(self.player.kept, C.ENDOWMENT - contribution)
        expect(self.group.total_contribution, contribution * C.PLAYERS_PER_GROUP)
        expect(self.group.individual_share, contribution * C.MULTIPLIER)
        expect(
            self.player.payoff,
            C.ENDOWMENT - contribution + contribution * C.MULTIPLIER,
        )

        yield ResultsPage

        if self.round_number == C.NUM_ROUNDS:
            # SummaryPage is the terminal page and deliberately has no next
            # button, so the bot's HTML button check is disabled for it.
            yield Submission(SummaryPage, check_html=False)
