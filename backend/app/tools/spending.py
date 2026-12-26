from sqlalchemy.ext.asyncio import async_sessionmaker

from app.repositories.financial import FinancialRepository
from app.schemas.spending import SpendingSummary, SpendingSummaryRequest
from app.services.spending import SpendingSummaryService
from app.tools.registry import ToolContext


class SpendingSummaryTool:
    name = "spending_summary"
    description = "Summarize recorded spending for an inclusive date range. A null category means all expenses; a category or group restricts the lookup. Income and transfers are excluded."
    input_schema = SpendingSummaryRequest

    def __init__(self, session_factory: async_sessionmaker):
        self.session_factory = session_factory

    async def execute(self, arguments: SpendingSummaryRequest, context: ToolContext) -> SpendingSummary:
        async with self.session_factory() as session:
            return await SpendingSummaryService(FinancialRepository(session)).summarize(
                context.user_id, arguments)
