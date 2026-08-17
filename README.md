# ZETA Resources

Публичные, готовые к подключению ресурсы бренда ZETA. Этот репозиторий —
канонический источник ассетов; правила их применения и UI-рекомендации живут в
[zeta-brand-book](https://github.com/zeta-hq/zeta-brand-book).

## Структура

| Путь | Назначение |
| --- | --- |
| [`brand/brand-icon.svg`](brand/brand-icon.svg) | Компактный знак ZETA для favicon, app icon, аватара продукта и обложки интеграции. |
| [`reference/DESIGN_EXAMPLE.jpg`](reference/DESIGN_EXAMPLE.jpg) | Исходный визуальный референс бренда. Не используйте его как UI-ассет. |
| [`styles/tokens.css`](styles/tokens.css) | Канонические CSS-токены палитры, типографики, отступов, состояний и тем. |
| [`styles/tokens.scss`](styles/tokens.scss) | SCSS-адаптер над CSS custom properties. |

[`resources.json`](resources.json) — машиночитаемый контракт: по стабильному
ключу он задаёт путь, MIME-тип и назначение каждого публичного ресурса.

## Подключение

Приложения должны фиксировать версию ресурса в зависимости (пакет, Git tag или
собственная копия с указанием исходной версии) и обращаться к ассету по ключу
из `resources.json`. Для просмотра и скачивания используйте файлы из этого
репозитория; не создавайте альтернативные версии знака без согласования.

Пример URL для прямого подключения после первого релизного тега:

```text
https://raw.githubusercontent.com/zeta-hq/zeta-resources/<tag>/brand/brand-icon.svg
```
