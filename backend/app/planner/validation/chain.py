from app.planner.validation.handler import ValidationHandler
from app.planner.validation.prerequisite_handler import PrerequisiteHandler
from app.planner.validation.corequisite_handler import CorequisiteHandler
from app.planner.validation.credit_limit_handler import CreditLimitHandler
from app.planner.validation.course_offering_handler import CourseOfferingHandler


class ValidationChain:
    def __init__(self):
        prerequisite_handler = PrerequisiteHandler()
        corequisite_handler = CorequisiteHandler()
        credit_limit_handler = CreditLimitHandler()
        course_offering_handler = CourseOfferingHandler()

        prerequisite_handler.set_next(corequisite_handler)
        corequisite_handler.set_next(credit_limit_handler)
        credit_limit_handler.set_next(course_offering_handler)

        self.first_handler: ValidationHandler = prerequisite_handler

    def validate(self, course, context):
        return self.first_handler.validate(
            course,
            context,
        )
