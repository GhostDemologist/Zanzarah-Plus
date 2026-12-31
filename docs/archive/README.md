# Архив документации

Этот каталог хранит копии документов до реорганизации структуры 2026-12-31.

- `pre-reorganization-2026-12-31/` — неизменённые снимки исходных файлов перед переносом/сокращением. Имена с `__` кодируют исходный путь; исключения `README.md` и `documentation-audit.md` были сохранены в корне этого снимка.
- `obsolete/` — прежние версии документов, которые были заменены актуальными сводками или перенесены в более подходящую роль.

Архивные копии нужны для аудита происхождения и восстановления текста. Они **не являются действующими источниками истины** и не должны обновляться вместе с актуальными документами. Ссылки на них используются только для исторического контекста.

## Снимки до реорганизации

| Исходный файл | Архивная копия | SHA исходного blob |
|---|---|---|
| `docs/README.md` | `pre-reorganization-2026-12-31/README.md` | `b31795b11c937d440faa4247ba39f4465217588d` |
| `docs/reverse-engineering/README.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__README.md` | `f22a244b0970324310166932e9bd75366c5d15a2` |
| `docs/reverse-engineering/knowledge-register.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__knowledge-register.md` | `a343cdd72cac6329ea2f0b689c5abef4b71038ec` |
| `docs/reverse-engineering/exe-analysis/README.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__README.md` | `096c0697d3aefe07f4ab088209fd6defdd0265c1` |
| `docs/reverse-engineering/exe-analysis/current-executable-inventory.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__current-executable-inventory.md` | `b66eaa796b6983d1f34d7e6ffc7ebea162352e1e` |
| `logs/README.md` | `pre-reorganization-2026-12-31/logs__README.md` | `f3c9c5e04dd9167634dec3c15754a0eef02abf3b` |
| `logs/exe-analysis/bookfix-section-analysis.md` | `pre-reorganization-2026-12-31/logs__exe-analysis__bookfix-section-analysis.md` | `413b825245a0a9f5592bdc2a3d470c5eb63c9837` |
| `docs/reverse-engineering/exe-analysis/small-enemy-icons-investigation-log.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__small-enemy-icons-investigation-log.md` | `b65d4308cd35b767ed349a0cb066ee80d82dba08` |
| `docs/reverse-engineering/exe-analysis/address-value-index.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__address-value-index.md` | `01db5bd3789f481a077cde62e89322b66cdeb0f7` |
| `docs/reverse-engineering/exe-analysis/executable-samples.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__executable-samples.md` | `eec657e03cda010ce71bdff98e939eb3346a8a21` |
| `docs/reverse-engineering/exe-analysis/candidate-cross-comparison.md` | `pre-reorganization-2026-12-31/docs__reverse-engineering__exe-analysis__candidate-cross-comparison.md` | `ded574d09722b1a0cf174afd97594717b51304fd` |

## Перенесённые материалы

- `docs/reverse-engineering/exe-analysis/small-enemy-icons-investigation-log.md` перенесён без переписывания в `logs/exe-analysis/small-enemy-icons-investigation-log.md`; снимок прежнего расположения сохранён в `pre-reorganization-2026-12-31/`.

## Устаревшие активные документы

- `obsolete/documentation-audit-chronology-2026-12-29-to-2026-12-30.md` — прежний подробный журнал ревизии; активный `docs/documentation-audit.md` теперь содержит текущее состояние и правила, а не всю историю аудита.
- `obsolete/resolution-patch-in-itemfx-candidate.md` — отдельный отчёт по историческому EXE-патчу; его технические факты сведены в `current-executable-inventory.md`, §5.5.
- `obsolete/modifications-catalog-v0.2-2026-12-11.md` — первоначальный каталог модификаций с устаревшими требованиями DLL/INI/Launcher и описаниями четырёх модулей; актуальные статусы находятся в `docs/modifications/registry.md`, а бинарные доказательства — в профильных EXE-отчётах.
