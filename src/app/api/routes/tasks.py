from fastapi import APIRouter, HTTPException, status

from src.app.schemas.voice import Task, TaskCreate, TaskReplace, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])
tasks = []
next_id = 1


@router.get("", response_model=list[Task])
def get_tasks() -> list[Task]:
    return tasks


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    global next_id
    
    new_task = {
    "id": next_id,
    "title": payload.title,
    "done": payload.done
}
    tasks.append(new_task)
    next_id += 1
    return new_task


@router.put("/{task_id}", response_model=Task)
def replace_task(task_id: int, payload: TaskReplace) -> Task:

    task = next(
        (item for item in tasks if item["id"] == task_id),
        None
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task["title"] = payload.title
    task["done"] = payload.done

    return task

@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int,payload: TaskUpdate) -> Task:
    task = next(
            (item for item in tasks if item["id"] == task_id),
            None
        )
    
    if task is None:
        raise HTTPException(
             status_code=status.HTTP_404_NOT_FOUND,
             detail="Task not found"
            )
    updates = payload.model_dump(exclude_unset=True)
    task.update(updates)

    return tasks


@router.delete("/{task_id}")
def delete_task(task_id: int) -> dict[str, str]:
    task = next(
                (item for item in tasks if item["id"] == task_id),
                None
            )
        
    if task is None:
            raise HTTPException(
                 status_code=status.HTTP_404_NOT_FOUND,
                 detail="Task not found"
                )
    tasks.remove(task)
    return {"message": "Task deleted successfully"}


def raise_not_implemented(endpoint: str) -> None:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=f"Template endpoint pending implementation: {endpoint}",
    )





