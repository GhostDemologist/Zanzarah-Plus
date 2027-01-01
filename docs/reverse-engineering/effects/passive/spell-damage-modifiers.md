# Support Behaviour — damage modifiers в расчёте заклинания

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** арифметика и Type ID lookup подтверждены статически; runtime-тесты округления и точная привязка каждого игрового Spell к FBS03 index требуют отдельных данных.

## 1. Два отдельных lookup в основном damage formula

Функция `0x004497C5` вызывает общий Support lookup helper `0x0043A82B` для:
- Type ID 5 с fallback 1.0 из текущего spell-processing context;
- Type ID 1 с fallback 1.0 из отдельного объекта/context.

Возвращённые значения перемножаются и входят в основной SpellF multiplier. Не следует считать, что два lookup получают один и тот же объект.

### Type ID 5

Статически подтверждено соответствие Support P indices 5–9:
- Type ID 5;
- float `record+0x1C`: 1.2, 1.4, 1.6, 1.8, 2.0;
- применение в основном SpellF расчёте до integer conversion helper `0x00535370`.

Это соответствует множителям +20/+40/+60/+80/+100% для текущего spell-processing context.

### Type ID 1

Type ID 1 используется вторым lookup в основном damage formula с fallback 1.0. Его точный игровой crosswalk и назначение всех возможных Support records здесь не выводятся только из самого callsite. Значение из отдельного контекста умножается на Type ID 5 factor.

## 2. Lookup helper и counter gate

`0x0043A82B` — не простой getter. Он получает Support record через `0x00449AB9` и `0x004064A4`, проверяет Type ID через property getter `0x004947F9), а затем может проверить associated counter object.

Если property ID 7 равен 5, helper возвращает record parameter напрямую. Иначе parameter возвращается только при ненулевом associated counter; counter уменьшается на 1, а контекстные поля `+0xA8` и `+0xB4` изменяются. Если условие не пройдено, возвращается caller fallback.

Следовательно, Support record presence alone не гарантирует применение multiplier. Семантика property ID 7 и counter object в игровом термине пока неизвестна; не называть его без доказательств зарядом, cooldown или ресурсом.

## 3. Damage conversion boundary

Основной damage float проходит через `0x00535370`, который выполняет float-to-integer conversion с округлением в сторону нуля. Type ID 5 multiplier применяется до этой конверсии. Runtime boundary tests для комбинаций, чувствительных к дробной части, не выполнялись.

## 4. Не путать с Attack/Critical Hit Behaviour

Support Type ID 5 — компонент основного spell damage calculation. Это не Attack/Critical Hit Behaviour Type ID 1, хотя в обеих системах присутствуют множители и числовые последовательности.

Support Type ID 7 отдельно участвует в критическом damage path; он описан в [critical-hit-modifiers.md](critical-hit-modifiers.md).

## 5. Источники

- [Общая формула урона](../../exe-analysis/spell-damage-formula.md), §§7–9, 17–19.
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Knowledge register](../../knowledge-register.md), EXE-F-013–020.
