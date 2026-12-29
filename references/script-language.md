# Script language — структура, контексты, команды и исполнение

> **Источники:** [zzdocs / Script language](https://helco.github.io/zzdocs/internal/Scripts/), дата обращения 2026-12-29; исходники zzio commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Статус:** внешний технический справочник. Таблицы команд и поведение zzio не доказывают полную идентичность оригинальному EXE.

## Подробный каталог команд

Полная таблица opcode, max args, Stops, отдельные описания команд, семантика modifyWizform/wizform/spell/fight и расхождения между zzdocs и zzio вынесены в [script-command-catalog.md](script-command-catalog.md). Этот документ ниже сохраняет архитектуру исполнения и сопоставление с кодом.

## 1. Где хранятся скрипты

zzdocs указывает шесть мест хранения:

| FBS module | Column | Implementation | Назначение |
|---|---|---:|---|
| fb0x01 Fairy | NPC Trigger | 3 | Активация NPC, обычно управление диалогом |
| fb0x01 Fairy | NPC Init | 1 | Развёртывание NPC, часто setModel |
| fb0x01 Fairy | NPC Update | 1 | Циклическое обновление; детали не установлены |
| fb0x01 Fairy | NPC Victory | 3 | Игрок победил NPC |
| fb0x01 Fairy | NPC Defeat | 3 | Игрок проиграл NPC |
| fb0x04 Item | Item Use | 2 | Использование предмета на фее |

В типизированной модели zzio:
- `NpcRow.TriggerScript` → cells[1];
- `InitScript` → cells[2];
- `UpdateScript` → cells[3];
- `DefeatedScript` → cells[4];
- `VictoriousScript` → cells[5];
- `InternalName` → cells[6];
- `ItemRow.Script` → cells[4].

**Расхождение Script4/Script5:** zzdocs называет cells[4] (Script4) скриптом Victory, а cells[5] (Script5) — Defeat. Но `NpcRow.cs` в zzio называет cells[4] `DefeatedScript`, а cells[5] `VictoriousScript`; `DialogScript.GetScriptSource.cs` использует их именно так: PlayerWon → VictoriousScript (cells[5]), PlayerLost → DefeatedScript (cells[4]). Это прямое расхождение документации и реализации zzio. Для оригинала пока не выбирать одну схему без проверки содержимого NPC FBS и поведения скриптов.

## 2. Формат инструкции

Для NPC-кода, хранящегося в FBS05 (`_fb0x05.fbs`), короткий символ (`;`, `W`, `H` и другие) является opcode непосредственно в тексте инструкции — это уточнение пользователя. После символа следуют аргументы, разделённые точкой. Длинные человекочитаемые имена (`modifyWizform`, `setGlobal` и т. п.) используются в документации/описаниях команд и встречаются как строки в EXE, но пока не установлено, что оригинальный runtime преобразует их в короткие opcode или использует их как второй формат скрипта.

Примеры:
```
W.-1.0.10
;.0.25
say.2627D615.1
choice.0.B2153621
```

В `zzio/script/RawInstruction.cs` парсер:
- удаляет внешние пробелы строки;
- выделяет Command и Arguments;
- поддерживает простые аргументы `.(-?\w+)`;
- поддерживает строковые аргументы в кавычках с escape-последовательностями;
- возвращает массив строковых аргументов; интерпретация как int/UID выполняется обработчиком команды.

Таким образом, для анализа оригинала нужно разделять: (1) короткую инструкцию NPC script в FBS05; (2) длинное имя команды как обозначение её семантики в документации и строках EXE; (3) поведение парсера zzio. Парсер `zzio/RawInstruction.cs` — поведение реимплементации и не доказывает, что оригинал принимает длинные имена как исполняемый синтаксис.

## 2.1. Представление скриптов в FBS05 и связь с TOML

В `research-temp/tables/fb0x05.csv` сохранено представление таблицы NPC, в котором поле `Код` содержит длинные последовательности букв, цифр, точек и других символов. Это не обычный текстовый листинг команд. В рамках проекта эти последовательности рассматриваются как исходное кодовое/сериализованное представление скриптов FBS05, а не как повреждённая кодировка, которую следует исправлять заменой символов.

Важно различать три уровня:

1. **Запись NPC в FBS05** — исходная структура строки таблицы: данные NPC и вложенные данные скриптов.
2. **Поле `Код` в CSV** — текстовое представление содержимого, полученное при подготовке исследовательской таблицы. Оно сохраняет видимые символы и разделители, но само по себе ещё не раскрывает границы всех полей и правила кодирования.
3. **TOML в `research-temp/scripts/`** — разобранное, человекочитаемое представление. В нём скрипты вынесены в именованные поля (`TriggerScript`, `InitScript`, `UpdateScript`, `DefeatedScript`, `VictoriousScript` и др.), а инструкции представлены строками с именами команд и аргументами.

### Подтверждённое сопоставление

В строке CSV №35 с комментарием «Взаимодействие с книгами» в конце поля `Код` присутствует идентификатор `b000`. В каталоге TOML существует `research-temp/scripts/npc/b000.toml`; в нём записан UID `A77B9534`, имя-текстовая ссылка `92F29531` и отдельные поля скриптов. Например, `TriggerScript` содержит последовательность `setCamera`, `say`, `choice`, `waitForUser`, условные блоки `ifNpcModifierHasValue` и вызовы `playVideo`; `InitScript` содержит `setNpcType` и `setModel`, а `UpdateScript` — `lookAtPlayer`.

Это подтверждает практическую связь между записью из CSV и TOML по внутреннему имени NPC. Но одного совпадения имени недостаточно, чтобы утверждать, что каждый участок символической последовательности уже однозначно сопоставлен конкретному TOML-полю.

### Сверка каталога FBS05 с TOML и таблицей скриптов (срез 2026-12-29)

Проведена программная сверка записей `research-temp/tables/fb0x05.csv` с TOML-представлениями. Для сопоставления использовались внутренние идентификаторы в поле `Код`, а не порядковые номера строк.

После добавления трёх ранее отсутствовавших TOML-файлов каталог соответствует всем 211 записям FBS05:

| Расположение | Файлов TOML | Назначение |
|---|---:|---|
| `scripts/npc/` | 187 | Индивидуальные NPC |
| `scripts/shared/` | 13 | Общие/системные скрипты |
| `scripts/triggers/` | 8 | Скрипты триггеров |
| `scripts/` (корень) | 3 | Дополнительно добавленные записи `l000`, `ng3200`, `ng3201` |
| **Всего** | **211** | **211 записей FBS05** |

Три файла, закрывающие ранее отмеченные пробелы:

| Файл | Запись FBS05 | Содержание по таблице скриптов |
|---|---:|---|
| `scripts/ng3200.toml` | 105 | Торговец заклинаний в доме Люциуса |
| `scripts/ng3201.toml` | 153 | Торговец заклинаний в Тиралине |
| `scripts/l000.toml` | 162 | Рычаг дома Квинлина; скрипт проверяет наличие карты/предмета 70 и открывает дверь |

В `research-temp/tables/Таблица скриптов.csv` находится дополнительный справочник с колонками `N`, `Метка`, `ID`, `Тип NPC`, `Локация`, `Подробности`. Он полезен как каталог назначения скриптов: даёт краткое описание, тип сущности и локацию. Это аннотационный слой, а не замена FBS05 и не источник инструкций.

Для трёх новых файлов подтверждается связь их `UID` с колонкой `ID` таблицы скриптов через обратный порядок байтов:
- `ng3200`: TOML `UID = F3306004`, таблица `04 60 30 F3`;
- `ng3201`: TOML `UID = 360FAE04`, таблица `04 AE 0F 36`;
- `l000`: TOML `UID = 44141584`, таблица `84 15 14 44`.

Также подтверждено, что поле `Name` в TOML содержит ссылку на строку FBS02 (`Strings`), записанную как 32-битный идентификатор с обратным порядком байтов относительно представления в CSV:
- `b000`: `92F29531` → `31 95 F2 92` → FBS02, строка 77, `Book`;
- `ng3200` и `ng3201`: `5FFBCC31` → `31 CC FB 5F` → FBS02, строка 824, `Magic Merchant`;
- `l000`: `B18BDDB1` → `B1 DD 8B B1` → FBS02, строка 208, `-` (пустое/условное имя).

Это подтверждает связь поля `Name` с FBS02 на конкретных примерах. Пока не следует автоматически распространять этот вывод на все строки `say`, `talk`, `choice` и другие текстовые операторы: их представление нужно проверять отдельно. В TOML часть диалогового текста уже представлена непосредственно читаемыми строками.

**Важно различать имя NPC и диалоговые реплики.** Ссылка поля `Name` на FBS02 подтверждена отдельно. Внешний zzdocs описывает аргумент `say` как UID строки Dialog из FBS06. Точечная проверка: пример `say.2627D615.1` из раздела 2 разрешается в raw FBS06 UID `2627D615` (текст `Would you like to catch this fairy?`); NPC reference этой строки `B303D124` существует среди UID FBS05. Это подтверждает, что пример UID разрешается в FBS06, но не доказывает, что данный пример взят из реального NPC-скрипта. В TOML встречаются и непосредственно читаемые строки внутри `say`, `talk` и `choice`, поэтому возможны разные формы представления. Для подтверждения фактического использования нужно сверить UID-аргументы извлечённых FBS05/TOML скриптов с `_fb0x06.fbs` и проверить reader оригинала.

Сопоставление 211/211 подтверждает полноту текущего TOML-каталога относительно идентификаторов, извлечённых из FBS05. Оно не доказывает побайтную обратимость TOML и не устанавливает, как именно каждый участок символической последовательности поля `Код` преобразуется в конкретную инструкцию. Для этого нужен отдельный разбор сериализации.

### Связь `setupGambling` с FBS03

В скриптах двух торговцев заклинаниями — `ng3200` и `ng3201` — команды вида `setupGambling.1.1.N` используют в последнем аргументе номера заклинаний из FBS03. Это не произвольные параметры и не номера строк CSV.

Проверка выполнена по текущим TOML и `research-temp/tables/fb0x003_rasshifrovka.csv`: все последние аргументы таких команд находятся среди значений поля `ID` таблицы заклинаний (второй столбец CSV).

| Скрипт | Число команд `setupGambling.1.1.N` | Значения N |
|---|---:|---|
| `ng3200` | 19 | 10, 11, 12, 70, 71, 72, 0, 1, 2, 60, 61, 62, 62, 30, 31, 32, 90, 91, 92 |
| `ng3201` | 16 | 3, 4, 63, 64, 32, 33, 34, 93, 94, 10, 11, 12, 13, 70, 71, 72 |

В `ng3200` значение `62` встречается дважды. Все 35 вхождений из двух скриптов успешно сопоставляются с ID записей FBS03. Это подтверждает связь последнего аргумента с идентификатором заклинания для этих скриптов. Значение и роль первых двух аргументов следует описывать отдельно по спецификации команды; данная сверка сама по себе их не доказывает.

Сопоставление основано на проектных TOML, CSV-выгрузке FBS03 и уточнении пользователя. Оно подтверждает согласованность данных скриптов с таблицей заклинаний, но не является самостоятельным доказательством того, как оригинальный EXE исполняет `setupGambling`.



### Что пока нельзя утверждать

- Нельзя считать точки обычными разделителями аргументов на всём протяжении поля `Код`: в сыром представлении они также участвуют в разделении/кодировании структурных участков.
- Нельзя трактовать каждый видимый символ как отдельный opcode без восстановления правил сериализации.
- Нельзя считать длинные имена команд в TOML буквальным содержимым исходного поля `Код`: TOML — декодированное представление.
- Пока не установлено полное соответствие между участками `Код` и пятью script-полями NPC, а также правила представления строк, UID, чисел, пустых значений и границ скриптов.
- Не установлено, является ли текстовое представление CSV обратимо точным отображением исходных байтов FBS05 или уже включает преобразование при экспорте в XLSX/CSV.

### Рабочая методика дальнейшего исследования

1. Использовать внутреннее имя NPC (например, `b000`) как ключ для поиска соответствующего TOML-файла; не сопоставлять записи только по порядковому номеру строки CSV.
2. Для нескольких NPC с разной сложностью скриптов сопоставить полное поле `Код` с TOML-полями и отметить повторяющиеся разделители/маркеры.
3. Проверять гипотезы на нескольких независимых строках, включая NPC с отсутствующими скриптами, несколькими скриптами и вложенными условными блоками.
4. Отдельно зафиксировать слой сериализации FBS05 и слой языка инструкций. Сначала восстановить границы полей/скриптов, затем — соответствие кодовых элементов инструкциям и аргументам.
5. Сравнивать результаты с `zzio` как с независимой реимплементацией. Конкретный parser `zzio/script/RawInstruction.cs` разбирает уже текстовые инструкции и аргументы; он не доказывает, что именно такой parser декодирует исходное поле `Код` в оригинальной игре.

**Статус:** наличие кодового представления в CSV и связанного человекочитаемого TOML подтверждено на примере `b000`. Полная спецификация сериализации FBS05 не восстановлена. До её восстановления любые описания отдельных символов, точек и маркеров должны иметь статус наблюдения или гипотезы, а не спецификации формата.

Источники в репозитории: `research-temp/tables/fb0x05.csv`, `research-temp/scripts/npc/b000.toml`, `research-temp/README.md`. Общая бинарная модель FBS описана в [fbs-format.md](fbs-format.md); схема NPC и расхождения zzdocs/zzio — в [fbs-schema.md](fbs-schema.md).

## 3. Реализации и контексты

zzdocs предполагает четыре контекстные реализации плюс базовую:
1. NPC Init/Update;
2. Item Use;
3. NPC Trigger/Victory/Defeat;
4. неиспользуемая rhythm minigame (`dance`);
5. общие структурные команды доступны независимо от контекста.

В zzio/zzre соответствующие основные исполнители — `NPCScript` и `DialogScript`, оба наследуют `BaseScript<T>`. В этом commit не найден отдельный исполнитель Item Use, эквивалентный заявленному zzdocs Implementation 2; наличие ItemRow.Script и обработчика в оригинальной игре не следует путать с полнотой поддержки в zzre.

## 4. Структурные команды BaseScript

Источник: `zzre/game/systems/BaseScript.cs`.

| Длинная форма | Opcode в zzio | Аргументы / эффект по коду zzio |
|---|---|---|
| label | `$` | один номер label; индекс цели предварительно строится в ScriptExecution |
| exit | `%` | останавливает скрипт |
| else | `8` | выполняет conditional skip до endIf |
| endIf | `7` | структурный маркер, сам по себе продолжает выполнение |
| setGlobal | `H` | zzio оставляет TODO, пишет ошибку; обработка глобальных переменных не реализована |
| beginIf_global | `I` | zzio оставляет TODO, пишет ошибку; условие глобальной переменной не реализовано |
| goto | `K` | аргумент — label ID |
| gotoRandomLabel | `L` | range, start; случайный label в диапазоне |
| gotoLabelByRandom | `R` | процент и label; комментарий zzio подчёркивает, что вероятность относится к НЕ-переходу |

В `BaseScript.Continue`:
- Continue — перейти к следующей инструкции;
- Pause — увеличить индекс и вернуть управление вызывающему коду;
- Stop — завершить скрипт;
- ConditionalSkip — пропустить ветвь до else/endIf;
- UnknownInstruction — залогировать ошибку, перейти дальше и вернуть управление.

Это поведение реимплементации zzio, полезное для понимания, но не подтверждённое исполнение оригинального EXE. По оценке пользователя, `setGlobal` и `beginIf_globalHasValue` (в таблице zzdocs/zzio условная команда обозначена как `beginIf_global`) в оригинале могут быть нерабочими или представлять собой оставшиеся фрагменты кода; пока это рабочая гипотеза. Наличие строк в EXE и TODO в zzio не подтверждают и не опровергают её.

## 5. Команды NPC Init/Update

Источник: `zzre/game/systems/npc/NPCScript.Execute.cs`; методы логики в `NPCScript.cs`.

| Имя команды | Opcode | Аргументы, которые читает zzio | Наблюдаемое действие zzio |
|---|---|---|---|
| setModel | C | actor name | загружает actor, настраивает collider/animation/movement |
| setCamera | & | trigger index | публикует SetCameraMode |
| wizform | ' | slot, fairy ID, level | добавляет фею NPC в слот с заданным уровнем |
| spell | ( | fairy slot, spell slot, spell ID | назначает заклинание фее NPC |
| changeWaypoint | ) | from waypoint, to waypoint | меняет маршрут, Pause |
| lookAtPlayer | + | duration, rotation mode | поворот к игроку, Pause |
| removeNpc | - | нет | удаляет NPC; в коде помечено как неиспользуемое в оригинале |
| ifTriggerIsActive | = | trigger index | условие; false → ConditionalSkip |
| ifTriggerIsEnabled | d | trigger index | zzio пока не реализовал, возвращает false |
| moveSystem | : | mode, waypoint category | запускает систему движения, Pause |
| movementSpeed | ? | speed | устанавливает speed × 0.1 |
| lockUserInput | < | 0/1 | блокирует/разблокирует ввод; код помечает как неиспользуемое в оригинале |
| playAnimation | A | animation enum, duration | задаёт idle animation; при duration>0 Pause |
| startPrelude | E | нет | запускает диалог-прелюдию, Pause |
| setNpcType | O | NPCType enum | меняет тип NPC |
| deployNpcAtTrigger | P | trigger index, selector | selector 0 — NPC, 1 — игрок; прочие значения в этом исполнителе ничего не делают |
| ifCloseToWaypoint | S | waypoint index | проверяет текущий waypoint |
| ifNpcModifierHasValue | U | value | условие по modifier |
| setNpcModifier | V | scene, trigger, value | задаёт modifier текущей/другой сцены |
| defaultWizform | W | fairy ID, group-or-slot, level | при отрицательном fairy ID выбирает фею из AttackGroups; затем генерирует заклинания |
| defaultDeck | n | deck group, level range; третий параметр не используется | генерирует deck из одной из DeckGroups |
| idle | X | нет | переводит NPC в Idle, Pause |
| ifPlayerIsClose | Y | maxDistSqr | сравнивает квадрат расстояния с переданным значением |
| setCollision | ] | 0/1 | включает/отключает collision |
| createDynamicItems | _ | item ID, count, trigger index | создаёт предметы в позиции trigger/NPC |
| revive | b | нет | в zzio вызывает FillMana |
| lookAtTrigger | c | duration, trigger index | смотрит на trigger |
| playSound | e | ID | zzio выбирает один из трёх Pixie samples по вероятности |
| startActorEffect | g | effect index | в этом commit не реализовано |
| endActorEffect | h | нет | в этом commit не реализовано |

