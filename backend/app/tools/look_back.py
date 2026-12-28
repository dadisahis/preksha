"""The conversational and form entry points use the same deterministic service."""
from app.schemas.look_back import LookBackRequest
from app.repositories.financial import FinancialRepository
from app.services.look_back import LookBackService


class LookBackTool:
    name = "look_back"
    description = "Replay a historical percentage reduction in discretionary spending without changing records."
    input_schema = LookBackRequest

    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def execute(self, arguments, context):
        async with self.session_factory() as session:
            return await LookBackService(FinancialRepository(session)).run(
                context.user_id, arguments, as_of=context.reference_date)
