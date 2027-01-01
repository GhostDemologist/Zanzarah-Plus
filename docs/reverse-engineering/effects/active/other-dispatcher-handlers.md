# Active Behaviour Type IDs 2–8, 10–12 и 14–16 — прочие dispatcher handlers

**Система:** Attack / Critical Hit Behaviour status dispatcher.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** code-level операции подтверждены статически; игровые названия, runtime reachability и полная связь с отдельными Spell rows требуют дополнительных доказательств.

## 1. Назначение документа

Этот документ дополняет индивидуальные описания:
- [Critical A Type ID 1](critical-a-damage-amplification.md);
- [Type ID 9 movement gate](movement-gate.md);
- [Type ID 13 secondary damage](secondary-damage-application.md);
- [Type IDs 17–21 state transitions](state-transitions.md).

Здесь собраны остальные ветви Active dispatcher, для которых уже установлено конкретное машинное действие. Type ID всегда означает поле `[Attack/Critical Hit Behaviour record+0x04]`, а не индекс записи или Support Type ID.

## 2. Сводка handlers

| Type ID | Branch | Подтверждённая операция | Restore |
|---:|---:|---|---|
| 2 | `0x0042EF06` | Сохраняет `[combatant+0x58]+0x2C` и умножает поле на `record+0x1C`. | Восстанавливает исходное `+0x2C`. |
| 3 | `0x0042EF28` | Сохраняет Support component `+0x18` и умножает его на `record+0x1C`. | Восстанавливает Support `+0x18`. |
| 4 | `0x0042EF4C` | Через `0x0042F8C1` читает normalized component value, сохраняет его, умножает на `record+0x1C` и записывает через `0x0042F8D6` в component `+0x78`. | Отдельной ветви restore в `0x0042E701` нет. |
| 5 | `0x0042EF93` | Через `0x0043A8DF` изменяет поле `+0x1C` двух связанных Support component objects с дополнительной property-7 gate. | Отдельной ветви restore в `0x0042E701` нет. |
| 6 | `0x0042EFB2` | При `combatant+0x303 != 0` преобразует отрицательный `record+0x1C` и применяет delta через `0x00439643`. | Отдельной ветви restore в `0x0042E701` нет. |
| 7 | `0x0042F1AE` | Очищает byte `combatant+0x2FC`. | Устанавливает `+0x2FC = 1`. |
| 8 | `0x0042F1BA` | Очищает byte `combatant+0x2FD`. | Устанавливает `+0x2FD = 1`. |
| 10 | `0x0042F205` | Устанавливает `+0x2FF = 1`; записывает `+0x310 = queue due-time + record+0x20`. | Очищает `+0x2FF`. |
| 11 | `0x0042F1D2` | Сохраняет Support component `+0xC8` и умножает его на `record+0x1C`. | Восстанавливает Support `+0xC8`. |
| 12 | `0x0042F1F9` | Устанавливает byte `combatant+0x300 = 1`. | Очищает `+0x300`. |
| 14 | `0x0042F22E` | Сохраняет `[combatant+0x58]+0x2C` и умножает его на -1.0 (меняет знак). | Восстанавливает исходное `+0x2C`. |
| 15 | `0x0042F248` | Ищет подходящий entity в bounded collection и передаёт найденный объект во внешние interface methods. | Отдельной ветви restore нет. |
| 16 | `0x0042F2AE` | При `[combatant+0x2B8] == 1` сохраняет resource/interface state и устанавливает `+0x302 = 1`. | Очищает `+0x302` и восстанавливает resource/interface snapshot. |

Type ID 9 и 13 намеренно вынесены в отдельные документы; Type IDs 17–21 — в документ о component-state transitions.

## 3. Детали специальных ветвей

### Type ID 5 — связанные Support component objects

Dispatcher вызывает `0x0043A8DF`, которая получает значения из двух связанных component objects, умножает их на входной float, преобразует результат в integer и вызывает `0x00439F8B`. Последняя вычисляет delta и передаёт его в bounded counter updater `0x0044AE68`.

Это связывает Type ID 5 с counter/property infrastructure, но само по себе не устанавливает игровое название или семантику изменяемого ресурса.

### Type ID 6 — прямое HP изменение

Attack indices 6–10 имеют Type ID 6 и parameters `+0x1C = 5/10/25/30/50` (embedded strings: `produce 5/10/25/30/50 hitpoint damage`). Ветка ограничена `combatant+0x303 != 0`; parameter из Behavior record преобразуется в signed HP delta и передаётся в `0x00439643`. Это подтверждает отдельный direct HP-damage handler, но не доказывает, что все пять записей runtime-достижимы. Для Attack index `0x09` сохраняется расхождение: constructor parameter и embedded string EXE указывают 30 HP, тогда как пользовательский crosswalk указывает 40 HP; правильное игровое значение пока не установлено. Не смешивать этот Attack Type ID 6 с Support Type ID 6, который участвует в critical probability path.

### Type ID 10 — отдельный state timer

Кроме byte flag `+0x2FF`, ветка записывает `combatant+0x310 = queue due-time + record+0x20`. Это отдельное поле state timer; оно не тождественно общему expiry field `combatant+0x2F4`.

### Type ID 15 — entity search

Ветка использует bounded entity-search helper `0x0042284C`. Для Type ID 15 передаётся distance argument 5.0; внутри helper начальный distance bound равен 100.0. Кандидаты фильтруются по type/state fields, exclusion list и validity byte; расстояние получается через virtual method `+0x48`. Результат — индекс лучшего кандидата или -1. Type ID 15 затем вызывает собственную последовательность virtual methods для найденного объекта.

### Type ID 16 — resource/interface snapshot

При `[combatant+0x2B8] == 1` ветка сохраняет состояние внешнего resource/interface объекта и устанавливает flag `+0x302`. Restore branch очищает flag и восстанавливает snapshot. Полный игровой смысл интерфейса и условия достижения ветви не установлены.

## 4. Ограничения общего restore switch

Restore switch `0x0042E701` содержит entries для Type IDs 1–16, но не для всех ветвей одинаково:
- Type IDs 2, 3, 7, 8, 9, 10, 11, 12, 13, 14 и 16 имеют описанные restore operations;
- для Type IDs 4, 5, 6 и 15 отдельной ветви restore в этом switch не обнаружено;
- отсутствие ветви в switch не доказывает отсутствие другого механизма завершения или очистки.

Type IDs 17–21 используют отдельный component-state cleanup path.

## 5. Источники

- [Общая архитектура Effects](../README.md).
- [Attack/Critical Hit Behaviour table](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Журнал общей инфраструктуры и dispatcher](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.9–14.12, 14.18–14.25.
