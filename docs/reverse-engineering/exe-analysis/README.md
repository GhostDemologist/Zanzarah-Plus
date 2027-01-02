# Анализ исполняемого файла

Здесь хранятся исследования оригинального EXE и сопоставление конкретных образцов. Для модифицированных EXE допускается фиксировать идентичность образца, факт отличий и результаты проверки неизменности исходного кода. Полная реализация конкретного патча описывается в документации соответствующей модификации.

## Документы

- [Индекс адресов, значений и функций оригинального EXE](address-value-index.md) — навигационный указатель VA/RVA/FO, подтверждённых констант и функций с привязкой к SHA-256; не заменяет профильные отчёты.
- [Инвентаризация исследованных EXE](current-executable-inventory.md) — сводка бинарных различий и устойчивых выводов по отдельным кандидатам; для BookFix содержит краткую запись-указатель (§5.3); профиль модификации находится в `docs/modifications/other/book-fix-zbook.md`; для исторического resolution candidate — §5.5.
- [Идентификация исследуемых EXE](executable-samples.md) — SHA-256 и назначение полученных образцов.
- [Строковые таблицы скриптовых команд](script-command-name-table.md) — ASCII-имена команд, первичные code references и сопоставление с zzdocs/zzio; полная opcode-диспетчеризация ещё не восстановлена.
- [Преобразование FBS Spell.Mana и Spell.Damage](spell-data-mapping.md) — подтверждённые функции чтения столбцов 7/12 и таблицы значений в оригинальном EXE.
- [Таблицы Attack/Critical Hit Behaviour и Support Behaviour](spell-behaviour-tables.md) — адреса runtime-таблиц оригинального EXE, layout записей, все индексы, Type ID, constructor parameters и embedded strings.
- [Формула урона и эффекты заклинаний](spell-damage-formula.md) — восстановленная по оригинальному EXE формула SpellF/FinalF/Damage, Support Behaviour и сводка механики Attack/Critical Hit Behaviour (временный Critical A multiplier, регистрация, HP/queue gates и ограничения путей применения; §§8–20). Подробная хронология Critical A находится в отдельном исследовательском журнале.
- [Журнал дополнительного множителя активного заклинания](../../../logs/exe-analysis/active-spell-damage-multiplier-investigation.md) — история отдельного Support Behaviour исследования, включая итоговое разграничение с Attack/Critical Hit Behaviour; не использовать раннюю гипотезу Type ID 11 как актуальный вывод.
- [Сравнение оригинала и itemfx candidate](original-vs-itemfx-candidate.md) — PE-структура и бинарные диапазоны, отличающиеся между двумя образцами.
- [Указатель на исторический ItemFX candidate](itemfx-section-analysis.md) — навигация к раздельной документации. Оригинальный диспетчер описан в `modify-wizform/Main.md`; функциональные изменения оформлены как [FIX_ITEM_EXP_LIMIT](../../modifications/items/fix-item-exp-limit/README.md) (ID 1/8) и [ADD_ITEM_EXP_EFFECT](../../modifications/items/add-item-exp-effect/README.md) (ID 3).
- [ItemFix + Enemy XP prototype](itemfx-enemyxp-prototype-analysis.md) — сопоставление нового образца с известной реализацией ItemFix и отдельное описание гипотезы о формуле расчёта опыта после боя.
- [Анализ resurrection_candidate](resurrection-candidate-analysis.md) — предварительный поиск и выполнение ID 16, защита от повторного вызова и HP-проверки для выбранных ID.
- [Сопоставление трёх EXE-кандидатов](candidate-cross-comparison.md) — историческое сопоставление трёх ранее зарегистрированных кандидатов; его база и рамки требуют отдельной ревизии перед использованием для новых образцов.
- [Инвентаризация EXE, §5.5](current-executable-inventory.md#55-исторический-fixed-resolution-patch-в-itemfx-candidate) — краткая сводка исторического fixed-resolution candidate; прежний отдельный отчёт архивирован.
- [SMALL_ENEMY_ICONS: механизм адресации иконок](small-enemy-icons-analysis.md) — техническое описание оригинального draw path, 12-колоночной UV-адресации, связи D4+0x06 с FBS01 CardId.EntityId и оставшихся вопросов по пятислотовому пути.
- [Журнал исследования SMALL_ENEMY_ICONS](../../../logs/exe-analysis/small-enemy-icons-investigation-log.md) — хронология трассировки оригинального EXE, включая структуру пяти объектов, исправления прежних интерпретаций и открытый upstream data flow. Это журнал, а не спецификация патча.
- [Журнал исследования Soul Thief / Attack Behaviour Type ID 13](../../../logs/exe-analysis/soul-thief-type13-investigation-log.md) — хронология анализа критического эффекта, hit path и разграничения Attack/Support Behaviour; промежуточные результаты и открытые вопросы. Это журнал, а не спецификация патча.

## Кандидаты с отдельной спецификацией модификации

- `zanthp.1366x768_help_tables.exe` — кандидат HELP_TABLES_FIX с пятью дополнительными таблицами справки. Функциональное назначение и статус: [README](../../modifications/other/help-tables-fix/README.md); анализ добавленного кода: [Research](../../modifications/other/help-tables-fix/Research.md); точные бинарные замены: [Patch](../../modifications/other/help-tables-fix/Patch.md). Оригинальный механизм описан в [инвентаризации EXE, §5.2](current-executable-inventory.md#52-help-tables).

BookFix/ZBook как модификация описана в [профильном документе](../../modifications/other/book-fix-zbook.md); оригинальная Fairy Book исследуется отдельно в [game-mechanics/fairy-book.md](../game-mechanics/fairy-book.md). [Журнал ZBook](../../../logs/exe-analysis/bookfix-section-analysis.md) сохраняет хронологию анализа и доказательную цепочку.

## Требования к новым отчётам

Для каждого исследования оригинального EXE фиксировать:
- точные имена файлов и SHA-256;
- тип адресов (file offset, RVA, VA);
- инструмент и метод анализа;
- наблюдаемые байтовые/структурные факты;
- интерпретацию отдельно от наблюдений;
- какие вопросы остаются открытыми.

При сравнении оригинального и модифицированного образов здесь достаточно указать идентичность образцов, затронутые диапазоны на уровне сводки и ссылку на профиль модификации. Исходные/новые байты, hooks, code caves, вставленный код, точные дизассемблирования и условия переноса относятся к техническому профилю соответствующей модификации.

Не считать обнаруженный изменённый участок доказательством назначения изменения без анализа кода и проверки поведения.
