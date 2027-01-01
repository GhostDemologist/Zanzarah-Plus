# Attack Behaviour Type ID 13 — дополнительное применение damage к owner/source

**Система:** Attack / Critical Hit Behaviour.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** статическая логика подтверждена; соответствие конкретному Spell Effect ID и runtime-достижимость отдельных заклинаний не установлены.

## 1. Запись

Attack/Critical Hit Behaviour index `0x27` (decimal 39):
- Type ID `[record+0x04] = 13`;
- embedded string: `Enemy take own damage`;
- параметры записи приведены в [табличном inventory](../../exe-analysis/spell-behaviour-tables.md), §4.

Index `0x27` — это индекс записи. Type ID 13 — отдельное поле внутри неё.

## 2. Dispatcher и дополнительное применение

В status dispatcher Type ID 13 устанавливает byte flag `receiver+0x301 = 1`. В основном hit application path `0x0043A4B6` после основного вызова `0x0042E384` проверяется этот flag. Если он ненулевой, `0x0042E384` вызывается повторно для owner/source object с исходным signed damage delta; первоначальный receiver передаётся как противоположная сторона вызова.

Restore path `0x0042E701` для Type ID 13 очищает `receiver+0x301`.

Это подтверждает дополнительное применение того же damage delta к owner/source object. Название embedded string согласуется с этим поведением, но само по себе не устанавливает пользовательское название эффекта.

## 3. Не смешивать с Support Reflect

Support index 47 / Type ID 12 — отдельная запись другой таблицы. Она применяет 50% signed damage delta через рекурсивный вызов `0x0042E384` при успешном Support lookup и прохождении counter gate.

Итак, имеются два разных механизма:
- **Attack Type ID 13:** повторное применение исходного delta через flag `+0x301`.
- **Support Type ID 12:** дополнительное применение scaled delta (parameter 0.5) внутри `0x0042E384`, с отдельным lookup/counter gate.

Не объединять их под одним названием «Reflect».

## 4. Связь с Soul Thief

Spell Effect variable `0x27` и Attack Behaviour index `0x27` — разные пространства идентификаторов. Совпадение числового значения не доказывает, что Soul Thief выбирает Attack index 39 / Type ID 13.

Для подтверждения связи необходимо проследить конкретную FBS03 Spell row и её Behavior index до runtime property/receiver. До этого соответствие Soul Thief и Type ID 13 остаётся гипотезой.

## 5. Источники

- [Общая архитектура effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Журнал Critical A / shared dispatcher](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.18, 14.25, 14.27–14.30.
