"""Tests for multi-value company reference fields."""

import csv
import io

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .company_references import reference_labels
from .models import Company, Status, stakeholderGroups


class ReferenceDataMixin:
    """Create stakeholder groups and a signed-in reader."""

    def setUp(self):
        """Create shared reference rows and sign in."""
        self.status = Status.objects.create(status="Active")
        self.farmers = stakeholderGroups.objects.create(stakeholderGroup="Farmers", category=1)
        self.processors = stakeholderGroups.objects.create(
            stakeholderGroup="Processors", category=1
        )
        self.retailers = stakeholderGroups.objects.create(stakeholderGroup="Retailers", category=1)
        self.client.force_login(
            get_user_model().objects.create_user(username="reader", password="password")
        )

    def _company(self, name, groups=()):
        """Create a published company in the given stakeholder groups."""
        company = Company.objects.create(
            SrcKey="", Name=name, Address="", Country="USA", Status=self.status
        )
        company.stakeholderGroup.set(groups)
        return company


class CompanyListingTests(ReferenceDataMixin, TestCase):
    """Verify listings show every value and each company once."""

    def test_labels_join_every_value_or_show_placeholder(self):
        """Join several values with commas and show a dash pair when empty."""
        company = self._company("Acme", [self.farmers, self.processors])

        labels = reference_labels(company)

        self.assertCountEqual(
            labels["stakeholderGroup"].split(", "), ["Farmers", "Processors"]
        )
        self.assertEqual(labels["Stage"], "--")

    def test_list_page_shows_every_stakeholder_group(self):
        """Show all of a company's stakeholder groups in the listing table."""
        self._company("Acme", [self.farmers, self.processors])

        response = self.client.get(reverse("companies"))

        # Related rows have no defined order.
        self.assertRegex(
            response.content.decode(), "Farmers, Processors|Processors, Farmers"
        )

    def test_filter_lists_company_once_when_it_matches_several_values(self):
        """Return one row for a company matching two selected stakeholder groups."""
        self._company("Acme", [self.farmers, self.processors])
        self._company("Other", [self.retailers])

        response = self.client.post(
            reverse("company-filtered"),
            {
                "item-filter": "",
                "stakeholder_groups": [self.farmers.pk, self.processors.pk],
            },
        )

        names = [company.Name for company, _ in response.context["companies"]]
        self.assertEqual(names, ["Acme"])

    def test_filtered_export_lists_company_once(self):
        """Export one row for a company matching two selected stakeholder groups."""
        self._company("Acme", [self.farmers, self.processors])

        response = self.client.post(
            reverse("export-companies"),
            {"stakeholder_groups": [self.farmers.pk, self.processors.pk]},
        )

        rows = list(csv.DictReader(io.StringIO(response.content.decode())))
        self.assertEqual([row["Name"] for row in rows], ["Acme"])
