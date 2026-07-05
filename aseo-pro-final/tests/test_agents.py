import pytest

@pytest.mark.asyncio
async def test_backend_agent_act():
    from app.core.agents.backend_team import BackendTeam
    agent = BackendTeam(None, None, None)
    res = await agent.act({})
    assert isinstance(res.get('code'), str)
