from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import get_session, wait_for_db, create_database_tables
from .models import Todo

app = FastAPI(title="HTMX Todo App")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
async def on_startup() -> None:
    await wait_for_db()
    await create_database_tables()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Todo).order_by(Todo.created_at.desc()))
    todos = list(result.scalars())
    return templates.TemplateResponse("index.html", {"request": request, "todos": todos})


@app.post("/todos", response_class=HTMLResponse)
async def create_todo(request: Request, title: str = Form(...), session: AsyncSession = Depends(get_session)):
    title = title.strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Title is required")
    todo = Todo(title=title)
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return templates.TemplateResponse("partials/todo_item.html", {"request": request, "todo": todo})


@app.patch("/todos/{todo_id}/toggle", response_class=HTMLResponse)
async def toggle_todo(request: Request, todo_id: int, session: AsyncSession = Depends(get_session)):
    todo = await session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    todo.completed = not todo.completed
    await session.commit()
    await session.refresh(todo)
    return templates.TemplateResponse("partials/todo_item.html", {"request": request, "todo": todo})


@app.get("/todos/{todo_id}", response_class=HTMLResponse)
async def view_todo(request: Request, todo_id: int, session: AsyncSession = Depends(get_session)):
    todo = await session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return templates.TemplateResponse("partials/todo_item.html", {"request": request, "todo": todo})


@app.get("/todos/{todo_id}/edit", response_class=HTMLResponse)
async def edit_todo_form(request: Request, todo_id: int, session: AsyncSession = Depends(get_session)):
    todo = await session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return templates.TemplateResponse("partials/todo_edit_form.html", {"request": request, "todo": todo})


@app.post("/todos/{todo_id}/edit", response_class=HTMLResponse)
async def edit_todo(request: Request, todo_id: int, title: str = Form(...), session: AsyncSession = Depends(get_session)):
    todo = await session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    title = title.strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Title is required")
    todo.title = title
    await session.commit()
    await session.refresh(todo)
    return templates.TemplateResponse("partials/todo_item.html", {"request": request, "todo": todo})


@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int, session: AsyncSession = Depends(get_session)):
    todo = await session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    await session.delete(todo)
    await session.commit()
    # Возвращаем 200 с пустым телом: при hx-swap="outerHTML" элемент будет заменён на пустоту (удалён)
    return HTMLResponse(content="", status_code=status.HTTP_200_OK) 