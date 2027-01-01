# Support Behaviour Type ID 13 — movement/jump resource branch

**Система:** Support Behaviour lookup, используемый в movement/jump update path.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** lookup, jump-charge field and helper side effects confirmed statically; gameplay meaning of the separate state flags remains open.

## 1. Запись

Support index 48:
- Type ID `[record+0x04] = 13`;
- parameter `[record+0x1C] = 1.0`;
- embedded string: `Use support spell instead off jumppower`.

Index 48 — индекс Support Behaviour record. Type ID 13 — отдельное поле записи.

## 2. Movement/jump update path

В update routine:
1. читается jump component `[combatant+0x284]+0x78` (current charge);
2. если значение меньше 500, ветвь может выполнить Support Type ID 13 lookup;
3. если значение не меньше 500, ненулевой `combatant+0x2FE` пропускает дальнейшую проверку;
4. при наличии Support component вызывается `0x0043A82B(Type ID 13, fallback 0)`;
5. ненулевой результат вызывает `0x004396BE` с delta 500 для jump component `[combatant+0x284]+0x78` и вызывает `0x0042B11C(1)` на component `[combatant+0x288]`;
6. нулевой результат вызывает `0x0042B11C(0)` на `[combatant+0x288]`;
7. затем обновляется byte `combatant+0x0C` из `[combatant+0x58]+0x0C`.

Attack Behaviour Type ID 9 очищает `combatant+0x2FE`; его restore path устанавливает byte обратно в 1. Это отдельный Active Behaviour gate, описанный в [movement-gate.md](../active/movement-gate.md).

## 3. Counter gate

Lookup выполняется через общий helper `0x0043A82B`, а не простым чтением записи:
- при property ID 7 == 5 возвращается record parameter напрямую;
- иначе parameter возвращается только при ненулевом associated counter, который уменьшается на 1;
- при нулевом counter возвращается fallback 0.

Поэтому наличие Support index 48 само по себе не гарантирует ненулевой результат и выполнение ветви +500. Helper `0x004396BE` добавляет delta к current charge `+0x78`, устанавливает change flag `+0xB0`, увеличивает version field `+0x74` и ограничивает значение диапазоном `0..+0x70`.

## 4. Границы интерпретации

Подтверждено:
- Support index 48 имеет Type ID 13, parameter 1.0 и указанную embedded string;
- Type ID 13 используется в movement/jump update path;
- результат lookup выбирает между delta +500 к component `+0x78` и вызовом `0x0042B11C(0)`;
- Attack Type ID 9 управляет отдельным gate `combatant+0x2FE`.

Не установлено:
- gameplay meaning of `[combatant+0x288]+0x38/+0x08`;
- whether the +500 jump-charge step represents support-spell charge, jump substitution or another transition;
- exact gameplay condition and lifecycle of the associated counter.

Embedded string согласуется с observed branch, но не доказывает полное назначение полей.

## 5. Источники

- [Active Effects — Attack Type ID 9 movement gate](../active/movement-gate.md).
- [Общая архитектура Effects](../README.md).
- [Support Behaviour table](../../exe-analysis/spell-behaviour-tables.md), §5, index 48.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §14.33 и §14.34.
