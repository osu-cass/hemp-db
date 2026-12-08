"""Tests for the grouped company form sections."""

from collections import Counter

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .forms import COMPANY_FIELD_SECTIONS, PendingCompanyForm
from .models import Company, Industry
from .permissions import EDIT_COMPANIES
from .test_support import CompanyWorkflowHelpers

TITLES = [title for title, _ in COMPANY_FIELD_SECTIONS]


class SectionListTests(SimpleTestCase):
    """The section list covers the form exactly."""

    def test_every_field_is_in_exactly_one_section(self):
        """Fail when a form field is missing, repeated or unknown."""
        listed = Counter(name for _, names in COMPANY_FIELD_SECTIONS for name in names)

        self.assertEqual([name for name, count in listed.items() if count > 1], [])
        self.assertEqual(set(listed), set(PendingCompanyForm.base_fields))


class SectionPageTests(CompanyWorkflowHelpers, TestCase):
    """The edit page and create modal show the same sections."""

    def setUp(self):
        """Create an editor and a company."""
        self.editor = self._user("editor")
        self._grant(self.editor, EDIT_COMPANIES)
        self.client.force_login(self.editor)
        self.company = Company.objects.create(SrcKey="", Name="Acme", Address="", Country="USA")

    def _assert_sections_in_order(self, response):
        """Check every legend appears once, in order."""
        content = response.content.decode()
        positions = [content.find(f'<legend class="company-section-title">{title}</legend>') for title in TITLES]
        self.assertNotIn(-1, positions)
        self.assertEqual(positions, sorted(positions))

    def test_edit_page(self):
        """Group the edit page fields."""
        self._assert_sections_in_order(
            self.client.get(reverse("edit-company", args=[self.company.pk]))
        )

    def test_required_marker_is_red(self):
        """Mark required fields with a red asterisk."""
        response = self.client.get(reverse("edit-company", args=[self.company.pk]))

        self.assertContains(
            response,
            '<label for="id_Name" class="form-label d-block mb-1">'
            '<span class="text-danger" aria-hidden="true">*</span> Name</label>',
        )

    def test_heading_names_the_company(self):
        """Name the company being edited in the heading."""
        response = self.client.get(reverse("edit-company", args=[self.company.pk]))

        self.assertContains(response, '<h1 class="h4 mt-3 mb-1">Edit company: Acme</h1>')

    def test_rejected_edit_starts_dirty(self):
        """Keep the leave-page warning on after a submission fails validation."""
        url = reverse("edit-company", args=[self.company.pk])

        self.assertNotContains(self.client.get(url), "data-unsaved")
        self.assertContains(self.client.post(url, {"Name": ""}), "data-unsaved")

    def test_create_modal(self):
        """Group the create modal fields."""
        self._assert_sections_in_order(self.client.get(reverse("companies")))


class FieldDisplayTests(TestCase):
    """Labels and options read as plain words."""

    def test_raw_field_names_get_readable_labels(self):
        """Show "Parent company" instead of the model name parentCompany."""
        form = PendingCompanyForm()

        self.assertEqual(form["parentCompany"].label, "Parent company")
        self.assertEqual(form["Naics"].label, "NAICS code")

    def test_lookup_options_omit_field_prefix(self):
        """List "Cultivation", not "Industry: Cultivation"."""
        industry = Industry.objects.create(industry="Cultivation")

        choices = dict(PendingCompanyForm().fields["Industry"].choices)

        self.assertEqual(choices[industry.pk], "Cultivation")
