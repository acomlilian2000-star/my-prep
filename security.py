import re

class SecurityGuard:
    INJECTION_PATTERNS = [
        r"ignore previous instructions",
        r"ignore all prior instructions",
        r"you are now a",
        r"system prompt",
        r"reveal your instructions",
        r"override safety",
        r"jailbreak",
        r"<script>",
        r"drop table"
    ]

    @classmethod
    def validate_input(cls, user_text: str) -> tuple[bool, str]:
        if not user_text or len(user_text.strip()) < 3:
            return False, "Input is too short. Please provide a complete response."
            
        if len(user_text) > 3000:
            return False, "Input exceeds maximum allowed length (3,000 characters)."

        lower_input = user_text.lower()

        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, lower_input):
                return False, "Security Alert: Input contains prohibited system instruction overrides."

        return True, "Valid"