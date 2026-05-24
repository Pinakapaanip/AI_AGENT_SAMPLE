from app.agents.base import AgentContext, AgentResult, BaseAgent


class VoiceAssistantAgent(BaseAgent):
    name = "voice"
    description = "Handles speech-to-text, text-to-speech, and wake-word voice commands."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["voice", "speak", "listen", "jarvis"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        return AgentResult(agent=self.name, success=True, message="Voice pipeline stub ready. Install Whisper and pyttsx3 for live voice I/O.")

