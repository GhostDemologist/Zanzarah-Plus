# Attack Behaviour Type ID 9 — gate в movement/jump update path

**Система:** Attack / Critical Hit Behaviour.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** статическая связь с gate подтверждена; игровое название и происхождение эффекта не установлены.

## 1. Наблюдаемое действие

В movement/jump update routine читается byte `combatant+0x2FE`. При `Support component+0x78 >= 500` ненулевой `combatant+0x2FE` пропускает ветвь дальнейшей проверки Support Type ID 13.

Attack Behaviour Type ID 9 управляет этим byte:
- apply path очищает `combatant+0x2FE`;
- restore path устанавливает `combatant+0x2FE = 1`.

Таким образом, Type ID 9 меняет gate, который влияет на последующее выполнение movement/jump update path.

## 2. Связь с Support Type ID 13

При разрешённой ветви и наличии Support component выполняется lookup Support Type ID 13 через `0x0043A82B` с fallback 0:
- ненулевой результат вызывает `0x004396BE` с delta 500 для Support component `+0x78`;
- нулевой результат вызывает `0x0042B11C(0)`;
- затем обновляется byte `combatant+0x0C` из `[combatant+0x58]+0x0C`.

Support table index 48 / Type ID 13 имеет parameter 1.0 и embedded string `Use support spell instead off jumppower`. Этот cross-table path подробно описан в [Passive Effects — state transitions and immunity](../passive/state-transitions-and-immunity.md).

## 3. Границы интерпретации

Подтверждено статически:
- Attack Type ID 9 переключает gate `combatant+0x2FE`;
- Support Type ID 13 участвует в отдельном movement/jump update path;
- результат Support lookup определяет выбор между изменением `+0x78) на 500 и вызовом `0x0042B11C(0)`.

Не установлено:
- точное назначение `Support component+0x78`;
- семантика `0x0042B11C`;
- является ли delta 500 ресурсом, промежуточным параметром или фактической заменой jump power;
- точное игровое название Attack Type ID 9.

Embedded strings согласуются с control flow, но не заменяют трассировку полного игрового механизма.

## 4. Источники

- [Общая архитектура effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §14.33.
