"""Company reference fields shared by the listing, filter and export views."""

# Company fields that hold several reference-table values.
MANY_TO_MANY_FIELDS = ("Category", "stakeholderGroup", "Stage", "productGroup", "Solutions")

# Filter form parameter for each filterable company field.
FILTER_PARAMETERS = {
    "Status": "status",
    "Industry": "industry",
    "Category": "category",
    "stakeholderGroup": "stakeholder_groups",
    "Stage": "stage",
    "productGroup": "product_group",
    "Solutions": "solution",
}

EMPTY_LABEL = "--"


def filter_companies(companies, data):
    """Apply the submitted filters to a company queryset.

    Args:
        companies: Company queryset to narrow.
        data: Submitted form data keyed by filter parameter.

    Returns:
        The filtered queryset with each company once, and the selected IDs per field.
    """
    selected = {
        field: data.getlist(parameter) for field, parameter in FILTER_PARAMETERS.items()
    }
    for field, ids in selected.items():
        if ids:
            companies = companies.filter(**{f"{field}__in": ids})
    return companies.distinct(), selected


def reference_labels(company) -> dict[str, str]:
    """Return each many-to-many field's values joined for display."""
    return {
        field: ", ".join(str(value) for value in getattr(company, field).all())
        or EMPTY_LABEL
        for field in MANY_TO_MANY_FIELDS
    }


def company_rows(companies) -> list[tuple]:
    """Pair each company with its display labels for the listing table."""
    return [(company, reference_labels(company)) for company in companies]
