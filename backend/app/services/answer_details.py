"""User-facing checks derived from completed queries and validated results."""
from decimal import Decimal

from app.services.financial_query import METRICS
from app.schemas.conversation import (
    Confidence, ConversationResponse, FollowUp, Verification, VerificationStep,
)

# Stable actions keep model suggestions within the supported spending tools.
_KEYS = ("category", "monthly", "channels", "highest", "total", "last_month", "this_month")
_QUESTIONS = {
    "en-IN": ("Show spending by category", "Show monthly spending", "Split spending by payment method",
              "Which month cost the most?", "Show total spending", "How about last month?", "How about this month?"),
    "hinglish": ("Category wise kharcha dikhao", "Har mahine ka kharcha dikhao", "Payment mode se kharcha dikhao",
                 "Sabse zyada kharcha kis mahine hua?", "Kul kharcha dikhao", "Pichle mahine ka?", "Is mahine ka?"),
    "hi-IN": ("श्रेणी के हिसाब से खर्च दिखाओ", "महीनेवार खर्च दिखाओ", "भुगतान के तरीके के अनुसार खर्च दिखाओ", "सबसे ज़्यादा खर्च किस महीने हुआ?", "कुल खर्च दिखाओ", "पिछले महीने का?", "इस महीने का?"),
    "bn-IN": ("বিভাগ অনুযায়ী খরচ দেখাও", "মাসিক খরচ দেখাও", "পেমেন্ট পদ্ধতি অনুযায়ী খরচ দেখাও", "কোন মাসে সবচেয়ে বেশি খরচ হয়েছে?", "মোট খরচ দেখাও", "গত মাসেরটা?", "এই মাসেরটা?"),
    "gu-IN": ("શ્રેણી મુજબ ખર્ચ બતાવો", "માસિક ખર્ચ બતાવો", "ચુકવણીની રીત મુજબ ખર્ચ બતાવો", "કયા મહિને સૌથી વધુ ખર્ચ થયો?", "કુલ ખર્ચ બતાવો", "ગયા મહિનાનો?", "આ મહિનાનો?"),
    "kn-IN": ("ವಿಭಾಗವಾರು ವೆಚ್ಚ ತೋರಿಸಿ", "ತಿಂಗಳವಾರು ವೆಚ್ಚ ತೋರಿಸಿ", "ಪಾವತಿ ವಿಧಾನವಾರು ವೆಚ್ಚ ತೋರಿಸಿ", "ಯಾವ ತಿಂಗಳಲ್ಲಿ ಹೆಚ್ಚು ಖರ್ಚಾಯಿತು?", "ಒಟ್ಟು ವೆಚ್ಚ ತೋರಿಸಿ", "ಹಿಂದಿನ ತಿಂಗಳದ್ದು?", "ಈ ತಿಂಗಳದ್ದು?"),
    "ml-IN": ("വിഭാഗം തിരിച്ച് ചെലവ് കാണിക്കൂ", "മാസം തിരിച്ചുള്ള ചെലവ് കാണിക്കൂ", "പണമടച്ച രീതി അനുസരിച്ച് ചെലവ് കാണിക്കൂ", "ഏതു മാസമാണ് ഏറ്റവും കൂടുതൽ ചെലവായത്?", "ആകെ ചെലവ് കാണിക്കൂ", "കഴിഞ്ഞ മാസത്തേതോ?", "ഈ മാസത്തേതോ?"),
    "mr-IN": ("प्रकारानुसार खर्च दाखवा", "महिन्यानुसार खर्च दाखवा", "पेमेंट पद्धतीनुसार खर्च दाखवा", "सर्वाधिक खर्च कोणत्या महिन्यात झाला?", "एकूण खर्च दाखवा", "मागच्या महिन्याचा?", "या महिन्याचा?"),
    "od-IN": ("ବର୍ଗ ଅନୁସାରେ ଖର୍ଚ୍ଚ ଦେଖାନ୍ତୁ", "ମାସିକ ଖର୍ଚ୍ଚ ଦେଖାନ୍ତୁ", "ଦେୟ ପଦ୍ଧତି ଅନୁସାରେ ଖର୍ଚ୍ଚ ଦେଖାନ୍ତୁ", "କେଉଁ ମାସରେ ଅଧିକ ଖର୍ଚ୍ଚ ହେଲା?", "ମୋଟ ଖର୍ଚ୍ଚ ଦେଖାନ୍ତୁ", "ଗତ ମାସର?", "ଏହି ମାସର?"),
    "pa-IN": ("ਸ਼੍ਰੇਣੀ ਮੁਤਾਬਕ ਖਰਚਾ ਦਿਖਾਓ", "ਮਹੀਨਾਵਾਰ ਖਰਚਾ ਦਿਖਾਓ", "ਭੁਗਤਾਨ ਦੇ ਤਰੀਕੇ ਮੁਤਾਬਕ ਖਰਚਾ ਦਿਖਾਓ", "ਸਭ ਤੋਂ ਵੱਧ ਖਰਚਾ ਕਿਸ ਮਹੀਨੇ ਹੋਇਆ?", "ਕੁੱਲ ਖਰਚਾ ਦਿਖਾਓ", "ਪਿਛਲੇ ਮਹੀਨੇ ਦਾ?", "ਇਸ ਮਹੀਨੇ ਦਾ?"),
    "ta-IN": ("வகை வாரியாக செலவைக் காட்டு", "மாதாந்திர செலவைக் காட்டு", "கட்டண முறைப்படி செலவைக் காட்டு", "எந்த மாதத்தில் அதிக செலவு?", "மொத்த செலவைக் காட்டு", "கடந்த மாதம்?", "இந்த மாதம்?"),
    "te-IN": ("వర్గాల వారీగా ఖర్చు చూపించు", "నెలవారీ ఖర్చు చూపించు", "చెల్లింపు పద్ధతి ప్రకారం ఖర్చు చూపించు", "ఏ నెలలో ఎక్కువ ఖర్చయింది?", "మొత్తం ఖర్చు చూపించు", "గత నెలలో?", "ఈ నెలలో?"),
}


