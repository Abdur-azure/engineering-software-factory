from pydantic import BaseModel, Field


class PersonaEvaluation(BaseModel):
    persona_name: str = Field(description="Role, industry, and context of the synthetic user")
    tech_savviness: str = Field(description="Low, Medium, or High")
    current_workaround: str = Field(description="How they currently solve this problem today")
    reaction: str = Field(description="Unfiltered first-person reaction to the extension pitch")
    calibrated_intent_anchor: str = Field(
        description=(
            "Must strictly match one of these 5 calibrated SSR anchors: "
            "'1 - Definitely would not install or use', "
            "'2 - Unlikely to install unless forced', "
            "'3 - Might try if free, unlikely to keep or pay', "
            "'4 - Would install immediately and use weekly', "
            "'5 - Solves a painful daily bottleneck; would install and pay today'"
        )
    )
    intent_score: float = Field(ge=1.0, le=5.0, description="Numeric score matching the calibrated anchor (1.0 to 5.0)")
    top_objection: str = Field(description="Biggest hesitation, missing feature, or pricing pushback")
    winning_hook: str = Field(description="The exact value proposition phrase that resonates most with this persona")


class ICPReport(BaseModel):
    extension_name: str
    positioning_tested: str
    evaluations: list[PersonaEvaluation]
    top_icp_segment: str = Field(description="The highest-scoring persona segment and why")
    recommended_store_headline: str = Field(description="Optimized Chrome Web Store headline tailored to the winning ICP")
    top_feature_gap: str = Field(description="Single highest-impact feature or fix requested across top personas")


class UXFrictionPoint(BaseModel):
    step: str = Field(description="User action step inside the extension UI")
    file_reference: str = Field(description="Relevant extension file (e.g., popup.html, content.js, sidepanel/index.html)")
    severity: str = Field(description="High, Medium, or Low")
    issue: str = Field(description="Specific UX confusion, missing feedback, or edge-case failure")
    suggested_fix: str = Field(description="Concrete, minimal code/UI fix")


class UXWalkthroughReport(BaseModel):
    extension_name: str
    target_persona: str
    task_completed: bool
    overall_ux_score: float = Field(ge=1.0, le=5.0)
    friction_points: list[UXFrictionPoint]
