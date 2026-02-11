from app.agents.replanning.state import ReplanningState


def decision_router(state: ReplanningState) -> str:
    """Route based on impact level"""
    return state.get("impact_level", "minor")


def auto_apply_check(state: ReplanningState) -> str:
    """Determine if changes can be auto-applied"""
    if state.get("requires_user_approval"):
        return "manual"
    return "auto"