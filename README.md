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

Проверить соответствие CSS и SCSS и контраст в обеих темах можно командой `python3 tests/test_tokens.py`.

## Подключение

Приложения обращаются к ассету по ключу из `resources.json` и для production
фиксируют опубликованный tag. Runtime-подключение, CDN и правила применения
определяет [контракт брендбука](https://github.com/zeta-hq/zeta-brand-book/blob/main/ai/resource-contract.md);
локальные копии токенов и брендового знака не создаются.

Пример URL для прямого подключения после первого релизного тега:

```text
https://cdn.jsdelivr.net/gh/zeta-hq/zeta-resources@<tag>/brand/brand-icon.svg
```
