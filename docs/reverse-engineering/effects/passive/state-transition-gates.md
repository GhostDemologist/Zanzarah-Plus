# Support Behaviour Type IDs 14–19 — condition lookups and counter behavior

**Система:** Support Behaviour lookup, используемый Active dispatcher branches Type IDs 17–21.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** callsites, exact fallback values, result handling and counter side effects confirmed statically; runtime activation and complete gameplay semantics remain open.

## 1. Важное разграничение

Support Type IDs 14–19 — не те же самые Type IDs 17–21, которые dispatch-ятся из Attack/Critical Hit Behaviour status queue. Они запрашиваются из Active condition handlers, но не все результаты реально используются как gates.

Общая функция lookup `0x0043A82B` возвращает parameter записи или caller fallback и может расходовать associated counter. Сам факт lookup не означает, что возвращённое значение участвует в условии ветвления.

## 2. Mapping Support records

| Support index | Support Type ID | Embedded string |
|---:|---:|---|
| 49 | 14 | `Can't be poison` |
| 53 | 15 | `Can't burn` |
| 50 | 16 | `Can't be frozen` |
| 51 | 17 | `Can't be silent` |
| 52 | 18 | `Can't be curse` |
| 54 | 19 | `No conditions` |

У всех перечисленных записей `record+0x1C = 1.0`. Это подтверждено initializer/table inventory; строки являются embedded strings оригинального EXE, а не доказанными пользовательскими названиями или полной семантикой.

## 3. Где используются

Active dispatcher branches запрашивают пары Support Type IDs:

| Active Type ID | Support lookup | Fallback | Что делает caller с return |
|---:|---|---:|---|
| 17 (Poison) | 14, затем 19 | 0.0 / 0.0 | Type 14 return discarded; Type 19 сравнивается с 0.0 и блокирует condition setter при nonzero. |
| 18 (Burn) | 15, затем 19 | 0.0 / 0.0 | Type 15 return discarded; Type 19 — common gate. |
| 19 (Curse) | 18, затем 19 | 0.0 / 0.0 | Type 18 return discarded; Type 19 — common gate. |
| 20 (Freeze) | 16, затем 19 | 0.0 / 0.0 | Type 16 return discarded; Type 19 — common gate. |
| 21 (Silence) | 17, затем 19 | 0.0 / 0.0 | Type 17 return discarded; Type 19 — common gate. |

Все lookup-и используют `0x0043A82B`. Если matching record и associated counter доступны, helper возвращает `record+0x1C`; иначе возвращает fallback. При property ID 7 == 5 decrement обходится; иначе ненулевой record parameter может привести к расходованию counter и изменению context fields даже тогда, когда caller затем отбрасывает float return. Подробная карта всех 21 callsites и helper side effects — журнал §14.58; property ID 7 capacity policy — §14.59.

**Ключевой результат:** Support Type ID 19 (`No conditions`) с fallback `0.0` — единственный из этих lookup results, который реально используется как gate для condition application. Ненулевой return блокирует установку статуса. Support Type IDs 14–18 также запрашиваются с fallback `0.0`, но их return сразу `FSTP ST(0)`; они не блокируют соответствующие статусы в этих handlers, хотя helper side effects/counter consumption сохраняются. Это code-level mismatch с embedded strings `Can't be ...`.

## 4. Границы вывода

Подтверждено:
- Support indices 49–54 содержат Type IDs 14–19 в указанном mapping;
- все пять Active condition handlers запрашивают одну status-specific Type ID 14–18 и общий Type ID 19;
- fallback всех этих lookups равен `0.0`;
- только Type ID 19 return реально блокирует condition setter; Type IDs 14–18 return discarded;
- discarded lookup всё ещё может расходовать associated counter через `0x0043A82B`.

Не установлено:
- почему original handlers отбрасывают return Type IDs 14–18, несмотря на embedded labels `Can't be ...`;
- являются ли эти records нерабочими в original EXE или существуют другие non-helper paths;
- runtime reachability и counter state всех комбинаций.

## 5. Источники

- [Active Effects — component-state transitions](../active/state-transitions.md).
- [Общая архитектура Effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.8, 14.23–14.25, 14.31–14.34.
