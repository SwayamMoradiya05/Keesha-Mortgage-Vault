import tempfile
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.portal.models import MortgageDocument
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


class MortgageDocumentVaultTests(TestCase):
    def setUp(self):
        self.media_root = tempfile.TemporaryDirectory()
        self.media_override = override_settings(MEDIA_ROOT=self.media_root.name)
        self.media_override.enable()
        self.addCleanup(self.media_override.disable)
        self.addCleanup(self.media_root.cleanup)

        self.user = User.objects.create_user(
            username='alex@example.com',
            email='alex@example.com',
            password='vault-safe-Passphrase-984!',
        )
        self.client.force_login(self.user)

    def upload_document(self, slot=MortgageDocument.Slot.PHOTO_ID, name='passport.pdf'):
        return self.client.post(
            reverse('portal:dashboard'),
            {
                'slot': slot,
                'file': SimpleUploadedFile(
                    name,
                    b'%PDF-1.7\n%Keesha test document',
                    content_type='application/pdf',
                ),
            },
        )

    def test_dashboard_uploads_document_to_selected_compliance_slot(self):
        response = self.upload_document()

        document = MortgageDocument.objects.get()
        self.assertRedirects(response, reverse('portal:dashboard'))
        self.assertEqual(document.owner, self.user)
        self.assertEqual(document.slot, MortgageDocument.Slot.PHOTO_ID)
        self.assertEqual(document.original_name, 'passport.pdf')
        self.assertEqual(document.file_size, 30)

        response = self.client.get(reverse('portal:dashboard'))
        self.assertContains(response, 'Photo ID')
        self.assertContains(response, 'passport.pdf')
        self.assertContains(response, '1 / 4')

    def test_upload_rejects_mismatched_file_content(self):
        response = self.client.post(
            reverse('portal:dashboard'),
            {
                'slot': MortgageDocument.Slot.PROOF_OF_ADDRESS,
                'file': SimpleUploadedFile(
                    'statement.pdf',
                    b'not a PDF',
                    content_type='application/pdf',
                ),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'The selected file does not match its PDF, JPG, or PNG extension.',
        )
        self.assertFalse(MortgageDocument.objects.exists())

    def test_payslip_slot_accepts_only_three_documents(self):
        for index in range(3):
            response = self.upload_document(
                slot=MortgageDocument.Slot.PAYSLIPS,
                name=f'payslip-{index + 1}.pdf',
            )
            self.assertRedirects(response, reverse('portal:dashboard'))

        response = self.upload_document(
            slot=MortgageDocument.Slot.PAYSLIPS,
            name='payslip-4.pdf',
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'You can upload up to three payslips in this slot.')
        self.assertEqual(MortgageDocument.objects.count(), 3)

    def test_document_actions_are_scoped_to_the_authenticated_owner(self):
        document = MortgageDocument.objects.create(
            owner=self.user,
            slot=MortgageDocument.Slot.YEAR_END,
            file=SimpleUploadedFile(
                'p60.pdf',
                b'%PDF-1.7\nP60',
                content_type='application/pdf',
            ),
            original_name='p60.pdf',
            file_size=11,
        )
        other_user = User.objects.create_user(
            username='other@example.com',
            email='other@example.com',
            password='another-vault-Passphrase-984!',
        )
        self.client.force_login(other_user)

        download_url = reverse('portal:download_document', args=[document.id])
        delete_url = reverse('portal:delete_document', args=[document.id])
        self.assertEqual(self.client.get(download_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(MortgageDocument.objects.filter(id=document.id).exists())

        self.client.force_login(self.user)
        response = self.client.get(download_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(b''.join(response.streaming_content), b'%PDF-1.7\nP60')

        file_path = document.file.path
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse('portal:dashboard'))
        self.assertFalse(MortgageDocument.objects.filter(id=document.id).exists())
        self.assertFalse(MortgageDocument._meta.get_field('file').storage.exists(file_path))
