# Passive Effects

**Рабочая группа:** Support Behaviour (runtime table, getter `0x004946F7`, 55 записей, indices `0x00–0x36`).

Название Passive Effects используется как проектная группировка Support P. Оно не означает, что каждый Support record всегда активен: применение зависит от caller context, fallback value, наличия связанного component и общего counter gate.

## Общая модель Support Behaviour

### Таблица и идентификаторы

Support index выбирает запись в runtime table; DWORD `[record+0x04]` задаёт внутренний Type ID; параметры находятся в остальных полях записи. Эти уровни нельзя смешивать с пользовательским номером эффекта или Spell column 13.

- Getter: `0x004946F7`.
- Runtime base: `0x005FF1B8`.
- Record stride: `0x2C`.
- Record count: 55.
- Constructor: `0x0049ACE2`; initializer: `0x0049AD77`.

Полный inventory и constructor arguments находятся в [spell-behaviour-tables.md](../../exe-analysis/spell-behaviour-tables.md), §5. Семантика параметров зависит от Type ID; не следует считать `+0x1C`, `+0x20` и `+0x24` универсальными полями одного назначения.

### Общий lookup helper

Исследованные consumers используют helper `0x0043A82B`. Он не является простым getter-ом:

1. По caller context и индексу получает Support record.
2. Сверяет внутренний Type ID записи с запрошенным Type ID.
3. При property ID 7 == 5 возвращает параметр записи без decrement associated counter.
4. В остальных случаях проверяет associated counter object. При ненулевом counter уменьшает его на 1 и возвращает параметр; при нулевом counter возвращает fallback, переданный caller-ом.

Из этого следуют общие ограничения:

- Наличие записи в таблице само по себе не означает, что её параметр будет возвращён.
- Fallback — часть семантики конкретного callsite. Один и тот же Type ID может иметь разные fallback values в разных consumers.
- Lookup может иметь побочный эффект — расход counter — даже если последующая ветвь не использует полученное значение.
- Property ID 7 == 5 — статически подтверждённый bypass decrement; игровое название свойства и counter пока не установлены.
- Не следует называть counter зарядом, cooldown или ресурсом без отдельного доказательства.

Подробная реконструкция helper-а и его 21 статического caller-а содержится в [журнале исследования](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), в частности §§14.43–14.53.

### Контекст lookup — часть эффекта

На прямом hit path в `0x004497C5` подтверждены следующие контексты:

| Support Type ID | Lookup context | Роль на этом call path |
|---:|---|---|
| 1 | target-associated component `[target+0x280]` | общий defensive factor |
| 5 | source-owned action component / текущий spell-processing slot | общий active-spell damage factor |
| 6 | source-owned action component | critical-check threshold factor |
| 7 | source-owned action component | critical-only damage factor |
| 8 | target-associated component `[target+0x280]` | critical-only defensive factor |

Это карта конкретного прямого hit path, а не универсальное утверждение обо всех callers `0x0043A82B`. Для каждого нового Type ID необходимо отдельно устанавливать context и fallback.

### HP updates и hit-result processing

Не все Support effects изменяют основной damage formula. В частности, Type ID 11 инициирует отдельное source-side HP update после расчёта damage; Type ID 12 выполняет отражённое применение signed damage delta внутри hit-result consumer. Поэтому `receiver+0x31C` нельзя считать универсальным множителем всех HP changes.

## Исследованные группы

- [Damage modifiers в расчёте заклинания](spell-damage-modifiers.md): Type IDs 1 и 5.
- [Critical-hit modifiers и запрет регистрации Critical A](critical-hit-modifiers.md): Type IDs 6, 7, 8 и 10.
- [Hit response: transfer-to-heal и Reflect](hit-response.md): Type IDs 11 и 12.
- [Movement/jump resource branch](movement-jump-support.md): Support Type ID 13 и его связь с Active Type ID 9.
- [Support gates для Active state transitions](state-transition-gates.md): Support Type IDs 14–19.

- [Сводная карта Behaviour index → Type ID → consumer](../../exe-analysis/spell-behaviour-tables.md), §9. Она разграничивает индексы Attack table, internal Type IDs и Support Type IDs; связь с FBS03 Spell rows помечена отдельно как незакрытая.

## Источники

- [Полная таблица Support Behaviour](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая архитектура effects и hit-result path](../README.md).
- [Подробный журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.43–14.53.
- [Knowledge register](../../knowledge-register.md).

Статические выводы относятся к оригинальному `zanthp.exe` SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`. Они не подтверждают runtime activation, counter replenishment или row-to-index mapping конкретных заклинаний.