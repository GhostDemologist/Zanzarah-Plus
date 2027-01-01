# Active Behaviour Type IDs 17–21 — component-state transitions

**Система:** Attack / Critical Hit Behaviour dispatcher.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** code-level branches, condition codes, helpers and numeric transformations confirmed statically; runtime reachability and exact FBS03 row mapping remain open.

## 1. Область и нумерация

Type IDs 17–21 — это значения поля `[Attack/Critical Hit Behaviour record+0x04]`, которые dispatch-ятся через status queue. Они **не являются Support Behaviour Type IDs 17–21**.

При этом каждая ветвь использует отдельные Support Behaviour lookups как условия допуска. Их mapping описан в [Passive Effects — state-transition gates](../passive/state-transition-gates.md).

Общий dispatcher находится в `0x0042EE65`; jump table расположен около `0x0042F2DC`.

## 2. Пять ветвей

| Attack Type ID | Branch | Support lookups | Действие |
|---:|---:|---|---|
| 17 | `0x0042EFE4` | Type IDs 14 и 19; 14 return discarded, 19 is checked | Cleanup прежнего состояния; устанавливает condition code 1. |
| 18 | `0x0042F047` | Type IDs 15 и 19; 15 return discarded, 19 is checked | Cleanup; устанавливает condition code 2. |
| 19 | `0x0042F09C` | Type IDs 18 и 19; 18 return discarded, 19 is checked | Cleanup; устанавливает condition code 3; умножает target Support fields `+0xD0/+0xCC/+0xC8` на 0.7. |
| 20 | `0x0042F106` | Type IDs 16 и 19; 16 return discarded, 19 is checked | Устанавливает condition code 4; сбрасывает `[combatant+0x58]+0x2C` в 0 и умножает target Support `+0xD0` на 0.5. |
| 21 | `0x0042F15A` | Type IDs 17 и 19; 17 return discarded, 19 is checked | Устанавливает condition code 5; очищает combatant flags `+0x2FC/+0x2FD`. |

Каждая ветвь проходит общий cleanup/normalization helper `0x0042F4C0` непосредственно или через один из специализированных helpers.

## 3. Component state и cleanup

`0x00439563` — bit-mask mutator для component `+0x68`; в этих handlers codes 1–5 используются как одно текущее condition state:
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
- `0x0042F330`: применяет state 4, обнуляет charge-like field `[combatant+0x58]+0x2C` и умножает target Support `+0xD0` на 0.5; cleanup использует 2.0 для обоих полей. Это восстанавливает `+0xD0`, но нулевой charge-like field остаётся нулевым.
- `0x0042F3BB`: применяет state 5 и очищает `+0x2FC/+0x2FD`; cleanup также очищает их, но не восстанавливает в 1.

State 1 и 2 в исследованном helper path являются condition-code transitions без обнаруженного дополнительного числового преобразования.

**Support immunity gate distinction:** все handlers вызывают соответствующий Support Type ID 14–18, но сразу отбрасывают его float return. Затем они проверяют Support Type ID 19 (`No conditions`, fallback 0.0); только ненулевой Type ID 19 блокирует вызов condition setter. Следовательно, Type IDs 14–18 не являются effective gates в этом status-application path, хотя их lookup может расходовать counter. См. журнал §14.58.

## 4. Restore и временная жизнь

Type IDs 17–21 не имеют отдельных entries в restore switch `0x0042E701` (тот switch обслуживает Type IDs 1–16). Их state cleanup выполняется через `0x0042F4C0` и связанные helpers при последующем переходе состояния.

Это не доказывает универсальный таймер или одинаковую длительность для всех пяти ветвей. Для каждой конкретной записи нужно отдельно учитывать общий queue lifecycle и поля записи.

## 5. Что не установлено

- Runtime reachability каждой ветви и подтверждение condition codes в игре.
- Точные gameplay names изменяемых component fields `+0x2C/+0xC8/+0xCC/+0xD0`.
- Mapping FBS03 Spell Effect variables к Critical A indices; не считать совпадение номеров доказательством.
- Runtime counter effects of Support Type IDs 14–19; статически Type ID 19 является общим gate, а Type IDs 14–18 return discarded.

Табличные labels и handler masks согласуются со следующей статической картой: code 1=Poison, 2=Burn, 3=Curse, 4=Freeze, 5=Silence. Это не доказывает, что конкретная FBS03 Spell Effect variable выбирает соответствующий Critical A index.

## 6. Источники

- [Общая архитектура Effects](../README.md).
- [Passive Effects — Support gates для state transitions](../passive/state-transition-gates.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §§4–5.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.9, 14.23–14.25.
