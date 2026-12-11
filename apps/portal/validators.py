from django.core.exceptions import ValidationError


MAX_MORTGAGE_DOCUMENT_SIZE = 10 * 1024 * 1024
MORTGAGE_DOCUMENT_SIGNATURES = {
    '.pdf': b'%PDF',
    '.jpg': b'\xff\xd8\xff',
    '.jpeg': b'\xff\xd8\xff',
    '.png': b'\x89PNG\r\n\x1a\n',
}


def validate_mortgage_document(upload):
    extension = upload.name.rsplit('.', 1)[-1].lower()
    extension = f'.{extension}'

    if extension not in MORTGAGE_DOCUMENT_SIGNATURES:
        raise ValidationError(
            'Upload a PDF, JPG, or PNG document.',
            code='invalid_mortgage_document_type',
        )

    if upload.size > MAX_MORTGAGE_DOCUMENT_SIZE:
        raise ValidationError(
            'Documents must be 10 MB or smaller.',
            code='mortgage_document_too_large',
        )

    position = upload.tell()
    signature = upload.read(len(MORTGAGE_DOCUMENT_SIGNATURES[extension]))
    upload.seek(position)
    if not signature.startswith(MORTGAGE_DOCUMENT_SIGNATURES[extension]):
        raise ValidationError(
            'The selected file does not match its PDF, JPG, or PNG extension.',
            code='invalid_mortgage_document_content',
        )


class PasswordCharacterCategoryValidator:
    def validate(self, password, user=None):
        has_letter = any(character.isalpha() for character in password)
        has_number = any(character.isdigit() for character in password)
        has_symbol = any(
            not character.isalnum() and not character.isspace()
            for character in password
        )

        if not (has_letter and has_number and has_symbol):
            raise ValidationError(
                'Password must contain at least one letter, one number, and one symbol.',
                code='password_character_categories',
            )

    def get_help_text(self):
        return 'Password must contain at least one letter, one number, and one symbol.'
