# Анализ исполняемого файла

Здесь хранятся исследования оригинального EXE и сопоставление конкретных образцов.

## Документы

- [Индекс адресов, значений и функций оригинального EXE](address-value-index.md) — навигационный указатель VA/RVA/FO, подтверждённых констант и функций с привязкой к SHA-256; не заменяет профильные отчёты.
- [Инвентаризация исследованных EXE](current-executable-inventory.md) — сводка бинарных различий и устойчивых выводов по отдельным кандидатам; для BookFix содержит краткую запись-указатель (§5.3); профиль модификации находится в `docs/modifications/other/book-fix-zbook.md`; для исторического resolution candidate — §5.5.
- [Идентификация исследуемых EXE](executable-samples.md) — SHA-256 и назначение полученных образцов.
- [Строковые таблицы скриптовых команд](script-command-name-table.md) — ASCII-имена команд, первичные code references и сопоставление с zzdocs/zzio; полная opcode-диспетчеризация ещё не восстановлена.
- [Преобразование FBS Spell.Mana и Spell.Damage](spell-data-mapping.md) — подтверждённые функции чтения столбцов 7/12 и таблицы значений в оригинальном EXE.
- [Таблицы Attack/Critical Hit Behaviour и Support Behaviour](spell-behaviour-tables.md) — адреса runtime-таблиц оригинального EXE, layout записей, все индексы, Type ID, constructor parameters и embedded strings.
- [Формула урона и эффекты заклинаний](spell-damage-formula.md) — восстановленная по оригинальному EXE формула SpellF/FinalF/Damage, Support Behaviour и сводка механики Attack/Critical Hit Behaviour (временный Critical A multiplier, регистрация, HP/queue gates и ограничения путей применения; §§8–20). Подробная хронология Critical A находится в отдельном исследовательском журнале.
- [Журнал дополнительного множителя активного заклинания](../../../logs/exe-analysis/active-spell-damage-multiplier-investigation.md) — история отдельного Support Behaviour исследования, включая итоговое разграничение с Attack/Critical Hit Behaviour; не использовать раннюю гипотезу Type ID 11 как актуальный вывод.
- [Анализ небольших исправлений в clear candidate](clear-candidate-analysis.md) — полная карта четырёх малых модулей в `clear.exe`: сворачивание, значение Spell Damage 3, XP60 и номер заклинания для технических стихий.
- [Сравнение оригинала и itemfx candidate](original-vs-itemfx-candidate.md) — PE-структура и бинарные диапазоны, отличающиеся между двумя образцами.
- [Анализ секции .itemfx и исходного диспетчера modifyWizform](itemfx-section-analysis.md) — исходный диспетчер `modifyWizform` ID 0–18, используемые поля объекта и дизассемблирование трёх участков кода конкретного itemfx candidate.
- [ItemFix + Enemy XP prototype](itemfx-enemyxp-prototype-analysis.md) — сопоставление нового образца с известной реализацией ItemFix и отдельное описание гипотезы о формуле расчёта опыта после боя.
- [Анализ resurrection_candidate](resurrection-candidate-analysis.md) — предварительный поиск и выполнение ID 16, защита от повторного вызова и HP-проверки для выбранных ID.
- [Анализ xp60_fix_candidate](xp60-fix-candidate-analysis.md) — двухчастный патч: при EXP ≥ 15000 возвращает уровень 60, иначе продолжает оригинальную функцию.
- [Сопоставление трёх EXE-кандидатов](candidate-cross-comparison.md) — историческое сопоставление трёх ранее зарегистрированных кандидатов; его база и рамки требуют отдельной ревизии перед использованием для новых образцов.
- [Инвентаризация EXE, §5.5](current-executable-inventory.md#55-исторический-fixed-resolution-patch-в-itemfx-candidate) — краткая сводка исторического fixed-resolution candidate; прежний отдельный отчёт архивирован.
- [SMALL_ENEMY_ICONS: механизм адресации иконок](small-enemy-icons-analysis.md) — техническое описание оригинального draw path, 12-колоночной UV-адресации, связи D4+0x06 с FBS01 CardId.EntityId и оставшихся вопросов по пятислотовому пути.
- [Журнал исследования SMALL_ENEMY_ICONS](../../../logs/exe-analysis/small-enemy-icons-investigation-log.md) — хронология трассировки оригинального EXE, включая структуру пяти объектов, исправления прежних интерпретаций и открытый upstream data flow. Это журнал, а не спецификация патча.
- [Журнал исследования Soul Thief / Attack Behaviour Type ID 13](../../../logs/exe-analysis/soul-thief-type13-investigation-log.md) — хронология анализа критического эффекта, hit path и разграничения Attack/Support Behaviour; промежуточные результаты и открытые вопросы. Это журнал, а не спецификация патча.

## Образцы без отдельного профильного отчёта

- `zanthp.1366x768_help_tables.exe` — кандидат с пятью дополнительными таблицами справки; основной механизм статически восстановлен в [инвентаризации EXE, §5.2](current-executable-inventory.md#52-help-tables). Отдельная runtime-проверка всех сценариев не проводилась.

BookFix/ZBook как модификация описана в [профильном документе](../../modifications/other/book-fix-zbook.md); оригинальная Fairy Book исследуется отдельно в [game-mechanics/fairy-book.md](../game-mechanics/fairy-book.md). [Журнал ZBook](../../../logs/exe-analysis/bookfix-section-analysis.md) сохраняет хронологию анализа и доказательную цепочку.

## Требования к новым отчётам

Для каждого анализа фиксировать:
- точные имена файлов и SHA-256;
- исходную последовательность байтов, контекст и точную замену/вставку как основной способ идентификации патча; абсолютные адреса указывать дополнительно, поскольку вставка кода и изменение PE layout могут сдвигать их;
- тип адресов (file offset, RVA, VA);
- инструмент и метод анализа;
- наблюдаемые байтовые/структурные факты;
- интерпретацию отдельно от наблюдений;
- какие вопросы остаются открытыми.

Не считать обнаруженный изменённый участок доказательством назначения патча без анализа кода и проверки поведения.
