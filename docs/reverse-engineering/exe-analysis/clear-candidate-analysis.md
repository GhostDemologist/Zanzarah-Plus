# Clear candidate — материалы перенесены

Этот файл больше не является действующим техническим отчётом reverse engineering. Сведения о конкретных модификациях перенесены в профильную документацию:

- [Сводный профиль Clear EXE candidate](../../modifications/candidates/clear-exe-profile.md) — идентификация образцов, состав модулей и сравнение с базой.
- [FIX_MINIMIZE_CRASH](../../modifications/other/fix-minimize-crash.md) — назначение и точный семибайтовый патч.
- [FIX_SPELL_DAMAGE3](../../modifications/spells/fix-spell-damage3.md) — изменение BaseDamage 70 → 80.
- [FIX_FAIRY_LEVEL_60](../../modifications/progression/fix-fairy-level-60.md) и [технический профиль реализации](../../modifications/progression/fix-fairy-level-60-implementation.md) — функциональная спецификация и двухчастный патч.
- [MOD_SPECIAL_ELEMENT_SPELL](../../modifications/spells/mod-special-element-spell.md) — назначение Spell ID 0x90 техническим стихиям.

Исходное преобразование FBS Spell.Damage в оригинальном EXE описано в [spell-data-mapping.md](spell-data-mapping.md). Исходная функция EXP → уровень и её контексты вызова описаны в [level-xp-and-fairy-roster.md](../game-mechanics/level-xp-and-fairy-roster.md).

Технические сведения не удалены: они распределены по документам, соответствующим предмету описания. Этот файл сохранён как указатель для старых ссылок; новые материалы сюда не добавлять.
