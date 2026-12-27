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

- https://zeta.eiztrips.dev/resources/styles/tokens.css
- https://zeta.eiztrips.dev/resources/brand/brand-icon.svg
- https://zeta.eiztrips.dev/resources/manifest.json

Меняйте исходники через PR. Перед слиянием проверьте `python3 -m unittest discover -s tests`.
После merge в main GitHub Actions публикует проверенный bundle.json в Releases.
Сервис платформы опрашивает последний релиз каждые 60 секунд и переключается
после проверки файлов в RustFS. URL конкретного коммита — `/resources/v/<полный SHA>/styles/tokens.css`.
Для отката верните нужный релиз через `gh release edit assets-<SHA> --latest`.
Новые ресурсы публикуйте до приложений, которые их используют.

Ручной запуск workflow также собирает образ сервиса. Изменения server.py и
валидатора в работающем сервисе требуют обновления digest в zeta-platform.
Обычная публикация CSS и SVG не перезапускает приложения.