def suggested_labels(locale: str) -> dict[str, str]:
    return dict(zip(_KEYS, _QUESTIONS[locale], strict=True))


def suggested_question(text: str):
    """Identify a complete catalogue question, never part of a longer dated request."""
    normalized = text.strip().rstrip("?.!").casefold()
    for locale, questions in _QUESTIONS.items():
        for key, question in zip(_KEYS, questions, strict=True):
            if question.rstrip("?.!").casefold() == normalized:
                return key, locale
    return None, None


def follow_ups(response: ConversationResponse, suggestions=()):
    locale = "hinglish" if (response.language, response.script_style) == ("hi-IN", "romanized") else response.language
    labels = dict(zip(_KEYS, _QUESTIONS[locale], strict=True))
    scope = response.scope
    if response.status == "clarification":
        options = ["last_month", "this_month"]
    elif not scope:
        options = ["category", "monthly", "total"]
    else:
        options = ["category", "channels", "total", "monthly", "highest", "last_month", "this_month"]
        if scope.category:
            options.remove("category")
        if response.report:
            current = {"category": "category", "month": "monthly", "payment_channel": "channels",
                       "total": "total"}.get(response.report.spec.dimension)
            if response.report.spec.account_kind or response.report.spec.payment_channel:
                options.remove("highest")
            if response.report.spec.measure in ("income", "savings", "transaction_count"):
                options = ["last_month", "this_month", *options[:-2]]
        elif response.monthly:
            current = "highest" if scope.operation == "highest_month" else "monthly"
        else:
            current = "total"
        if current in options:
            options.remove(current)
        if scope.start_date and scope.end_date:
            start, end = scope.start_date, scope.end_date
            if (start.year, start.month) == (end.year, end.month):
                options = [key for key in options if key not in ("highest", "monthly")]
            if start == response.reference_date.replace(day=1) and end == response.reference_date:
                options.remove("this_month")
            if end.toordinal() + 1 == response.reference_date.replace(day=1).toordinal() and start == end.replace(day=1):
                options.remove("last_month")
    keys = list(dict.fromkeys(k for k in [*suggestions, *options] if k in options))
    return [FollowUp(key=k, label=labels[k], question=labels[k]) for k in keys[:3]]


