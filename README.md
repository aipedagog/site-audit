# site-audit — аудит сайта советом ИИ

Скилл для **Claude Code**: даёшь ссылку на сайт/лендинг — скилл снимает страницу,
даёт её прочитать **нескольким разным моделям с чистого листа** (тест: понятен ли продукт
сам по себе) и собирает честный HTML-разбор на рабочий стол: что считалось, сильные
стороны, слабые места, топ-правки, мнения по советникам.

## Что нужно
- Скилл **`alena-council`** (опрос нескольких моделей одним ключом):
  https://github.com/aipedagog/alena-council
- **Firecrawl MCP** для снятия страницы (свой ключ Firecrawl). Если не подключён —
  можно сохранить текст страницы вручную.

## Установка
Попроси Claude Code:

> Поставь скилл из репозитория https://github.com/aipedagog/site-audit
> в мою папку скиллов (~/.claude/skills). И поставь рядом alena-council.

Или вручную:
```bash
git clone https://github.com/aipedagog/site-audit ~/.claude/skills/site-audit
git clone https://github.com/aipedagog/alena-council ~/.claude/skills/alena-council
```

## Автор
Скилл из набора **Алёны Быковской / KeyBrain** (курс по Claude Code). Лицензия — MIT.
