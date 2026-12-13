from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from pydantic import validate_call

from companion_client.model.tasks import (
    AnnotationSource,
    GroupTodo,
    GroupTodoCreate,
    GroupTodoUpdate,
    TaskAction,
    TaskAnnotation,
    TaskAssociationCreate,
    TaskAttachmentCreate,
    TaskCommentCreate,
    TaskCommentUpdate,
    TaskItem,
    UserDate,
    UserDateCreate,
    UserDateUpdate,
    UserSlot,
    UserSlotCreate,
    UserSlotUpdate,
    UserTodo,
    UserTodoCreate,
    UserTodoUpdate,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


class TasksClient:
    """Client for `/v1/tasks/*` endpoints (todos, legacy user-slots/dates, annotations)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    # -- Course task overview & state actions ------------------------------------------

    @validate_call
    async def get_tasks(
        self, course: str, semester: str, *, lang: str | None = None
    ) -> Sequence[TaskItem]:
        return await self._parent._get_model_list(
            f"/tasks/{course}/{semester}",
            TaskItem,
            params={"lang": lang},
        )

    @validate_call
    async def perform_action(
        self,
        course: str,
        semester: str,
        source: str,
        source_id: str,
        action: TaskAction,
        *,
        lang: str | None = None,
    ) -> Any:
        return await self._parent._post_json(
            f"/tasks/{course}/{semester}/{source}/{source_id}/{action}",
            params={"lang": lang},
        )

    # -- User todos --------------------------------------------------------------------

    @validate_call
    async def get_user_todos(self, course: str, semester: str) -> Sequence[UserTodo]:
        return await self._parent._get_model_list(
            f"/tasks/{course}/{semester}/user-todos", UserTodo
        )

    @validate_call
    async def create_user_todo(
        self, course: str, semester: str, todo: UserTodoCreate
    ) -> UserTodo:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/user-todos",
            UserTodo,
            body=todo.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def update_user_todo(
        self, todo_id: int, update: UserTodoUpdate
    ) -> UserTodo:
        return await self._parent._patch_model(
            f"/tasks/user-todos/{todo_id}",
            UserTodo,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_user_todo(self, todo_id: int) -> None:
        await self._parent._delete(f"/tasks/user-todos/{todo_id}")

    @validate_call
    async def add_user_todo_file(
        self, todo_id: int, attachment: TaskAttachmentCreate
    ) -> UserTodo:
        return await self._parent._post_model(
            f"/tasks/user-todos/{todo_id}/files",
            UserTodo,
            body=attachment.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_user_todo_file(
        self, todo_id: int, attachment_id: str
    ) -> UserTodo:
        return await self._parent._delete_model(
            f"/tasks/user-todos/{todo_id}/files/{attachment_id}", UserTodo
        )

    # -- Group todos -------------------------------------------------------------------

    @validate_call
    async def get_group_todos(self, course: str, semester: str) -> Sequence[GroupTodo]:
        return await self._parent._get_model_list(
            f"/tasks/{course}/{semester}/group-todos", GroupTodo
        )

    @validate_call
    async def create_group_todo(
        self, course: str, semester: str, todo: GroupTodoCreate
    ) -> GroupTodo:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/group-todos",
            GroupTodo,
            body=todo.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def update_group_todo(
        self, todo_id: int, update: GroupTodoUpdate
    ) -> GroupTodo:
        return await self._parent._patch_model(
            f"/tasks/group-todos/{todo_id}",
            GroupTodo,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_group_todo(self, todo_id: int) -> None:
        await self._parent._delete(f"/tasks/group-todos/{todo_id}")

    @validate_call
    async def add_group_todo_file(
        self, todo_id: int, attachment: TaskAttachmentCreate
    ) -> GroupTodo:
        return await self._parent._post_model(
            f"/tasks/group-todos/{todo_id}/files",
            GroupTodo,
            body=attachment.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_group_todo_file(
        self, todo_id: int, attachment_id: str
    ) -> GroupTodo:
        return await self._parent._delete_model(
            f"/tasks/group-todos/{todo_id}/files/{attachment_id}", GroupTodo
        )

    # -- Legacy course user slots ------------------------------------------------------

    @validate_call
    async def get_user_slots(self, course: str, semester: str) -> Sequence[UserSlot]:
        return await self._parent._get_model_list(
            f"/tasks/{course}/{semester}/user-slots", UserSlot
        )

    @validate_call
    async def create_user_slot(
        self, course: str, semester: str, slot: UserSlotCreate
    ) -> UserSlot:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/user-slots",
            UserSlot,
            body=slot.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def update_user_slot(
        self, slot_id: int, update: UserSlotUpdate
    ) -> UserSlot:
        return await self._parent._patch_model(
            f"/tasks/user-slots/{slot_id}",
            UserSlot,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_user_slot(self, slot_id: int) -> None:
        await self._parent._delete(f"/tasks/user-slots/{slot_id}")

    @validate_call
    async def add_user_slot_file(
        self, slot_id: int, attachment: TaskAttachmentCreate
    ) -> UserSlot:
        return await self._parent._post_model(
            f"/tasks/user-slots/{slot_id}/files",
            UserSlot,
            body=attachment.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_user_slot_file(
        self, slot_id: int, attachment_id: str
    ) -> UserSlot:
        return await self._parent._delete_model(
            f"/tasks/user-slots/{slot_id}/files/{attachment_id}", UserSlot
        )

    # -- Personal user dates -----------------------------------------------------------

    @validate_call
    async def get_user_dates(
        self,
        *,
        course: str | None = None,
        semester: str | None = None,
    ) -> Sequence[UserDate]:
        return await self._parent._get_model_list(
            "/tasks/user-dates",
            UserDate,
            params={"course": course, "semester": semester},
        )

    @validate_call
    async def create_user_date(self, date: UserDateCreate) -> UserDate:
        return await self._parent._post_model(
            "/tasks/user-dates",
            UserDate,
            body=date.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def update_user_date(
        self, date_id: int, update: UserDateUpdate
    ) -> UserDate:
        return await self._parent._patch_model(
            f"/tasks/user-dates/{date_id}",
            UserDate,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_user_date(self, date_id: int) -> None:
        await self._parent._delete(f"/tasks/user-dates/{date_id}")

    # -- Task annotations (comments, attachments, associations) ------------------------

    @validate_call
    async def get_annotations(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
    ) -> TaskAnnotation:
        return await self._parent._get_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations",
            TaskAnnotation,
        )

    @validate_call
    async def add_comment(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        comment: TaskCommentCreate,
        *,
        lang: str | None = None,
    ) -> TaskAnnotation:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/comments",
            TaskAnnotation,
            body=comment.model_dump(mode="json"),
            params={"lang": lang},
        )

    @validate_call
    async def update_comment(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        comment_id: str,
        update: TaskCommentUpdate,
    ) -> TaskAnnotation:
        return await self._parent._patch_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/comments/{comment_id}",
            TaskAnnotation,
            body=update.model_dump(mode="json"),
        )

    @validate_call
    async def delete_comment(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        comment_id: str,
    ) -> TaskAnnotation:
        return await self._parent._delete_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/comments/{comment_id}",
            TaskAnnotation,
        )

    @validate_call
    async def add_attachment(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        attachment: TaskAttachmentCreate,
        *,
        lang: str | None = None,
    ) -> TaskAnnotation:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/attachments",
            TaskAnnotation,
            body=attachment.model_dump(mode="json", exclude_none=True),
            params={"lang": lang},
        )

    @validate_call
    async def delete_attachment(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        attachment_id: str,
    ) -> TaskAnnotation:
        return await self._parent._delete_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/attachments/{attachment_id}",
            TaskAnnotation,
        )

    @validate_call
    async def add_association(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        association: TaskAssociationCreate,
        *,
        lang: str | None = None,
    ) -> TaskAnnotation:
        return await self._parent._post_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/associations",
            TaskAnnotation,
            body=association.model_dump(mode="json", exclude_none=True),
            params={"lang": lang},
        )

    @validate_call
    async def delete_association(
        self,
        course: str,
        semester: str,
        source: AnnotationSource,
        source_id: str,
        association_id: str,
    ) -> TaskAnnotation:
        return await self._parent._delete_model(
            f"/tasks/{course}/{semester}/{source}/{source_id}/annotations/associations/{association_id}",
            TaskAnnotation,
        )
