# Support Behaviour Type IDs 14–19 — gates для component-state transitions

**Система:** Support Behaviour lookup, используемый Active dispatcher branches Type IDs 17–21.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** callsites, запрашиваемые Type IDs и fallback values подтверждены статически; полная игровая семантика и runtime-активация не установлены.

## 1. Важное разграничение

Support Type IDs 14–19 — не те же самые Type IDs 17–21, которые dispatch-ятся из Attack/Critical Hit Behaviour status queue. Support records используются как условия допуска для Active state-transition branches.

Общая функция lookup `0x0043A82B` имеет counter/property gates. Поэтому нельзя считать, что Support record presence автоматически включает или блокирует состояние.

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

| Active dispatcher Type ID | Support lookups |
|---:|---|
| 17 | 14 и 19 |
| 18 | 15 и 19 |
| 19 | 18 и 19 |
| 20 | 16 и 19 |
| 21 | 17 и 19 |

Все lookup-и используют `0x0043A82B`. При property ID 7 == 5 helper возвращает найденный parameter без decrement. Иначе он возвращает parameter только при ненулевом associated counter, уменьшая его на 1; при нулевом counter возвращает caller fallback.

В этих конкретных ветвях fallback равен 1.0, а соответствующие records также имеют parameter 1.0. Поэтому одно лишь сравнение возвращённого значения с 1.0 не позволяет отличить отсутствие активной записи от успешного lookup. Значение helper-а здесь важно также из-за побочных эффектов counter/context.

## 4. Границы вывода

Подтверждено:
- Support indices 49–54 содержат Type IDs 14–19 в указанном mapping;
- Active dispatcher Type IDs 17–21 запрашивают соответствующие пары Support Type IDs;
- lookup использует общий counter-gated helper;
- Support Type ID 19 участвует во всех пяти state-transition ветвях.

Не установлено:
- что эти records являются универсальным иммунитетом во всех боевых путях;
- точное назначение counter-а и property ID 7;
- гарантированная блокировка каждого состояния при наличии соответствующей записи;
- runtime reachability всех комбинаций.

Embedded strings подсказывают возможное назначение gate-ов, но не доказывают, что проверка работает как простая presence-based immunity.

## 5. Источники

- [Active Effects — component-state transitions](../active/state-transitions.md).
- [Общая архитектура Effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.8, 14.23–14.25, 14.31–14.34.
