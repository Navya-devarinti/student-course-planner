from abc import ABC, abstractmethod


class RequirementComponent(ABC):
    """
    Component in the Composite Pattern.

    Both individual course requirements and groups of
    requirements can be treated through the same interface.
    """

    @abstractmethod
    def get_required_credits(self) -> int:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class CourseRequirement(RequirementComponent):
    """
    Leaf node representing one required course.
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

    def __init__(self, name: str):
        self.name = name
        self.children = []

    def add(self, requirement: RequirementComponent):
        self.children.append(requirement)

    def get_required_credits(self) -> int:
        return sum(
            child.get_required_credits()
            for child in self.children
        )

    def get_name(self) -> str:
        return self.name
