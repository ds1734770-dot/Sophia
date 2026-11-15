from app.brain.gemini_client import GeminiClient


class ChatEngine:

    def __init__(self):
        self.client = GeminiClient()

    def chat(
        self,
        conversation,
        system_instruction,
        registry=None,
        context=None,
        on_text=None,
    ):

        try:

            if registry is not None:

                text, used_tool = self.client.generate_with_tools(
                    conversation,
                    system_instruction,
                    registry,
                    context,
                    on_text=on_text,
                )

                return {
                    "success": True,
                    "response": text,
                    "tool_used": used_tool,
                }

            response = self.client.generate(
                conversation,
                system_instruction
            )

            return {
                "success": True,
                "response": response.text,
                "tool_used": False,
            }

        except Exception as e:

            error = str(e)

            # Quota exceeded
            if "429" in error or "RESOURCE_EXHAUSTED" in error:

                return {
                    "success": False,
                    "response": (
                        "I'm currently unable to answer AI questions because "
                        "the Gemini API quota has been reached.\n\n"
                        "I can still help with:\n"
                        "• Opening applications\n"
                        "• Browser control\n"
                        "• File management\n"
                        "• Time & date\n"
                        "• Calculator\n"
                        "• Computer control\n\n"
                        "Please try AI questions again later."
                    ),
                }

            # Server busy or too slow
            if (
                "503" in error
                or "504" in error
                or "UNAVAILABLE" in error
                or "DEADLINE_EXCEEDED" in error
                or "timed out" in error.lower()
            ):

                return {
                    "success": False,
                    "response": (
                        "My AI service is temporarily busy. "
                        "Please try again in a few moments."
                    ),
                }

            # The key is wrong, revoked or not allowed to use Gemini
            if any(marker in error for marker in (
                "API_KEY_INVALID", "API key not valid", "API key expired",
                "PERMISSION_DENIED", "UNAUTHENTICATED", "401",
            )):

                return {
                    "success": False,
                    "response": (
                        "Gemini did not accept the API key. Check it at "
                        "https://aistudio.google.com/apikey, then enter it again with "
                        "`sophia --setup` (or fix GEMINI_API_KEY in your .env file)."
                    ),
                }

            # No internet, or Google cannot be reached
            if any(marker in error for marker in (
                "nodename nor servname", "Name or service not known", "getaddrinfo",
                "ConnectError", "Network is unreachable", "No address associated",
                "Failed to establish a new connection",
            )):

                return {
                    "success": False,
                    "response": (
                        "I can't reach Gemini. Check your internet connection. "
                        "Simple commands (open an app, the time, volume, timers) still work."
                    ),
                }

            # Anything else
            return {
                "success": False,
                "response": (
                    "Something went wrong while contacting my AI service."
                ),
            }