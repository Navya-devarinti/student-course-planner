from pydantic import BaseModel, Field


class RequirementNodeCreate(BaseModel):
    program_id: int
    parent_id: int | None = None
    course_id: int | None = None

    name: str = Field(
        min_length=1,
        max_length=200
    )

    node_type: str = Field(
        min_length=1,
        max_length=30
    )

    group_rule: str | None = Field(
        default=None,
        max_length=20
    )

    required_count: int | None = None
    credits_required: int | None = None
    sort_order: int = 0
    description: str | None = None


class RequirementNodeResponse(BaseModel):
    id: int
    program_id: int
    parent_id: int | None
    course_id: int | None
    name: str
    node_type: str
    group_rule: str | None
    required_count: int | None
    credits_required: int | None
    sort_order: int
    description: str | None


class RequirementTreeNodeResponse(BaseModel):
    id: int
    program_id: int
    parent_id: int | None
    course_id: int | None
    name: str
    node_type: str
    group_rule: str | None
    required_count: int | None
    credits_required: int | None
    sort_order: int
    description: str | None
    children: list["RequirementTreeNodeResponse"] = []


class RequirementTreeResponse(BaseModel):
    program_id: int
    program_name: str
    roots: list[RequirementTreeNodeResponse]
