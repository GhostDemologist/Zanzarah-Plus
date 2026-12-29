# zzdocs — Internal: справочник игровых механизмов

> **Происхождение:** внешний референс, не подтверждённое описание оригинального EXE.  
> **Источник:** [Zanzarah Knowledge Base — Internal](https://helco.github.io/zzdocs/).  
> **Дата обращения:** 2026-12-29.  
> **Статус:** локальный тематический конспект раздела Internal. Утверждения zzdocs и гипотезы автора не приравниваются к независимо установленным фактам об оригинальной игре.

Документация описывает исследовательские выводы проекта zzio/zzdocs. Ниже сохранены полезные для Zanzarah Recompile сведения и ссылки на исходные страницы. Формулировки «zzdocs сообщает» намеренно отделены от выводов о реализации в конкретном оригинальном EXE.

## Состав раздела

| Тема | Страница | Содержание / потенциальная польза |
|---|---|---|
| AmbientSounds | [AmbientSoundMgr](https://helco.github.io/zzdocs/internal/AmbientSoundMgr/) | Менеджер фоновых 3D-звуков, интервалы обновления, случайное размещение и коллекции |
| Animals | [Animals](https://helco.github.io/zzdocs/internal/Animals/) | Типы животных, actor-файлы, дистанции активации, поведение и AI |
| Model behaviors | [Behaviors](https://helco.github.io/zzdocs/internal/Behaviors/) | Специальные поведения моделей, замки дверей и подбираемые предметы |
| CardId | [CardId](https://helco.github.io/zzdocs/internal/CardId/) | Разбиение идентификатора карт на поля |
| Element classes | [Classes](https://helco.github.io/zzdocs/internal/Classes/) | Числовые ID стихий/классов |
| Global variables | [GlobalVars](https://helco.github.io/zzdocs/internal/GlobalVars/) | Скриптовые глобальные переменные и их представление в сохранении |
| RenderOrder | [RenderOrder](https://helco.github.io/zzdocs/internal/RenderOrder/) | Группы объектов и настройки render state для порядка отрисовки |
| RenderStates | [RenderStates](https://helco.github.io/zzdocs/internal/RenderStates/) | Набор состояний рендеринга и их свойства |
| Script language | [Scripts](https://helco.github.io/zzdocs/internal/Scripts/) | Формат скриптов, control flow, реализации, стандартные скрипты и команды |
| Spell Damage | [Spell Damage](https://helco.github.io/zzdocs/internal/Spell%20Damage/) | Формула урона заклинаний и anti-pirate механизм |
| Trigger behaviors | [Triggers](https://helco.github.io/zzdocs/internal/Triggers/) | Типы триггеров сцен и значения аргументов |
| ZZVersion | [ZZVersion](https://helco.github.io/zzdocs/internal/ZZVersion/) | Структура версии в EXE, сценах и сохранениях |
| Random Fairy Selection | [randomFairySelection](https://helco.github.io/zzdocs/internal/randomFairySelection/) | Группы фей, уровни, выбор заклинаний и диапазоны уровней |

## Сводка содержимого

### AmbientSounds

zzdocs описывает AmbientSound Manager как систему воспроизведения 3D-звуков около игрока. Указано 17 жёстко заданных коллекций, выбираемых секцией AmbientSound сцены. Менеджер обновляется раз в 100 мс; свободный emitter может получить новый звук по случайной проверке шанса коллекции. Позиция выбирается в кубе со стороной 20 игровых единиц вокруг игрока, на целочисленных координатах.

**Ограничение:** таблица коллекций на странице заполнена не полностью; конкретные вероятности и состав звуков требуют проверки.

### Animals

Страница выделяет три типовых компонента животного: AnimalBase (ссылка для AnimalManager), AnimalController (актор, анимации и положение) и AnimalBaseAI (поведение). Животные имеют actor description file и дистанцию активации; за её пределами обновление не выполняется. Приведены типы животных, имена actor-файлов, activation distance и отдельные описания Butterfly, Dragonfly, Bird, Frog, BlueBird, Firefly, Bug, CollectionFairy, Rabbit, Chicken и Black pixie.

Это каталог для исследования триггеров животных, акторных ресурсов и логики обновления мира. В самой странице есть незавершённые места (например, TODO у WaypointAI), а некоторые имена прямо помечены автором как предположительные.

### Model behaviors

Страница описывает специальные поведения моделей. Для группы дверных поведений приведена таблица соответствия поведений и CardId ключей; условие открытия описано как нахождение рядом с дверью (менее 3.0 единиц) при наличии требуемого предмета в инвентаре. Для Collectable отмечено, что выдаваемый item ID зависит от имени модели вида itm###.dff; три специальные модели itmxxx/itmyyy/itmzzz имеют отдельную логику выдачи случайных предметов.

Названия предметов в таблице zzdocs сами помечает как потенциально неточные.

### CardId

zzdocs предлагает интерпретацию CardId как 32-битного значения с тремя полями:
- bits 0–7: неизвестное поле, предположительно проверочное; в описанных случаях установлено 0xFF;
- bits 8–15: тип: 0 — Item, 1 — Spell, 2 — Fairy;
- bits 16–31: ID сущности.

Это внешняя гипотеза о структуре. Её нужно сверять с типом CardId в zzio и оригинальными ресурсами/EXE, прежде чем использовать как доказанный формат.

### Element classes

На странице приведено соответствие числовых значений и имён: 0 None, 1 Nature, 2 Air, 3 Water, 4 Light, 5 Energy, 6 Mental, 7 Stone, 8 Ice, 9 Fire, 10 Dark, 11 Chaos, 12 Metal, 13 Neutral. Отдельно отмечено, что 0 и 13 используются в требованиях заклинаний с особым смыслом для допустимости любого/никакого класса в соответствующем слоте.

### Global variables

zzdocs сообщает о двух скриптовых командах, работающих с глобальными переменными: setGlobal и beginIf_global. По утверждению страницы, в базе скриптов эти команды не встречаются. В EXE они реализованы; описано 49 переменных, сохраняемых в конце каждого save-файла. Значения, по наблюдениям автора, остаются нулевыми, а счётчик изменений каждой переменной инициализируется случайным значением в диапазоне от 0 до 2^16.

Это полезно для анализа сохранений: в zzio/Savegame.cs также присутствует массив GlobalVar длиной 49. Совпадение структуры является точкой сопоставления, но не заменяет проверку оригинальных save-файлов.

### RenderOrder и RenderStates

RenderOrder содержит таблицы сочетаний render state для групп объектов (например, static backdrop, world, footprints, actor parts, FOModel). RenderStates описывает набор из 70 состояний. Согласно странице, свойства состояния могут быть не заданы; в таком случае текущее значение не меняется. На отдельных этапах рендеринга применяется default state, задающий полный набор свойств. Автор отмечает повторяющиеся состояния и предполагает, что исходные семантические имена могли быть утрачены при компиляции.

Эти таблицы — ориентир для исследований графики и рендеринга. Названия групп не являются подтверждёнными именами функций оригинального EXE.

### Script language

Подробный разбор синтаксиса и контекстов исполнения находится в [script-language.md](script-language.md), а полная таблица opcode и семантика отдельных команд — в [script-command-catalog.md](script-command-catalog.md). Оригинальные строки имён команд найдены в EXE и зарегистрированы в [script-command-name-table.md](../docs/reverse-engineering/exe-analysis/script-command-name-table.md). Это позволяет переходить от описания команды к конкретным бинарным поисковым ориентирам.

### Spell Damage

Подробная запись формулы, переменных, anti-piracy механизма, связи с FBS Damage/Behavior и поисковых ориентиров находится в [spell-damage.md](spell-damage.md). Арифметическая структура формулы, основные коэффициенты, BaseDmg mapping и ветвление anti-piracy scaling подтверждены статическим анализом оригинального EXE (`zanthp.exe`, SHA-256 указан в профильном отчёте). Открыты семантические назначения нескольких Behavior Type IDs, смысл global flag и точная структурная семантика поля `[object+0x2DC]`; соответствие ветвей типам участников боя отдельно зафиксировано как пользовательское сопоставление. Страница zzdocs по-прежнему помечена автором «To be extended/simplified» и остаётся внешним описанием, а не доказательством реализации.

### Trigger behaviors

Подробная структура бинарной записи Trigger, enum TriggerType из zzio, параметры Doorway/NpcAttackPosition/Waypoints/Animal/Platform/CreatePlatforms/CreateItems и поисковые задачи для EXE собраны в [trigger-behaviors.md](trigger-behaviors.md).

### ZZVersion

zzdocs описывает общую структуру версии, используемую внутри EXE, в сценах и save-файлах. Поля: zstring автора; 32-битные enum страны и типа сборки; неизвестное 32-битное поле; номер сборки; zstring даты; zstring времени; год; ещё одно неизвестное 32-битное поле. На странице приведены enum-значения стран и типов сборки.

В zzio эта структура реализована типом ZZVersion в zzio/ZZVersion.cs. Сверка конкретных значений и порядка полей с оригинальными ресурсами остаётся отдельной задачей.

### Random Fairy Selection

Полная таблица 34 AttackGroups, DeckGroups из zzio, формула LevelRange, spell rank/cost и алгоритм выбора заклинаний приведены в [random-fairy-selection.md](random-fairy-selection.md). Там отдельно зафиксированы расхождения: текст zzdocs говорит о 33 группах, таблица и zzio дают индексы 0–33; для Group 23 zzdocs и zzio расходятся по LevelRange.

## Степень локального переноса и готовность к анализу

Эта таблица показывает не полноту самой документации zzdocs, а состояние переноса сведений в проектные материалы и их пригодность как поисковой основы для дальнейшего исследования.

| Тема Internal | Локальный материал | Что уже перенесено | Что остаётся открытым |
|---|---|---|---|
| AmbientSounds | Этот раздел | Основной цикл менеджера, частота обновления и приблизительная область размещения emitter | Неполная таблица коллекций, состав звуков и вероятности; соответствие оригинальному EXE не проверено |
| Animals | Этот раздел | Компоненты AnimalBase / AnimalController / AnimalBaseAI, типы животных и общая модель активации | TODO и предположительные имена zzdocs; оригинальные actor resources и runtime-пути не проверены |
| Model behaviors | Этот раздел | Дверные и collectable-поведения, CardId-зависимости и модельные имена | Таблица предметов содержит предположения автора; оригинальные model resources и dispatch не проверены |
| CardId | Этот раздел; [FBS schema](fbs-schema.md) | Внешняя 32-битная интерпретация и связь с FBS | Назначение младшего байта и правила валидации оригинала не установлены |
| Element classes | Этот раздел; [FBS schema](fbs-schema.md) | Числовое соответствие 14 классов и их внешние описания | Семантика специальных значений 0/13 и использование в оригинальном EXE проверены не полностью |
| Global variables | Этот раздел; [FBS format](fbs-format.md) | Описание 49 переменных по zzdocs и соответствующее поле-массив в модели zzio | Оригинальные save-файлы и runtime-пути чтения/записи не исследованы; наличие строк команд не доказывает их рабочее исполнение |
| RenderOrder / RenderStates | Этот раздел | Общая модель групп рендеринга и набора состояний | Таблицы и enum пока остаются внешним ориентиром; оригинальный renderer dispatch не восстановлен |
| Script language | [Script language](script-language.md), [command catalog](script-command-catalog.md), [EXE string references](../docs/reverse-engineering/exe-analysis/script-command-name-table.md) | Синтаксис, контексты zzio/zzdocs, opcode catalog и оригинальные code references строковых имён | Чтение NPC script cells из FBS05, parser коротких opcode и dispatcher оригинального EXE ещё не восстановлены |
| Spell Damage | [Spell Damage](spell-damage.md), [original EXE formula](../docs/reverse-engineering/exe-analysis/spell-damage-formula.md), [data mapping](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md) | Арифметическая формула, BaseDmg/Mana mappings и anti-piracy branch подтверждены оригинальным EXE | Семантика части Behavior Type IDs, источник global flag и структурная семантика actor field остаются открытыми |
| Trigger behaviors | [Trigger behaviors](trigger-behaviors.md) | Структура Trigger и enum из zzio, параметры по zzdocs, поисковые ограничения | Числовая диспетчеризация TriggerType в оригинальном EXE и чтение SCN требуют отдельного анализа |
| ZZVersion | Этот раздел | Внешнее описание полей и ссылка на реализацию zzio | Порядок/значения полей на реальных EXE, SCN и save-файлах оригинала не проверены |
| Random Fairy Selection | [Random Fairy Selection](random-fairy-selection.md) | Все 34 AttackGroups, DeckGroups и описанный внешний алгоритм выбора | Состав групп, формула и выбор заклинаний в оригинальном EXE/ресурсах пока не подтверждены |

### Приоритет дальнейшего переноса

1. **Уже достаточно подробно для поисковой работы:** Script language, Spell Damage, Trigger behaviors, Random Fairy Selection и FBS schema. Это не означает одинаковую степень подтверждения: Spell Damage имеет независимые результаты анализа оригинального EXE, тогда как остальные темы в значительной части остаются внешними референсами.
2. **Требуют отдельной проверки на реальных данных:** CardId, Global variables, Fairy/Spell/NPC FBS mappings и ZZVersion. Для Global variables особенно важны оригинальные save-файлы.
3. **Пока достаточно краткого индекса:** AmbientSounds, Animals, Model behaviors, RenderOrder и RenderStates. Не расширять эти разделы механическим пересказом zzdocs до появления конкретной исследовательской задачи или соответствующих ресурсов.

## Связанные разделы zzdocs вне Internal

- [Script commands](https://helco.github.io/zzdocs/) — в частности modifyWizform, wizform, spell, fight и команды выдачи/удаления карт.
- [Resources](https://helco.github.io/zzdocs/) — форматы FBS, RWBS, SCN, AED, BSP, DAT, DFF, SKA и CFG.
- [FBS — Basic information](https://helco.github.io/zzdocs/resources/FBS/) — структурное описание таблиц FBS; локальная сводка находится в [fbs-format.md](fbs-format.md).

## Правило применения

Этот документ — карта внешнего знания, а не источник подтверждения оригинального поведения. При дальнейшем исследовании:
1. ссылаться на конкретную страницу и подраздел;
2. фиксировать точные утверждения и неопределённости автора;
3. искать соответствующий код в zzio на зафиксированном commit;
4. независимо проверять гипотезу по оригинальному EXE, ресурсам или воспроизводимому игровому тесту;
5. только после этого переносить подтверждённый результат в docs/reverse-engineering/.
