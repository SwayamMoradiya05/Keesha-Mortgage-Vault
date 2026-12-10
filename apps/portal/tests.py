from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.portal.validators import PasswordCharacterCategoryValidator


User = get_user_model()


class ClientAuthenticationTests(TestCase):
    def test_registration_rejects_password_without_a_symbol(self):
        response = self.client.post(
            reverse('portal:register'),
            {
                'first_name': 'Alex',
                'last_name': 'Morgan',
                'email': 'alex@example.com',
                'password1': 'vaultsafePassphrase984',
                'password2': 'vaultsafePassphrase984',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Password must contain at least one letter, one number, and one symbol.',
        )
        self.assertFalse(User.objects.filter(email='alex@example.com').exists())

    def test_password_character_validator_requires_all_three_categories(self):
        validator = PasswordCharacterCategoryValidator()

        for password in ('letters-only!', '12345678!', 'letters123'):
            with self.subTest(password=password), self.assertRaises(ValidationError):
                validator.validate(password)

        self.assertIsNone(validator.validate('letters123!'))

    def test_registration_creates_email_username_and_starts_session(self):
        response = self.client.post(
            reverse('portal:register'),
            {
                'first_name': 'Alex',
                'last_name': 'Morgan',
                'email': 'Alex@example.com',
                'password1': 'vault-safe-Passphrase-984!',
                'password2': 'vault-safe-Passphrase-984!',
            },
        )

        user = User.objects.get(email='alex@example.com')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(user.username, 'alex@example.com')
        self.assertEqual(str(self.client.session['_auth_user_id']), str(user.pk))
        self.assertRedirects(response, reverse('portal:dashboard'))

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username='alex@example.com',
            email='alex@example.com',
            password='an-existing-password',
        )

        response = self.client.post(
            reverse('portal:register'),
            {
                'first_name': 'Alex',
                'last_name': 'Morgan',
                'email': 'ALEX@example.com',
                'password1': 'vault-safe-Passphrase-984!',
                'password2': 'vault-safe-Passphrase-984!',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email address already exists.')
        self.assertEqual(User.objects.count(), 1)

    def test_login_uses_email_and_remember_me_controls_session_expiry(self):
        User.objects.create_user(
            username='alex@example.com',
            email='alex@example.com',
            password='vault-safe-Passphrase-984!',
        )

        response = self.client.post(
            reverse('portal:login'),
            {
                'username': 'ALEX@example.com',
                'password': 'vault-safe-Passphrase-984!',
            },
        )

        self.assertRedirects(response, reverse('portal:dashboard'))
        self.assertEqual(self.client.session.get_expire_at_browser_close(), True)

        self.client.post(
            reverse('portal:logout'),
        )
        self.client.post(
            reverse('portal:login'),
            {
                'username': 'alex@example.com',
                'password': 'vault-safe-Passphrase-984!',
                'remember_me': 'on',
            },
        )
        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_password_reset_email_completes_tokenized_reset(self):
        user = User.objects.create_user(
            username='alex@example.com',
            email='alex@example.com',
            password='vault-safe-Passphrase-984!',
        )
        reset_url = reverse('portal:password_reset')

        with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            response = self.client.post(reset_url, {'email': user.email.upper()})

        self.assertRedirects(response, reverse('portal:password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        reset_link = next(
            line for line in mail.outbox[0].body.splitlines()
            if line.startswith('http')
        )
        confirmation_path = urlparse(reset_link).path
        response = self.client.get(confirmation_path, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Choose a new password')
        confirmation_path = response.request['PATH_INFO']
        response = self.client.post(
            confirmation_path,
            {
                'new_password1': 'NewPassword123456',
                'new_password2': 'NewPassword123456',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Password must contain at least one letter, one number, and one symbol.',
        )
        response = self.client.post(
            confirmation_path,
            {
                'new_password1': 'another-vault-Safe-Passphrase-215!',
                'new_password2': 'another-vault-Safe-Passphrase-215!',
            },
        )

        self.assertRedirects(response, reverse('portal:password_reset_complete'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('another-vault-Safe-Passphrase-215!'))

    def test_client_portal_requires_authentication_and_logout_is_post_only(self):
        response = self.client.get(reverse('portal:dashboard'))

        self.assertRedirects(
            response,
            f"{reverse('portal:login')}?next={reverse('portal:dashboard')}",
        )
        self.assertEqual(self.client.get(reverse('portal:logout')).status_code, 405)
