# zzio — внешний технический референс

Репозиторий: https://github.com/Helco/zzio

zzio — независимый проект реимплементации Zanzarah, а не исходный код оригинального исполняемого файла.

## Для чего использовать

- Сопоставление игровых систем, структур данных, форматов ресурсов, скриптов и алгоритмов.
- Формирование проверяемых гипотез о поведении оригинальной игры.
- Поиск терминологии и возможных связей между ресурсами и игровой логикой.
- Получение конкретной реализации сериализаторов/десериализаторов и тестов для сравнения с оригинальными ресурсами.

## Зафиксированный срез исходников

Первые локальные конспекты подготовлены по commit 16a1aa90e818e8b568727f7480d5835c22b5ad35 (2026-12-29):
- [FBS: формат бинарных таблиц](fbs-format.md) и [схемы модулей](fbs-schema.md) — zzio/db/IndexTable.cs, Table.cs, Row.cs, Cell.cs, Module.cs, FairyRow.cs, SpellRow.cs, ItemRow.cs, NpcRow.cs, TextRow.cs, DialogRow.cs, CardId.cs.
- [Script language](script-language.md) — zzio/script/RawInstruction.cs, zzre/game/systems/BaseScript.cs, NPCScript.Execute.cs, DialogScript.Execute.cs, DialogScript.GetScriptSource.cs.
- [Random Fairy Selection](random-fairy-selection.md) — zzre/game/StdFairyId.cs, StdSpellId.cs, NPCScript.cs.
- [Trigger behaviors](trigger-behaviors.md) — zzio/scn/Trigger.cs и TriggerType.cs.
- [Spell Damage](spell-damage.md) — SpellRow/FairyRow поля и проверка отсутствия найденной формулы в изученном срезе zzio.
- [Savegame: структура сохранения](savegame-format.md) — zzio/Savegame.cs, ZZVersion.cs и InventoryCard.cs.

| CardId / Item-Spell-Fairy mapping | zzio/primitives/CardId.cs; zzio/db/ItemRow.cs; SpellRow.cs; FairyRow.cs | 16a1aa90e818e8b568727f7480d5835c22b5ad35 | CardType Item=0, Spell=1, Fairy=2; raw fields type byte at bits 8..15, entity ID at bits 16..31; row CardId cells 1/2/3 respectively | Original EXE dispatcher 0x00437E7C and constructors 0x00481375/0x0044ADBA/0x00438B66 independently align with type values and row property indices; Book vector 0x0043870E uses Fairy tag0/property3 | Static crosswalk in logs/exe-analysis/bookfix-section-analysis.md; runtime data and all row mappings still require independent original-data verification |

## Ограничения

- Наличие класса, метода или алгоритма в zzio доказывает только то, что так реализовано в zzio.
- Совпадение имён, структур или результатов не доказывает идентичность оригинальному zanthp.exe.
- При переносе сведений в исследование оригинала необходима независимая проверка по EXE, игровым ресурсам или воспроизводимому тесту.
- Тесты zzio подтверждают внутреннюю согласованность соответствующей реализации, но не совместимость с оригиналом сами по себе.
- При обнаружении различий между чтением и записью, документацией и кодом, или между версиями исходников, расхождения нужно документировать отдельно.

## Реестр использованных фрагментов

Подробные тематические разборы содержат точные имена полей, методов и открытые расхождения; таблица ниже служит кратким указателем.

| Вопрос | Файл / класс / метод | Commit | Что непосредственно найдено в zzio | Гипотеза об оригинале | Независимая проверка |
|---|---|---|---|---|---|
| FBS index | zzio/db/IndexTable.cs: Read, Write | 16a1aa90e818e8b568727f7480d5835c22b5ad35 | Чтение/запись массива columnNumbers и columnNames | Может соответствовать индексному FBS | Не проверено на оригинальном файле |
| FBS rows | zzio/db/Table.cs; zzio/db/Row.cs | тот же | Таблица содержит строки, каждая строка — UID и массив Cell | Возможная модель строк FBS | Не проверено на оригинальном файле |
| FBS cells | zzio/db/Cell.cs: ReadNew, Write | тот же | Тип, индекс столбца и типизированные данные; фиксированные размеры проверяются | Возможная модель ячеек FBS | Не проверено на оригинальном файле |
| FBS conversions | zzio_cli/converters/toJSON.cs; toCSV.cs; zzio_dbsqlite/DBSqliteCLI.cs | тот же | Конвертация в JSON/CSV/SQLite и декомпиляция скриптов | Инструменты анализа игровых таблиц | Не проверено round-trip на оригинальных данных |
| Savegame | zzio/Savegame.cs: ReadNew, Write | тот же | Модель и сериализация полей сохранения; обнаружено расхождение ReadNew/Write по secondsPlayed и progress | Возможная модель формата сохранения | Не проверено на оригинальном save-файле |
| Inventory save records | zzio/InventoryCard.cs: ReadNew, Write | тот же | Различные сериализуемые структуры Item/Spell/Fairy | Возможная структура инвентарных записей | Не проверено на оригинальном save-файле |
