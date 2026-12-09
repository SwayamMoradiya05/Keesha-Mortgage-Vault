from django.test import TestCase
from django.urls import reverse

from apps.public.models import GuideLead


class GuidesPageTests(TestCase):
    def test_guides_page_lists_both_guides(self):
        response = self.client.get(reverse('public:guides'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'The Ultimate First-Time Buyer Roadmap')
        self.assertContains(response, "The Smart Remortgager’s Guide")

    def test_valid_capture_is_saved_and_confirmed(self):
        response = self.client.post(
            reverse('public:guides'),
            {
                'first_name': 'Alex',
                'email': 'alex@example.com',
                'guide': GuideLead.Guide.FIRST_TIME_BUYER,
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(GuideLead.objects.count(), 1)
        self.assertContains(response, 'Your request for The Ultimate First-Time Buyer Roadmap has been received.')

    def test_invalid_capture_is_not_saved_and_reopens_form(self):
        response = self.client.post(
            reverse('public:guides'),
            {
                'first_name': 'Alex',
                'email': 'not-an-email',
                'guide': 'unknown-guide',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(GuideLead.objects.count(), 0)
        self.assertContains(response, 'Enter a valid email address.')
        self.assertContains(response, 'dialog.showModal()')

    def test_empty_capture_shows_required_field_errors(self):
        response = self.client.post(reverse('public:guides'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(GuideLead.objects.count(), 0)
        self.assertContains(response, 'This field is required.')
        self.assertContains(response, 'dialog.showModal()')
