"""Shared detection parameters, evidence, and monetary primitives."""

from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import Decimal, ROUND_DOWN, localcontext
from collections import defaultdict

ZERO = Decimal("0.00")
CENT = Decimal("0.01")
VERSION = "1.0.2"

RULES = {
    "A.UNBILLED": ("A", "Verify delivery and billing documents before issuing a corrective invoice."),
    "B.UNDERBILLED": ("B", "Verify the milestone, amendments and invoice lines before correcting billing."),
    "C.UNAUTHORIZED_DISCOUNT": ("C", "Review the applied discount and obtain the authorization evidence."),
    "D.UNALLOCATED": ("D", "Identify the invoice or refund to which the receipt should be applied."),
    "D.POSSIBLE_DUPLICATE": ("D", "Compare bank references and receipts before reversing any payment."),
    "D.RECEIPT_OVERALLOCATED": ("D", "Reconcile applied amounts against the original receipt and refunds."),
    "D.INVALID_ALLOCATION": ("D", "Check the customer, invoice and posting dates before reallocation."),
    "D.INVOICE_OVERPAID": ("D", "Confirm the excess settlement and review refund or reallocation options."),
    "D.INVOICE_PARTIAL": ("D", "Review remaining receivables and confirm any payment arrangement."),
    "D.INVOICE_UNPAID": ("D", "Verify the outstanding invoice and check undeposited or unmatched receipts."),
    "D.INVOICE_LINE_VARIANCE": ("D", "Reconcile the invoice header with its valid lines and contract."),
}

SOURCE_TABLES = (
    "billing_schedules", "billing_terms", "contract_amendments", "service_deliveries",
    "service_cancellations", "invoices", "invoice_lines", "invoice_discounts",
    "discount_approvals", "credit_notes", "payments", "payment_allocations",
    "payment_arrangements", "refunds",
)


@dataclass(frozen=True)
class Policy:
    as_of: date
    fallback_billing_grace_days: int = 7
    payment_grace_days: int = 30
    discount_limit_bps: int = 0
    minimum_variance: Decimal = CENT

    def __post_init__(self):
        if type(self.as_of) is not date:
            raise ValueError("as_of must be a reporting date")
        for name, maximum in (("fallback_billing_grace_days", 3650),
                              ("payment_grace_days", 3650), ("discount_limit_bps", 10000)):
            value = getattr(self, name)
            if type(value) is not int or not 0 <= value <= maximum:
                raise ValueError(f"Invalid {name}")
        value = self.minimum_variance
        if (not isinstance(value, Decimal) or not value.is_finite()
                or not CENT <= value <= Decimal("9999999999999999.99")
                or value != value.quantize(CENT)):
            raise ValueError("minimum_variance must be a positive Decimal in whole MYR cents")

    def serialized(self):
        return {**asdict(self), "as_of": self.as_of.isoformat(),
                "minimum_variance": format(self.minimum_variance, ".2f")}


@dataclass(frozen=True)
class Source:
    table: str
    values: dict

    def __getitem__(self, column):
        return self.values[column]

    @property
    def ref(self):
        return self["reference"]

    def evidence(self):
        return {
            "table": self.table, "reference": self.ref, "recorded_on": self["recorded_on"].isoformat(),
            "source_file": self["source_file"], "source_row": self["source_row"],
            "source_sha256": self["source_digest"],
        }


@dataclass
class Snapshot:
    sources: dict[str, list[Source]]
    contract_customers: dict[str, str | None] = field(default_factory=dict)

    def rows(self, table, *statuses):
        return [row for row in self.sources.get(table, []) if not statuses or row["status"] in statuses]


def grouped(rows, column):
    result = defaultdict(list)
    for row in rows:
        result[row[column]].append(row)
    return result


def amount(rows):
    return sum((row["amount"] for row in rows), ZERO)


def split_cents(total, weights):
    """Allocate whole cents proportionally, breaking remainder ties by stable key."""
    if not weights:
        return {}
    total_cents = int(total / CENT)
    weight_cents = {key: int(value / CENT) for key, value in weights.items()}
    divisor = sum(weight_cents.values())
    if not divisor:
        weight_cents = dict.fromkeys(weights, 1)
        divisor = len(weights)
    shares = {key: divmod(total_cents * weight, divisor) for key, weight in weight_cents.items()}
    remainder = total_cents - sum(cents for cents, _ in shares.values())
    winners = set(sorted(shares, key=lambda key: (-shares[key][1], key))[:remainder])
    return {key: (cents + (key in winners)) * CENT for key, (cents, _) in shares.items()}


def policy_allowance(gross, basis_points):
    with localcontext() as context:
        context.prec = 40
        return (gross * basis_points / 10000).quantize(CENT, rounding=ROUND_DOWN)


@dataclass(frozen=True)
class Finding:
    code: str
    subject: Source
    classification: str
    expected: Decimal
    actual: Decimal
    discrepancy: Decimal
    explanation: str
    inputs: dict
    evidence: tuple[Source, ...]
    age_days: int

    @property
    def module(self):
        return RULES[self.code][0]

    @property
    def exposure(self):
        return self.discrepancy if self.classification == "suspected_revenue_exposure" else ZERO

    @property
    def priority(self):
        age = max(0, self.age_days)
        if self.classification == "possible_duplicate_payment":
            return "low", "Matching receipt attributes require independent bank confirmation."
        if self.exposure >= 10000 and age >= 60:
            return "critical", "Suspected exposure is at least MYR 10,000 and at least 60 days old."
        if self.exposure >= 1000 or self.discrepancy >= 10000:
            return "high", "Suspected exposure is at least MYR 1,000 or the control variance is at least MYR 10,000."
        if self.exposure > ZERO or age >= 30:
            return "medium", "The finding is a suspected exposure or the variance is at least 30 days old."
        return "low", "The variance is below the high-priority threshold and less than 30 days old."

    def payload(self):
        priority, rationale = self.priority
        sources = {(row.table, row.ref): row for row in (self.subject, *self.evidence)}
        return {
            "rule_code": self.code, "rule_version": VERSION, "module": self.module,
            "subject_table": self.subject.table, "subject_reference": self.subject.ref,
            "classification": self.classification, "currency": "MYR",
            "expected_amount": self.expected, "actual_amount": self.actual,
            "discrepancy": self.discrepancy, "suspected_exposure": self.exposure,
            "priority": priority, "priority_explanation": rationale,
            "explanation": self.explanation, "calculation_inputs": self.inputs,
            "recommended_action": RULES[self.code][1],
            "source_references": [sources[key].evidence() for key in sorted(sources)],
        }
