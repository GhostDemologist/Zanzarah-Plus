# Active Behaviour Type IDs 17–21 — component-state transitions

**Система:** Attack / Critical Hit Behaviour dispatcher.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** code-level branches, helpers, masks и числовые преобразования подтверждены статически; игровые названия состояний и runtime-достижимость не установлены.

## 1. Область и нумерация

Type IDs 17–21 — это значения поля `[Attack/Critical Hit Behaviour record+0x04]`, которые dispatch-ятся через status queue. Они **не являются Support Behaviour Type IDs 17–21**.

При этом каждая ветвь использует отдельные Support Behaviour lookups как условия допуска. Их mapping описан в [Passive Effects — state-transition gates](../passive/state-transition-gates.md).

Общий dispatcher находится в `0x0042EE65`; jump table расположен около `0x0042F2DC`.

## 2. Пять ветвей

| Attack Type ID | Branch | Support gates | Действие |
|---:|---:|---|---|
| 17 | `0x0042EFE4` | Support Type IDs 14 и 19 | Cleanup прежнего состояния; устанавливает mask 1 в component `+0x68`. |
| 18 | `0x0042F047` | Support Type IDs 15 и 19 | Cleanup; устанавливает mask 2. |
| 19 | `0x0042F09C` | Support Type IDs 18 и 19 | Cleanup; устанавливает mask 3; умножает Support fields `+0xD0/+0xCC/+0xC8` на 0.7. |
| 20 | `0x0042F106` | Support Type IDs 16 и 19 | Устанавливает mask 4; умножает `[combatant+0x58]+0x2C` и Support `+0xD0` на 0.5. |
| 21 | `0x0042F15A` | Support Type IDs 17 и 19 | Устанавливает mask 5; очищает combatant flags `+0x2FC/+0x2FD`. |

Каждая ветвь проходит общий cleanup/normalization helper `0x0042F4C0` непосредственно или через один из специализированных helpers.

## 3. Component state и cleanup

`0x00439563` — bit-mask mutator для component `+0x68`:
- при ненулевом mode выполняет OR с mask;
- при нулевом mode очищает mask через AND NOT;
- устанавливает component `+0xB0 = 1`.

`0x0042F4C0` читает текущее значение component `+0x68` и выбирает cleanup прежнего состояния:

| Текущее значение | Cleanup |
|---:|---|
| 1 | очистка mask 1 |
| 2 | очистка mask 2 |
| 3 | `0x0042F464`: очистка mask 3 и inverse multiplier |
| 4 | `0x0042F378`: очистка mask 4 и inverse multiplier |
| 5 | `0x0042F3E2`: очистка mask 5 и повторная очистка flags |

Специализированные helpers:
- `0x0042F404`: применяет state 3 и множитель 0.7 к Support `+0xD0/+0xCC/+0xC8`; cleanup использует ≈1.4285714.
- `0x0042F330`: применяет state 4 и множитель 0.5 к `[combatant+0x58]+0x2C` и Support `+0xD0`; cleanup использует 2.0.
- `0x0042F3BB`: применяет state 5 и очищает `+0x2FC/+0x2FD`; cleanup также очищает их, но не восстанавливает в 1.

State 1 и 2 в исследованном helper path являются mask transitions без обнаруженного дополнительного числового преобразования.

## 4. Restore и временная жизнь

Type IDs 17–21 не имеют отдельных entries в restore switch `0x0042E701` (тот switch обслуживает Type IDs 1–16). Их state cleanup выполняется через `0x0042F4C0` и связанные helpers при последующем переходе состояния.

Это не доказывает универсальный таймер или одинаковую длительность для всех пяти ветвей. Для каждой конкретной записи нужно отдельно учитывать общий queue lifecycle и поля записи.

## 5. Что не установлено

- Игровые названия masks 1–5 и точное соответствие Poison/Burn/Curse/Freeze/Silence.
- Назначение изменяемых component fields `+0x2C/+0xC8/+0xCC/+0xD0`.
- Runtime reachability каждой ветви и фактическая частота.
- Полное значение Support Type IDs 14–19, которые служат gates.

Не следует присваивать состояниям названия только по близости к строкам таблицы или по названиям других Type IDs.

## 6. Источники

- [Общая архитектура Effects](../README.md).
- [Passive Effects — Support gates для state transitions](../passive/state-transition-gates.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §§4–5.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.9, 14.23–14.25.
