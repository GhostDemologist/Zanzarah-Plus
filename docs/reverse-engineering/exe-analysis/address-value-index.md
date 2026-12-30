# Индекс адресов и точек входа EXE-исследований

> Это навигационный индекс: он помогает найти адрес или техническую тему и перейти к основному отчёту. Дизассемблирование, подробные таблицы, аргументация и ограничения хранятся только в профильных документах. Индекс не является вторым техническим отчётом.

**Основной оригинальный образец:** `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`. Для адресов модифицированных кандидатов см. [идентификацию образцов](executable-samples.md) и соответствующий отчёт.

## Адреса оригинального EXE

| Тема | VA / адрес | Краткая роль | Основной документ |
|---|---:|---|---|
| FBS Spell.Mana getter | `0x004947F9` | Чтение column 7 | [Spell data mapping](spell-data-mapping.md) |
| FBS Spell.Damage getter | `0x00494877` | Чтение column 12 | [Spell data mapping](spell-data-mapping.md) |
| Mana mapping | `0x0044B3CF` | Преобразование индекса Mana в игровое значение | [Spell data mapping](spell-data-mapping.md) |
| Damage mapping | `0x0044B4D6` | Преобразование индекса Damage в BaseDamage | [Spell data mapping](spell-data-mapping.md) |
| Основной расчёт урона | `0x004497C5` | Арифметика SpellF / FinalF / Damage | [Spell damage formula](spell-damage-formula.md) |
| Вызов расчёта урона | `0x0043A505` | Боевой call site основной функции | [Spell damage formula](spell-damage-formula.md) |
| ClassF lookup | `0x00449B0E` | Чтение матрицы эффективности 14×14 | [Spell damage formula](spell-damage-formula.md) |
| ClassF matrix | `0x005A654C` | Начало таблицы float32 14×14 | [Spell damage formula](spell-damage-formula.md) |
| Support Behavior lookup | `0x004946F7` | Получение записи по Behavior index | [Spell damage formula](spell-damage-formula.md) |
| Critical Behavior lookup | `0x004946C4` | Получение Critical Hit Behavior | [Spell damage formula](spell-damage-formula.md) |
| Anti-piracy branch | `0x00449A65` | Ветвление с множителями ×10 / ×0.1 | [Spell damage formula](spell-damage-formula.md) |
| Original modifyWizform dispatcher | `0x00473503` | Таблица обработчиков эффектов предметов | [Item effects technical analysis](itemfx-section-analysis.md) |
| SMALL_ENEMY_ICONS constructor | `0x004B4C50` | Инициализация пятислотовой структуры | [Investigation journal](../../../logs/exe-analysis/small-enemy-icons-investigation-log.md) |
| SMALL_ENEMY_ICONS five-entry loop | `0x004CFBE0` | Создание пяти D4-объектов | [Investigation journal](../../../logs/exe-analysis/small-enemy-icons-investigation-log.md) |
| SMALL_ENEMY_ICONS atlas draw | `0x004CBE39–0x004CBEF1` | Чтение D4+0x06 и расчёт UV | [Investigation journal](../../../logs/exe-analysis/small-enemy-icons-investigation-log.md) |

## Адреса модифицированных кандидатов

| Кандидат / тема | Адреса или FO | Основной документ |
|---|---|---|
| ItemFix: обработчики ID 1, 3, 8 | VA `0x00682000`, `0x006820B0`, `0x006820E0`; таблица FO `0x736EB`, `0x736F3`, `0x73707` | [ItemFix section analysis](itemfx-section-analysis.md) |
| Resurrection candidate | VA `0x00682000`, `0x00682081`, `0x006820C1`, `0x00682106`; callsite FO `0x7307C` | [Resurrection candidate](resurrection-candidate-analysis.md) |
| XP60 candidate | FO `0x92BA4`, `0x19435` | [XP60 candidate](xp60-fix-candidate-analysis.md) |
| Clear candidate | FO `0x3489`, `0x4B527`, `0x92BA4`, `0x19435`, `0x92CD2` | [Clear candidate](clear-candidate-analysis.md) |
| Fixed-resolution patch in ItemFix candidate | Несколько изменённых участков; см. таблицы отчёта | [Resolution patch](resolution-patch-in-itemfx-candidate.md) |
| Help Tables candidate | FO `0x47C31`, `0x47D6C`, `0x47E26`, `0x47E88` | [Current executable inventory, §5.2](current-executable-inventory.md#52-help-tables) |
| Book Fix candidate | Подробности в отдельном журнале | [BookFix section journal](../../../logs/exe-analysis/bookfix-section-analysis.md) |

## Строки скриптовых команд

Code references к строкам `modifyWizform`, `setGlobal` и `beginIf_globalHasValue` собраны в [отчёте о строковых таблицах команд](script-command-name-table.md). Наличие строки или xref не доказывает opcode-to-handler mapping.

## Правила

- Всегда различать VA, RVA и file offset (FO).
- Не вычислять FO из VA без проверки PE mapping конкретного образца.
- Не переносить адреса candidate в оригинальный EXE или другой candidate без повторной проверки.
- Не дублировать здесь машинные доказательства: добавлять только краткую точку поиска и ссылку на основной отчёт.
