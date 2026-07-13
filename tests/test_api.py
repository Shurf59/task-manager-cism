import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_create_task_success(client):
    """Проверка успешного создания задачи через POST /api/v1/tasks"""
    payload = {
        "title": "Тестовая задача",
        "description": "Описание тестовой задачи",
        "priority": "HIGH"
    }

    response = await client.post("/api/v1/tasks", json=payload)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["priority"] == "HIGH"
    assert data["status"] == "PENDING"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_task_by_id_not_found(client):
    """Проверка получения ошибки 404, если задачи нет"""
    fake_uuid = "00000000-0000-0000-0000-000000000000"
    response = await client.get(f"/api/v1/tasks/{fake_uuid}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Task not found"


@pytest.mark.asyncio
async def test_get_tasks_pagination_and_filter(client):
    """Проверка получения списка задач с пагинацией"""
    # Сначала создадим задачу
    await client.post("/api/v1/tasks", json={"title": "Task 1", "priority": "LOW"})

    # Запрашиваем список
    response = await client.get("/api/v1/tasks?limit=10&offset=0&priority=LOW")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["priority"] == "LOW"
