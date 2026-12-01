from app.planner.strategy import PlanGenerationStrategy
from app.planner.fastest_graduation import FastestGraduationStrategy
from app.planner.balanced_workload import BalancedWorkloadStrategy


class PlanGenerationService:
    """
    Selects the appropriate plan-generation strategy
    and uses it to generate a student plan.
    """

    def __init__(self, strategy: PlanGenerationStrategy):
        self.strategy = strategy

    def generate_plan(self, courses, max_credits_per_semester):
        return self.strategy.generate_plan(
            courses=courses,
            max_credits_per_semester=max_credits_per_semester,
        )


def get_strategy(strategy_name: str) -> PlanGenerationStrategy:
    """
    Return the strategy requested by the student.
    """

    if strategy_name == "fastest":
        return FastestGraduationStrategy()

    if strategy_name == "balanced":
        return BalancedWorkloadStrategy()

    raise ValueError(
        f"Unknown planning strategy: {strategy_name}"
    )