## 6. Команды NPC Trigger/Victory/Defeat (DialogScript)

Источник: `zzre/game/systems/dialog/DialogScript.Execute.cs`.

| Имя | Opcode | Аргументы по обработчику zzio |
|---|---|---|
| say | ! | UID строки диалога, silent flag |
| choice | " | target label, UID текста варианта |
| waitForUser | # | нет; Pause |
| setCamera | & | trigger argument |
| changeWaypoint | ) | from, to; Pause |
| fight | * | stage, canFlee; Stop |
| changeDatabase | , | UID |
| removeNpc | - | нет; Stop |
| catchWizform | . | нет; Pause |
| killPlayer | 0 | нет |
| givePlayerCards | 1 | count, CardType, entity ID |
| tradingItem | 2 | price, UID |
| tradingSpell | 3 | price, UID |
| tradingWizform | 4 | price, UID |
| tradingCurrency | 5 | UID |
| ifPlayerHasCards | 6 | count, CardType, ID; false → ConditionalSkip |
| removePlayerCards | 9 | count, CardType, ID |
| setupGambling | B | count, type, ID |
| ifPlayerHasSpecials | @ | special enum, arg; false → ConditionalSkip |
| ifTriggerIsActive | = | trigger index; false → ConditionalSkip |
| lockUserInput | < | mode |
| modifyTrigger | > | enable flag, ID, trigger index |
| playAnimation | A | animation enum, второй аргумент не используется |
| npcWizFormEscapes | F | нет; Pause |
| talk | J | UID, второй аргумент не используется; Pause |
| chafferWizForms | N | три UID; Pause |
| deployNpcAtTrigger | P | trigger index, затем 0/1 или NPC UID |
| delay | Q | duration; Pause |
| removeWizforms | T | нет |
| ifNpcModifierHasValue | U | value; false → ConditionalSkip |
| setNpcModifier | V | scene, trigger index, value |
| ifPlayerIsClose | Y | maxDistSqr; false → ConditionalSkip |
| ifNumberOfNpcsIs | Z | count, NPC UID; false → ConditionalSkip |
| startEffect | [ | effect type, trigger index |
| setTalkLabels | \ | yes label, no label, TalkMode |
| tradeWizform | ^ | ID |
| createDynamicItems | _ | item ID, count, trigger index |
| playVideo | ` | ID; Pause |
| removeNpcAtTrigger | a | trigger index |
| revive | b | нет; в zzio FillMana для игрока |
| ifTriggerIsEnabled | d | trigger index; zzio handler не реализован |
| playSound | e | ID |
| playInArena | f | arena argument; Pause |
| endActorEffect | h | нет |
| createSceneObjects | i | SceneObjectType |
| removeBehavior | k | ID |
| unlockDoor | l | ID, metal-door flag |
| endGame | m | нет |
| subGame | o | subgame type, size, exit label; Pause |
| modifyEffect | p | три аргумента, но в zzio это no-op |
| playPlayerAnimation | q | animation enum, второй аргумент не используется |
| createDynamicModel | r | три аргумента не используются |
| playAmyVoice | s | строковый аргумент |
| deploySound | t | ID, trigger index |
| givePlayerPresent | u | один аргумент не используется |

Таблица фиксирует обработчик zzio на указанном commit. Она не является доказательством, что каждый opcode/аргумент работает идентично в оригинале.

## 7. Скрипты по умолчанию

zzdocs сообщает о нескольких встроенных скриптах в EXE. В zzio они представлены в `DialogScript.GetScriptSource.cs` как fallback:
- DefaultTriggerScript: `fight.0.0`, `exit`;
- DefaultVictoriousScript: `delay.10`, `npcWizFormEscapes`;
- DefaultCaughtScript: диалог yes/no, удаление сферы, catchWizform или побег;
- DefaultDefeatedScript: killPlayer, exit;
- DefaultFledScript: npcWizFormEscapes.

Внешний источник говорит о четырёх default scripts (включая debug fight), а zzio содержит дополнительные fallback-варианты. Это не следует считать противоречием без точного сопоставления того, что именно считать встроенным script entry.

## 8. Как искать команды и переменные в оригинальном EXE

Нельзя искать C#-имена `CmdDefaultWizform`, `groupOrSlotI` или `LevelRangeId` и ожидать их наличия в оригинальном бинарнике: это имена из реимплементации. Использовать их как смысловые ключи для формирования поисковых гипотез.

Практический подход:
1. Искать длинные имена команд и opcode-символы в строковых таблицах EXE, если они реально присутствуют.
2. Для каждой команды выписать количество аргументов, типы (int/UID/string) и характерные вызовы.
3. Искать dispatch table/switch по однобуквенному opcode и ветви с чтением аргументов.
4. Искать константы/сравнения, которые следуют из семантики: например, group index, fairy ID, level range, slot index.
5. Сопоставлять инструкции из FBS с реальными значениями столбцов и проверять, что ветвь вызывается в игре.
6. Для глобальных переменных zzio BaseScript содержит лишь TODO; это не реализация. zzdocs при этом утверждает, что оригинальный EXE имеет setGlobal и beginIf_global. Их обработчики надо искать в оригинальном EXE независимо.

## 9. Связь с оригинальным EXE

В оригинальном `zanthp.exe` найдены строковые сегменты имён команд в `.data`, включая `modifyWizform`, `beginIf_globalHasValue`, `setGlobal`, `defaultWizForm`, `playInArena`, `wizform`, `spell` и `fight`. Для `setGlobal` и `beginIf_globalHasValue` уже найдены code references: инструкции по RVA/FO `0x8502C` и `0x85056` загружают указатели на соответствующие строки, после чего передают их в strlen-подобную и буферную процедуры. Для `modifyWizform` найдены обращения, в частности RVA/FO `0x1911`, `0xE656` и `0x84E0A`. Точные SHA, offsets, VA, дизассемблированный контекст и ограничения приведены в [отчёте оригинального EXE](../docs/reverse-engineering/exe-analysis/script-command-name-table.md). Это уже подтверждает использование имён кодом, но пока не раскрывает opcode mapping и семантику обработчиков.

## 10. Что пока не доказано

- Полный control-flow оригинального скриптового движка: zzdocs помечает раздел TODO.
- Все контекстные ограничения команд в оригинале.
- Полная реализация Item Use в zzre; отдельный исполнитель в изученном срезе не обнаружен.
- Семантика всех аргументов и точные единицы времени.
- Идентичность обработчиков zzio и оригинального EXE.