def money(paise):
    return f"₹{Decimal(paise) / 100:,.2f}".removesuffix(".00")


def interval(start, end):
    return f"{start:%d %b %Y} – {end:%d %b %Y}"


def verify(response: ConversationResponse, span, date_source: str, account_ids):
    scope = response.scope
    start, end = scope.start_date, scope.end_date
    first, last = span
    covered = bool(first and last and first <= start and last >= end)
    steps = [
        VerificationStep(key="resolve_date_range", label="Report period", detail=interval(start, end)),
        VerificationStep(key="ledger_span", label="Recorded history",
                         detail=interval(first, last) if first and last else "No records",
                         status="completed" if covered else "limited"),
    ]
    assumptions = ["Only recorded INR expenses are included. Income and transfers are excluded.",
                   "The ledger dates show the overall span. Gaps and missing accounts may still exist."]
    if response.report:
        spec = response.report.spec
        assumptions[0] = METRICS[spec.measure].meaning + ". Only recorded INR entries are included."
        if spec.measure == "savings":
            assumptions.append("This is a recorded surplus or deficit, not the change in account balances.")
    if date_source != "explicit":
        assumptions.append("Used the previous answer’s dates." if date_source == "inherited"
                           else "No period specified. Used the calendar year to date.")
    category = scope.category.value.replace("_", " ") if scope.category else "all categories"
    accounts = "All INR accounts" if not account_ids else f"Selected accounts ({len(account_ids)})"
    if response.report:
        for value in (response.report.spec.account_kind, response.report.spec.payment_channel):
            if value:
                accounts += " / " + value.replace("_", " ")
    steps.append(VerificationStep(key="filters", label="Applied filters", detail=f"{accounts} · {category}"))
    if response.spending:
        result = response.spending
        matches = result.transaction_count
        detail = f"{matches} transactions"
        calculation = f"{money(result.gross_spent_paise)} purchases − {money(result.refunds_paise)} refunds = {money(result.net_spent_paise)}"
        consistent = (result.gross_spent_paise - result.refunds_paise == result.net_spent_paise
                      == response.execution.metrics["expenses"].value)
        if result.evidence_truncated:
            assumptions.append("The transaction preview is shortened. The total includes all matches.")
    elif response.report:
        result = response.report
        matches = len(result.rows)
        dimension = result.spec.dimension.replace("_", " ")
        detail = ("Overall total" if matches else "No matches") if dimension == "total" else f"{matches} groups by {dimension}"
        total = str(result.total) if result.unit == "count" else money(result.total)
        calculation = f"{result.spec.measure.replace('_', ' ').capitalize()} · {total}"
        consistent = (sum(row.value for row in result.rows) == result.total
                      == response.execution.metrics["total"].value)
    else:
        rows = response.monthly.rows
        matches = len(rows)
        detail = f"{matches} months returned"
        calculation = {"list_months": "Months with purchases", "monthly_totals": "Net spending by month",
                       "highest_month": "Highest net spending among months with purchases"}[scope.operation]
        consistent = [(r.month.isoformat(), r.net_paise) for r in rows] == [
            (point.label, point.value) for point in response.execution.datasets["months"].rows]
    steps.append(VerificationStep(key="matches", label="Matching results", detail=detail,
                                  status="completed" if matches else "limited"))
    if matches:
        steps.append(VerificationStep(key="calculation", label="Checked figures", detail=calculation,
                                      status="completed" if consistent else "limited"))
    if not matches:
        score, level, reasons = 0, "insufficient", ["No matching records. A zero value cannot be confirmed."]
    else:
        checks = [
            (True, "Matching records found", ""),
            (date_source == "explicit", "Period specified", "Period inferred"),
            (covered, "Ledger spans the period", "Ledger does not span the full period"),
            (consistent, "Figures match the result", "Figures could not be reconciled"),
        ]
        score = sum(ok for ok, _, _ in checks)
        level = "low" if not consistent or score < 3 else "moderate" if score == 3 else "high"
        reasons = [yes if ok else no for ok, yes, no in checks]
    response.confidence = Confidence(score=score, level=level, reasons=reasons)
    response.verification = Verification(steps=steps, assumptions=assumptions)
