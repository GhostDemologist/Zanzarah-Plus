# Active Effects

**Рабочая группа:** Attack / Critical Hit Behaviour (runtime table, getter `0x004946C4`, 43 записи).

Здесь описываются активные эффекты в принятой проектом группировке Critical A. Это не означает, что каждая запись таблицы вызывается только критическим ударом: фактический путь определяется тем, какой индекс записан в объекте и какой Type ID находится внутри записи.

## Исследованные группы

- [Critical A 0x01–0x05 — временное увеличение получаемого урона](critical-a-damage-amplification.md): общий Type ID 1 handler, множители 1.2–2.0, регистрация в status queue, независимые gates и expiry/restore.
- [Attack Type ID 9 — gate в movement/jump update path](movement-gate.md): взаимодействие с Support Type ID 13 через `combatant+0x2FE`.\n- [Attack Type ID 13 — дополнительное применение damage к owner/source](secondary-damage-application.md): dispatcher flag `receiver+0x301` и повторный вызов hit application.

## Источники

- [Полная таблица записей и constructor arguments](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Общая архитектура effects](../README.md).
- [Хронологический журнал исследования](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md).

Неисследованные записи не перечисляются как будто их runtime-семантика уже установлена.
