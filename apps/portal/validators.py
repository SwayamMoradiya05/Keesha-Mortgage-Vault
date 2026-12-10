from django.core.exceptions import ValidationError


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
