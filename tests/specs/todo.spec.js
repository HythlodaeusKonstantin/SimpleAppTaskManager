const { test, expect } = require('@playwright/test');

const uniqueTitle = `Задача E2E ${Date.now()}`;
const editedTitle = `${uniqueTitle} (обновлено)`;

test.describe('ToDo App E2E', () => {
  test('lifecycle: create → toggle → edit → delete', async ({ page }) => {
    await page.goto('/');

    await expect(page.getByRole('heading', { name: 'Список задач' })).toBeVisible();

    // Create
    await page.getByPlaceholder('Новая задача').fill(uniqueTitle);
    await page.getByRole('button', { name: 'Добавить' }).click();

    const item = page.locator('li.todo-item', { hasText: uniqueTitle }).first();
    await expect(item).toBeVisible();

    // Toggle complete
    const checkbox = item.locator('input[type="checkbox"]');
    await checkbox.check();
    await expect(item.locator('.title')).toHaveClass(/completed/);

    // Edit title: capture stable id before HTMX replaces node
    const itemId = await item.getAttribute('id');
    await item.getByRole('button', { name: 'Редактировать' }).click();

    const sameItem = page.locator(`#${itemId}`);
    const inlineForm = sameItem.locator('form');
    await expect(inlineForm).toBeVisible();

    const inlineInput = inlineForm.locator('input[name="title"]');
    await inlineInput.fill(editedTitle);
    await inlineForm.getByRole('button', { name: 'Сохранить' }).click();

    await expect(page.locator('li.todo-item .title', { hasText: editedTitle })).toBeVisible();

    // Delete and expect immediate removal
    const updatedItem = page.locator('li.todo-item', { hasText: editedTitle }).first();
    await updatedItem.getByRole('button', { name: 'Удалить' }).click();
    await expect(updatedItem).toHaveCount(0);
  });
}); 