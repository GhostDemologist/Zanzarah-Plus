# Support Behaviour — hit response: transfer-to-heal и Reflect

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** статические lookup и HP/damage paths подтверждены; фактическое runtime-срабатывание зависит от counter gate и условий объекта.

## 1. Общий lookup helper

Оба эффекта получают Support record через `0x0043A82B`. Это не простой getter:
- если property ID 7 == 5, helper возвращает record parameter напрямую;
- иначе проверяется associated counter object;
- при ненулевом counter он уменьшается на 1, а связанные context fields изменяются;
- при нулевом counter возвращается fallback caller-а.

Следовательно, наличие записи не равно её фактической активации. Семантика counter в терминах игры пока неизвестна.

## 2. Support Type ID 11 — transfer damagepoints to own puppet hitpoints

Support index 46 / Type ID 11:
- parameter `record+0x1C = 1.0`;
- embedded string: `transform damagepoints at the enemy to hitpoints at the own puppet`.

В `0x004497C5` lookup Type ID 11 использует fallback 0. Если helper возвращает 1.0, отрицательный signed damage delta инвертируется, умножается на parameter и передаётся в `0x0042F6CA` для owner object. При прохождении объектного gate HP-like component обновляется через `0x00439643`.

Для обычного отрицательного damage delta это арифметически соответствует heal owner/source side. Но не следует безоговорочно называть это универсальным вампиризмом: действие зависит от lookup/counter и условий HP update.

## 3. Support Type ID 12 — Reflect damage

Support index 47 / Type ID 12:
- parameter `record+0x1C = 0.5`;
- embedded string: `Reflect damage`.

В `0x0042E384` lookup Type ID 12 использует fallback 0. При успешном lookup и ненулевом `result+0x10` signed damage delta умножается на 0.5 и повторно передаётся в `0x0042E384` для связанного owner/source object.

Этот путь одновременно блокирует обычную регистрацию текущего Behavior record в status queue для данного hit result. Поэтому Reflect — не просто дополнительная доля урона: он меняет и дальнейшую обработку result.

## 4. Разграничение с Attack Type ID 13

Attack Type ID 13 использует `receiver+0x301` и повторно применяет исходный delta к owner/source object после основного hit result. Это не Support Type ID 12: у него другой lookup, другой parameter и другое место в control flow.

См. [Active: secondary damage application](../active/secondary-damage-application.md).

## 5. Источники

- [Общая архитектура и hit path](../README.md); ранняя гипотеза Type ID 11 в [spell-damage-formula.md](../../exe-analysis/spell-damage-formula.md), §13, superseded уточнением §17.4; актуальная запись — этот документ.
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая архитектура effects](../README.md).
- [Подробный журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.27–14.34.
