# Support Behaviour — state transitions и immunity family

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** отдельные lookup/transition paths подтверждены статически; полные игровые названия ряда состояний и условия runtime-активации остаются открытыми.

## 1. Type ID 13 — movement/jump update path

Support Type ID 13 используется в отдельном movement/jump update path. Support component field `+0x78` сравнивается с 500; затем выполняется lookup Type ID 13. Ненулевой parameter приводит к добавлению 500 к component `+0x78`; нулевой — к вызову `0x0042B11C(0)`.

Lookup использует общий counter-gated helper `0x0043A82B`. Поэтому наличие Support record не гарантирует выполнение ветви: значение может быть заменено fallback при непрохождении counter gate.

Назначение component `+0x78`, helper `0x0042B11C` и точная игровая семантика пока не установлены. Не трактовать это как доказанный jump bonus только по строке таблицы.

## 2. Type IDs 17–21 — shared component-state transitions

Dispatcher Type IDs 17–21 образуют общую state-transition family, а не пять независимых HP damage handlers.

Подтверждённая статическая последовательность:
1. выполняются Support Behaviour lookups;
2. значения сравниваются с ожидаемыми параметрами;
3. вызывается cleanup helper `0x0042F4C0`;
4. устанавливается одна из masks 1–5 в component `+0x68) через `0x00439563`;
5. отдельные Type IDs используют helpers `0x0042F330`, `0x0042F3BB` и `0x0042F404`.

Lookup использует fallback 1.0; соответствующие Support records также имеют `+0x1C = 1.0). Поэтому сравнение с нулём само по себе не доказывает presence-based immunity gate.

## 3. Известные state transitions и cleanup

Helper `0x0042F4C0` нормализует предыдущее состояние перед установкой новой mask.

Для части состояний прослежены парные множители:
- state 3: Support fields `+0xD0/+0xCC/+0xC8` умножаются на 0.7; cleanup использует обратный коэффициент приблизительно 1.4285714;
- state 4: `[combatant+0x58]+0x2C` и Support `+0xD0` умножаются на 0.5; cleanup использует 2.0;
- state 5: очищаются combatant flags `+0x2FC` и `+0x2FD`; cleanup не восстанавливает их в 1.

Точные игровые названия states 1–5 и полное назначение каждого Support lookup не подтверждены.

## 4. Связь с Active Type ID 9\n\nSupport Type ID 13 проверяется в movement/jump path, в котором Attack Type ID 9 управляет gate `combatant+0x2FE`. Подробности этого cross-table взаимодействия вынесены в [Active Effects — movement gate](../active/movement-gate.md).\n\n## 5. Источники

- [Общая архитектура effects](../README.md).
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая сводка](../../exe-analysis/spell-damage-formula.md), §22.10.
- [Подробный журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.23–14.24, 14.33.
