# Карта исследуемых систем

Навигационная иерархия систем reverse-engineering. Это карта связей, а не самостоятельное доказательство поведения игры.

## Система применения предметов

- **Скриптовое исполнение предмета** — интерпретация действий скрипта; команда `;` связана с modifyWizform. См. [каталог команд](../../references/script-command-catalog.md).
- **modifyWizform** — [Main.md](modify-wizform/Main.md) описывает общий диспетчер; [OpenQuestions.md](modify-wizform/OpenQuestions.md) содержит цели исследования; [functions/](modify-wizform/functions/) — индивидуальные обработчики.
- **Применение предмета и инвентарь** — получает код результата действия и выбирает ветвь завершения/списания. Это отдельный уровень над Child-функциями; см. [itemfx-section-analysis.md](exe-analysis/itemfx-section-analysis.md), §§8.2–8.3.
- **Объект Fairy и игровые подсистемы** — HP, EXP, состояния и мана изменяются через отдельные поля и helper-функции. Их связи описываются только в пределах прослеженного кода.

## Effects: Active / Passive

- **Effects** — [README.md](effects/README.md) описывает общую архитектуру двух runtime-таблиц, hit-result path и status queue; [OpenQuestions.md](effects/OpenQuestions.md) содержит оставшиеся исследовательские вопросы.
- **Active Effects** — [active/](effects/active/README.md) содержит исследованные группы Attack / Critical Hit Behaviour, включая dispatcher Type IDs 1–21, для которых уже восстановлена конкретная логика.
- **Passive Effects** — [passive/](effects/passive/README.md) содержит Support Behaviour groups и cross-table gates, включая movement/jump Support Type ID 13; не смешивать Support Type IDs 14–19 с Active dispatcher Type IDs 17–21.
- Полная инвентаризация записей остаётся в [spell-behaviour-tables.md](exe-analysis/spell-behaviour-tables.md); арифметика основного spell damage — в [spell-damage-formula.md](exe-analysis/spell-damage-formula.md).

## Правило расширения

Добавлять новые системы и связи после появления профильного Main-документа и подтверждённого основания. Не строить иерархию только по внешним названиям zzdocs/zzio или предположительному назначению поля.
