from types import SimpleNamespace as N
from uuid import UUID

from sqlalchemy.dialects import postgresql

from app.services.financial_query import FinancialQueryService, ReportRequest
from app.services.tag_search import explicit_tags, match_tags, tag_dimension

TAGS = [N(name="South Indian", description="idli, dosa"), N(name="Metro", description=None),
        N(name="Junk Food", description="Things I should eat less of")]


def names(text, previous=()):
    return [tag.name for tag in match_tags(text, TAGS, previous)]


def test_matches_names_keywords_and_follow_ups():
    assert names("How much on junk food last month?") == ["Junk Food"]
    assert names("What did I spend on dosa?") == ["South Indian"]
    assert names("What about last month?", ("Metro",)) == ["Metro"]
    assert names("How much on metropolitan clubs?") == []
    assert names("What if I cut junk food by 20%?") == []
    assert tag_dimension("metro spending by merchant") == "counterparty"


def test_explicit_mention_selects_saved_tag_before_other_keyword_matches():
    assert names("How much on @Junk Food and dosa last month?") == ["Junk Food"]
    assert names("Show @South Indian spending by month") == ["South Indian"]
    assert names("How much on @Metro last month?") == ["Metro"]
    assert names("What if I cut @Junk Food by 20%?") == []
    saved = [N(name="junk-food", description=None), N(name="junk-food-special", description=None),
             N(name="south-indian", description=None)]
    assert [tag.name for tag in match_tags("Compare @junk-food-special and @south-indian", saved)] == [
        "junk-food-special", "south-indian"]
    assert [tag.name for tag in explicit_tags("@south-indian and @south-indian", saved)] == ["south-indian"]


def test_query_filters_by_tag_without_joining_rows():
    spec = ReportRequest(dimension="month", tag_ids=(UUID(int=2),))
    sql = str(FinancialQueryService.compile(spec, UUID(int=1)).compile(dialect=postgresql.dialect()))
    assert "ledger_entry_tags" in sql and "JOIN ledger_entry_tags" not in sql


def test_tag_question_answers_from_tagged_entries():
    import asyncio
    from unittest.mock import AsyncMock

    from app.repositories.financial import FinancialRepository
    from app.schemas.conversation import ConversationRequest
    from app.tests.test_chart_views import report
    from app.tests.test_conversation import service, stub_report

    application, _, _ = service([{"action": "financial_report", "date_mention": None, "dimension": "month"}])
    fetch = stub_report(application, report([100, 50]))
    original = getattr(FinancialRepository, "user_tags", None)
    FinancialRepository.user_tags = AsyncMock(return_value=[N(id=UUID(int=9), name="Metro", description=None)])
    try:
        result = asyncio.run(application.answer(UUID(int=1), ConversationRequest(text="How much on @Metro by category?")))
    finally:
        FinancialRepository.user_tags = original
    assert fetch.await_args.args[0].tag_ids == (UUID(int=9),)
    assert result.scope.tags == ("Metro",)
    assert "'Metro' tagged" in result.answer
