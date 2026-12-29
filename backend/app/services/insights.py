"""Summary and highlights for grouped reports, worked out from the rows, never by a model."""
from calendar import monthrange
from datetime import date
from decimal import Decimal

SUBJECTS = {"net_spending": "net spending", "gross_purchases": "purchases before refunds",
            "purchase_count": "purchase count", "refunds": "refunds"}


def words(value) -> str:
    return str(getattr(value, "value", value)).replace("_", " ")


def day(value: date) -> str:
    return f"{value.day} {value:%b %Y}"


def report_insights(result, *, measure, dimension, category, start, end) -> tuple[str, list[str]]:
    subject = SUBJECTS.get(words(measure).replace(" ", "_"), words(measure))
    if category is not None:
        subject = f"{words(category)} {subject}"
    if not result.rows:
        return f"I found no matching records for your {subject}.", []

    def amount(value) -> str:
        if result.unit == "count":
            return f"{value:,.0f}"
        return f"₹{Decimal(value) / 100:,.2f}".removesuffix(".00")

    monthly = words(dimension) == "month"

    def name(row) -> str:
        if monthly:
            return f"{date.fromisoformat(row.label[:7] + '-01'):%b %Y}"
        label = words(row.label)
        return label[:1].upper() + label[1:]

    period = f" from {day(start)} to {day(end)}" if start and end else ""
    summary = f"Your recorded {subject} totalled {amount(result.total)}{period}."
    rows = result.rows
    if len(rows) < 2:
        return summary, []
    ranked = sorted(rows, key=lambda row: row.value, reverse=True)
    top, low = ranked[0], ranked[-1]
    if top.value == low.value:
        return summary, [f"Every {words(dimension)} shown is level at {amount(top.value)}."]

    highlights = [f"Highest: {name(top)} at {amount(top.value)}."]
    highlights.append(f"Lowest: {name(low)} at {amount(low.value)}.")
    if monthly:
        # A month still in progress is not compared with a full one.
        complete = sorted(
            (row for row in rows if end and date.fromisoformat(row.label[:7] + "-01").replace(
                day=monthrange(int(row.label[:4]), int(row.label[5:7]))[1]) <= end),
            key=lambda row: row.label)
        if len(complete) > 1:
            before, last = complete[-2:]
            change = last.value - before.value
            direction = "up" if change > 0 else "down"
            highlights.append(
                f"{name(last)} was {direction} {amount(abs(change))} from {name(before)}."
                if change else f"{name(last)} matched {name(before)}.")
    elif result.total > 0 and all(row.value >= 0 for row in rows):
        share = format(Decimal(top.value) * 100 / result.total, ".1f").removesuffix(".0")
        highlights.append(f"{name(top)} makes up {share}% of the total.")
    return summary, highlights
