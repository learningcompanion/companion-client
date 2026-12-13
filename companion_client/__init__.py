"""Learning Companion `/v1` API client."""

from companion_client.admin import AdminClient
from companion_client.chat_client import CompanionChatClient, GptClient
from companion_client.client import CompanionClient
from companion_client.curriculum import CurriculumClient
from companion_client.fs import FsClient
from companion_client.matrix import MatrixClient
from companion_client.me import MeClient
from companion_client.raumzeit import RaumzeitClient
from companion_client.self_service import SelfServiceClient
from companion_client.study_info import StudyInfoClient
from companion_client.tasks import TasksClient
from companion_client.teaching import TeachingClient

__all__ = [
    "CompanionClient",
    "CompanionChatClient",
    "GptClient",
    "CurriculumClient",
    "StudyInfoClient",
    "RaumzeitClient",
    "MeClient",
    "TeachingClient",
    "TasksClient",
    "AdminClient",
    "SelfServiceClient",
    "MatrixClient",
    "FsClient",
]
