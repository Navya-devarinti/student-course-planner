
from abc import ABC, abstractmethod


class RequirementComponent(ABC):
    """
    Component in the Composite Pattern.
    """

    @abstractmethod
    def get_required_credits(self) -> int:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class CourseRequirement(RequirementComponent):
    """
    Leaf node representing one course requirement.
    """

    def __init__(self, name: str, credits: int):
        self.name = name
        self.credits = credits

    def get_required_credits(self) -> int:
        return self.credits

    def get_name(self) -> str:
        return self.name


class RequirementGroup(RequirementComponent):
    """
    Composite node containing other requirements.
    """

    def __init__(
        self,
        name: str,
        required_credits: int | None = None,
    ):
        self.name = name
        self.children = []
        self.required_credits = required_credits

    def add(self, requirement: RequirementComponent):
        self.children.append(requirement)

    def get_required_credits(self) -> int:
        if self.required_credits is not None:
            return self.required_credits

        return sum(
            child.get_required_credits()
            for child in self.children
        )

    def get_name(self) -> str:
        return self.name
