"""Learning Companion `/v1` API client."""

from companion_client.chat_client import CompanionChatClient
from companion_client.client import CompanionClient
from companion_client.curriculum import CurriculumClient
from companion_client.me import MeClient, TeachingClient
from companion_client.raumzeit import RaumzeitClient
from companion_client.study_info import StudyInfoClient

__all__ = [
    "CompanionClient",
    "CompanionChatClient",
    "CurriculumClient",
    "StudyInfoClient",
    "RaumzeitClient",
    "MeClient",
    "TeachingClient",
]
