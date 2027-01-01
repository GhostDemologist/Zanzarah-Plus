# Passive Effects

**Рабочая группа:** Support Behaviour (runtime table, getter `0x004946F7`, 55 записей).

Название Passive Effects используется как проектная группировка Support P. Оно не означает, что каждый Support record всегда активен: для ряда типов lookup зависит от контекста, fallback value и связанного counter object.

## Исследованные группы

- [Damage modifiers в расчёте заклинания](spell-damage-modifiers.md): Support Type IDs 1 и 5, а также подтверждённые Type ID 5 / P indices 5–9.
- [Critical-hit modifiers и запрет критического эффекта](critical-hit-modifiers.md): Type IDs 6, 7, 8 и 10; разные роли в шансе, усилении, защите и запрете критических эффектов.
- [Hit response: transfer-to-heal и Reflect](hit-response.md): Type IDs 11 и 12, включая counter gate.
- [Movement/jump resource branch](movement-jump-support.md): Support Type ID 13 и его связь с Active Type ID 9.\n- [Support gates для Active state transitions](state-transition-gates.md): Support Type IDs 14–19, используемые ветвями Active dispatcher Type IDs 17–21.

## Источники

- [Полная таблица Support Behaviour](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая архитектура effects](../README.md).
- [Журнал общей инфраструктуры](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md).
