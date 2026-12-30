# Script command catalog — opcode и семантика

> **Источник:** zzdocs / Script language / Commands и отдельные страницы команд, дата обращения 2026-12-29.  
> **Сопоставление:** zzio commit 16a1aa90e818e8b568727f7480d5835c22b5ad35.  
 > **Статус:** внешний каталог команд с отдельными отметками о том, что реально реализовано в zzio. Не считать его таблицей доказанного поведения оригинального EXE без проверки.
> **Уточнение:** отдельная страница zzdocs, обозначающая `modifyWizform` как `:`, содержит явную ошибку; корректный opcode — `;`. `:` относится к `moveSystem`.

## Сверка с локальной таблицей «Язык скриптов» (XLSX)

Локальная книга «Таблица скриптов.xlsx», лист «Язык скриптов», содержит 84 строки команд с колонками: символ, название, вид функции, функция, количество аргументов, описание аргументов и подробности. Это самостоятельный проектный справочник с заметками по использованию и параметрам. Он полезен для уточнения контекста скриптов, но не является результатом дизассемблирования и не подтверждает сам по себе поведение оригинального EXE.

### Что согласуется и дополняет каталог

- Для большинства команд совпадают имена, количество аргументов и базовое назначение. Лист Excel содержит дополнительные прикладные пояснения: например, setModel указывает на .aed в /Resources/Models; торговые команды связывают ID с FBS04/FBS03/FBS01; givePlayerCards, ifPlayerHasCards и removePlayerCards описаны через количество, тип карты и ID.
- Для wizform, spell, defaultWizForm, fight, modifyWizform и условных команд параметры из Excel следует читать вместе с отдельными разделами ниже, а не заменять ими более подробные внешние описания.
- Примечания Excel к modifyWizform и ifIsWizform связывают команды с предметами/эволюцией. Для modifyWizform приоритетнее уже выполненный анализ оригинального EXE и таблица ID 0–18 в [описании эффектов предметов](../docs/modifications/items/modify-wizform-effects.md). Для ifIsWizform каталог фиксирует контекст скриптов предметов по уточнению пользователя; точную внутреннюю реализацию ещё предстоит подтвердить в EXE.
- Примечания Excel к fight содержат локальные наблюдения о выборе арены и режиме боя. Таблица zzdocs описывает single/multiple режим подробнее, но это внешнее описание; параметр нельзя считать полностью восстановленным в оригинальном EXE.
- Excel описывает setNpcType упрощённым набором значений 1–4. В текущем справочнике отдельно сохранено уточнённое соответствие числовых значений 0–5 и наблюдаемого поведения оригинальной игры; имена enum при этом заимствованы из zzio и не выдаются за оригинальные внутренние имена.


### Дополнительные прикладные заметки из Excel

Следующие пояснения взяты именно из колонки «Подробности» локального листа. Это полезные заметки к чтению скриптов, но пока не независимое подтверждение работы команд в оригинальном EXE.

| Команда | Заметка из Excel | Ограничение статуса |
|---|---|---|
| `lookAtTrigger` | `-1` обозначает самого себя; иначе указывается номер trigger. | Локальная заметка; единицы/дополнительные условия не установлены. |
| `tradingCurrency` | Аргумент — ID предмета-валюты из FBS04. | Сопоставление ресурса, не доказательство обработчика EXE. |
| `tradingItem` | Цена и ID предмета FBS04. | Не уточняет обработку цены/количества. |
| `tradingSpell` | Цена и ID заклинания FBS03. | Не уточняет внутреннюю проверку/списание. |
| `tradingWizform` | Цена и ID феи FBS01. | Не уточняет внутреннюю проверку/списание. |
| `givePlayerCards` | Количество, тип карты (0 item / 1 spell / 2 fairy), ID. | Схема параметров листа; типы сверять с отдельным описанием команды. |
| `removePlayerCards` | Аналогичные количество/тип/ID; в Excel отмечена некорректная работа с феями. | Сообщение о дефекте без версии EXE и воспроизводимого теста. |
| `modifyTrigger` | Первый аргумент отмечен как неизвестный; далее location и trigger number. | Не переименовывать первый аргумент в enable без проверки оригинала; внешние описания могут трактовать иначе. |
| `playAnimation` | Номер анимации и тип NPC; `-1` отмечен как текущий NPC. | Аргумент 2 требует отдельной проверки по контексту. |
| `deployNpcAtTrigger` | Trigger number и selector: 0 NPC / 1 player. | Локальное описание параметра. |
| `gotoLabelByRandom` | Процент вероятности, что переход не произойдёт; затем label для перехода при невыполнении условия. | Сохраняется как описание Excel; точную полярность вероятности в EXE не подтверждали. |
| `setTalkLabels` | Первые два аргумента в наблюдавшихся вызовах равны -1; третий: 0 — звук при закрытии диалога, 2 — без звука. | Наблюдавшиеся значения, не доказательство полного допустимого диапазона. |
| `tradeWizform` | ID феи; по заметке заменяет текущую активную фею игрока. | Прикладное описание Excel, требует отдельного runtime-подтверждения. |
| `createDynamicItems` | ID предмета, количество, `-1` — применить к NPC, активировавшему скрипт. | Контекстная заметка Excel. |
| `playVideo` | Числовой ID видеофайла. | Не раскрывает таблицу соответствий ID и файлов. |
| `revive` | Восстанавливает ману всех фей игрока. | В zzio также отмечено заполнение mana; это не подтверждает идентичность оригинальной реализации. |
| `playSound` | Жёстко заданный ID звука. | Не раскрывает таблицу звуков. |
| `startActorEffect` | В Excel отмечены два примера анимации/эффекта для значений 0 и 1. | Два примера не устанавливают полный enum. |
| `createSceneObjects` | В Excel есть пометка «всегда 0?». | Вопросительный знак существенен; не считать ограничением команды. |
| `defaultDeck` | Указан вариант колоды 0–2; уровень фей отмечен как на 10–15 ниже переданного; третий аргумент — всегда 1 в наблюдавшихся случаях. | Наблюдение по вызовам, не универсальная формула или диапазон. |
| `givePlayerPresent` | В наблюдавшемся вызове аргумент равен 0; заметка связывает команду с выдачей одной из отсутствующих 77 фей. | Это прикладная интерпретация Excel; не подтверждает алгоритм выбора в EXE. |

### Расхождения и неразрешённые записи

1. **wizform:** в строке команды листа Excel поле «Символ» пустое, тогда как zzdocs и zzio указывают апостроф. Пустую ячейку нельзя считать подтверждением отсутствия opcode. До проверки исходного файла/диспетчера оригинального EXE в каталоге оставлено внешнее соответствие апострофа, с пометкой о происхождении.
2. **Одинокий символ точки:** после 84 команд на листе Excel имеется отдельная строка с символом точки, но без имени и параметров. В таблице zzdocs точка соответствует catchWizform. Это возможное соответствие, но оно не доказывается самой строкой Excel; не присваивать его автоматически без проверки исходной структуры листа.
3. **setupGambling:** Excel перечисляет типы карт 0–2. Внешнее описание zzdocs дополнительно указывает тип 3 как blank card. Это не следует смешивать с конкретными скриптами торговцев: для ng3200 и ng3201 подтверждено соответствие последнего аргумента setupGambling.1.1.N ID заклинания FBS03; это не устанавливает все допустимые значения CardType в оригинальном EXE.
4. **setNpcType:** сокращённое описание Excel не охватывает подтверждённые в проекте значения 0 и 5 и не описывает различие между числовым соответствием оригинальной игры и именами enum zzio.
5. **Неизвестные параметры:** отметки Excel вида ???, «всегда 0», «всегда 1» или «не работает» — это заметки автора таблицы, а не универсальные свойства команды. Сохранять их как наблюдения/вопросы, не превращать в спецификацию runtime без проверки.
6. **Числовые ячейки в колонке «Символ»:** часть однозначных символов-цифр хранится в XLSX как числовые значения Excel. Это особенность представления ячеек, а не свидетельство, что opcode в скрипте имеет числовой тип или иной формат.

### Правило использования после сверки

В этом каталоге остаются сведения, которые помогают читать команды и сопоставлять их с проектными скриптами. Неизвестные детали помечаются как неизвестные; данные zzdocs/zzio, заметки Excel, пользовательские наблюдения и результаты анализа оригинального EXE не объединяются в один уровень доказательности. Полное восстановление семантики каждой команды в оригинальном EXE отложено как низкоприоритетная задача.
## 1. Полная таблица opcode по zzdocs

Колонка Stops — утверждение zzdocs о приостановке/остановке исполнения. Реальное поведение может зависеть от контекста реализации.

| Char | Max args | Stops | Имя в zzdocs/Helco | Вариант имени в EXE | Назначение / примечание Helco |
|---|---:|---|---|---|---|
| ! | 2 | нет | say | — | UID Dialog + silent flag |
| C | 1 | нет | setModel | — | имя AED |
| " | 2 | нет | choice | — | target label + UID текста |
| # | 0 | да | waitForUser | — | ожидание ввода |
| $ | 1 | нет | label | — | номер метки |
| & | 1 | нет | setCamera | — | индекс CameraPosition trigger |
| % | 0 | да | exit | — | завершение скрипта |
| ' | 3 | нет | wizform | — | NPC: deck slot, Fairy ID, level |
| ( | 3 | нет | spell | — | NPC: fairy slot, spell slot, Spell ID |
| 8 | 0 | нет | else | — | условная ветвь; в zzdocs также отмечено старое обозначение item |
| ) | 2 | да | changeWaypoint | — | from waypoint, to waypoint |
| * | 2 | да | fight | `fightInArena` | arena scene ID/-1, single/multiple flag |
| + | 2 | да | lookAtPlayer | — | duration, rotation mode |
| , | 1 | нет | changeDatabase | — | NPC FBS UID; постоянная смена database row |
| - | 0 | нет | removeNpc | `removeNPC` | удаление NPC |
| . | 0 | да | catchWizform | — | поймать фею |
| 0 | 0 | да | killPlayer | — | убить игрока |
| 5 | 1 | нет | tradingCurrency | `trading_Currency` | UID валютного Item |
| 2 | 2 | нет | tradingItem | `trading_Item` | цена, Item UID |
| 3 | 2 | нет | tradingSpell | `trading_Spell` | цена, Spell UID |
| 4 | 2 | нет | tradingWizform | `trading_Wizform` | цена, Fairy UID |
| 1 | 3 | нет | givePlayerCards | — | count, CardType, card ID |
| B | 3 | нет | setupGambling | — | count, CardType/3=blank, card ID |
| 6 | 3 | нет | ifPlayerHasCards | `beginIf_playerHasCards` | count, CardType, card ID |
| @ | 2 | нет | ifPlayerHasSpecials | `beginIf_playerHasSpecials` | condition type, argument |
| = | 1 | нет | ifTriggerIsActive | `beginIf_triggerIsActive` | trigger index |
| 9 | 3 | нет | removePlayerCards | — | count, CardType, card ID |
| : | 2 | да | moveSystem | — | waypoint mode, category |
| ? | 1 | нет | movementSpeed | — | скорость = параметр × 0.1 |
| ; | 2 | нет | modifyWizform | — | item use: category, value |
| < | 1 | нет | lockUserInput | — | mode |
| > | 3 | нет | modifyTrigger | — | enable, ID, trigger index |
| A | 2 | да | playAnimation | — | animation, second argument |
| D | 1 | нет | ifIsWizform | `beginIf_isWizform` | условие скрипта предмета; по уточнению пользователя используется исключительно в скриптах предметов |
| E | 0 | да | startPrelude | — | NPC prelude |
| F | 0 | да | npcWizFormEscapes | — | NPC fairy escapes |
| G | 1 | нет | dance | — | unused rhythm minigame |
| H | 2 | нет | setGlobal | — | global variable operation |
| I | 2 | нет | beginIf_global | `beginIf_globalHasValue` | global variable condition |
| J | 2 | нет | talk | — | UID + unused argument in zzio |
| K | 1 | нет | goto | — | label ID |
| L | 2 | нет | gotoRandomLabel | `goToRandomLabel` | range, start |
| M | 3 | нет | ask | — | command exists in zzdocs/EXE string list; no handler in current zzio DialogScript.Execute |
| N | 3 | нет | chafferWizForms | — | three UIDs |
| O | 1 | нет | setNpcType | — | NPC type |
| P | 2 | нет | deployNpcAtTrigger | `deployAtTrigger` | trigger, selector/UID |
| Q | 1 | да | delay | — | duration |
| R | 2 | нет | gotoLabelByRandom | — | percentage, label |
| S | 1 | нет | ifCloseToWaypoint | `beginIf_closeToWaypoint` | waypoint index |
| T | 0 | нет | removeWizForms | `removeWizFormsFromPool` | remove NPC deck |
| U | 1 | нет | ifNpcModifierHasValue | `beginIf_npcModifierHasValue` | value |
| V | 3 | нет | setNpcModifier | — | scene, trigger, value |
| W | 3 | нет | defaultWizForm | — | fairy ID or group, slot/group, level |
| X | 0 | да | idle | — | NPC idle state |
| Y | 1 | нет | ifPlayerIsClose | `beginIf_playerIsClose` | проверка расстояния до NPC по его радиусу взаимодействия; в zzio аргумент трактуется как max distance squared |
| Z | 2 | нет | ifNumberOfNpcsIs | `beginIf_numberOfNpcsIs` | count, NPC UID; по уточнению пользователя — проверяет количество NPC с указанным ID из FBS05 на текущей локации |
| [ | 2 | нет | startEffect | — | effect type, trigger |
| \ | 3 | нет | setTalkLabels | — | yes label, no label, mode |
| ] | 1 | нет | setCollision | — | solid flag |
| ^ | 1 | нет | tradeWizform | — | ID |
| _ | 3 | нет | createDynamicItems | — | item ID, count, trigger |
| (backtick) | 1 | да | playVideo | — | video ID |
| a | 1 | нет | removeNpcAtTrigger | — | trigger index |
| b | 0 | нет | revive | — | в zzio DialogScript заполняет mana игрока |
| c | 2 | нет | lookAtTrigger | — | duration, trigger |
| d | 1 | нет | ifTriggerIsEnabled | `beginIf_triggerIsEnabled` | trigger index |

Примечание: назначение `ifTriggerIsEnabled` в оригинальной игре пока не установлено. Пользователь предположил, что условие может проверять наличие NPC в игровом мире, но это остаётся гипотезой; обработчик zzio не реализован.
| e | 1 | нет | playSound | — | sound ID |
| f | 2 | да | playInArena | — | arena argument, second unused in zzio |
| g | 1 | нет | startActorEffect | — | effect index |
| h | 0 | нет | endActorEffect | — | no arguments |
| i | 1 | да | createSceneObjects | — | SceneObjectType |
| j | 1 | нет | evolveWizForm | — | command in zzdocs; not implemented in current NPC/Dialog handlers |
| k | 1 | нет | removeBehavior | `removeBehaviour` | behavior ID |
| l | 2 | нет | unlockDoor | — | door ID, metal door flag |
| m | 0 | нет | endGame | — | end game |
| n | 3 | нет | defaultDeck | — | group ID, level range; third arg unused in zzio |
| o | 3 | нет | subGame | — | type, size, exit label |
| p | 3 | нет | modifyEffect | — | zzio treats as no-op |
| q | 2 | нет | playPlayerAnimation | — | animation; second arg unused in zzio |
| s | 1 | нет | playAmyVoice | — | string argument |
| r | 3 | нет | createDynamicModel | — | zzio ignores all three args |
| t | 2 | нет | deploySound | — | sound ID, trigger index |
| u | 1 | нет | givePlayerPresent | — | zzio ignores argument |
| 7 | 0 | нет | endIf | — | structural marker |

## 2. Конфликт opcode у modifyWizform

Сводная таблица Commands на странице Script language указывает opcode `;` для `modifyWizform`. Отдельная страница `modifyWizform` указывает short form `:`, однако этот символ в общей таблице и в `zzio/script/NPCScript.Execute.cs` занят командой `moveSystem`.

**Рабочее соответствие в проекте установлено:** `;` — `modifyWizform`; `:` — `moveSystem`. Пользователь подтвердил это по используемым скриптам; противоречие отдельной страницы zzdocs считается ошибкой документации. Это уточнение формата скриптов проекта, а не результат полного восстановления opcode-dispatcher оригинального EXE.

## 3. Семантика отдельных команд

### setNpcType — изменение типа NPC

В исследовательских TOML встречаются числовые аргументы команды:
- `research-temp/scripts/shared/_Guardian.toml`, SHA `d77db31f7733f9d3c9a188e2268c8fec79085ff4`: `setNpcType.3`;
- `research-temp/scripts/npc/cxxx.toml`, SHA `effb75ee8bce37dc846da1ecd3cb1349bae76430`: `setNpcType.4`;
- `research-temp/scripts/shared/_Gobal.toml`, SHA `f79f26ddfce725cbec9ee85a1a17c269e7a51a96`: `setNpcType.4`;
- `research-temp/scripts/triggers/_trigger0.toml`, SHA `fd00c05cebce52fbab2555a205eb4b357b09b3b6`: `setNpcType.4`.

Внешняя реализация zzio даёт такое соответствие числовых значений enum из `zzre/game/components/npc/NPCType.cs` (порядок элементов enum):
| Значение | Имя enum zzio | Соответствие в оригинальной игре |
|---:|---|---|
| 0 | Biped | Подтверждено пользователем как соответствующее таблице |
| 1 | Pixie | Подтверждено пользователем как соответствующее таблице |
| 2 | PlantBlocker | Подтверждено пользователем как соответствующее таблице |
| 3 | Flying | Тип для фей: вместо обычной анимации ожидания они парят в воздухе |
| 4 | Item | Подтверждено пользователем; используется, в частности, для сундука |
| 5 | Dead | Подтверждено пользователем как соответствующее таблице |

Пользователь подтвердил, что соответствие числовых типов в целом верно для оригинальной игры, и отдельно пояснил поведение типа 3: он используется для фей, которые вместо анимации ожидания летают/парят в воздухе. Названия enum при этом остаются именами из zzio; в оригинале доказано соответствие числовых значений и наблюдаемого поведения, а не использование тех же внутренних идентификаторов.

В `zzre/game/systems/npc/NPCScript.Execute.cs` команда разбирает единственный аргумент как `components.NPCType`, а `NPCScript.cs`, метод `SetNPCType`, присваивает полученный тип сущности NPC. Это описание механизма zzio; подтверждение соответствия значений оригинальной игре получено отдельно от пользователя.

### setupGambling — crosswalk скриптов торговцев с FBS03

По описанию zzdocs команда принимает три аргумента: количество записей, тип карты и ID карты. Внешняя таблица отмечает значение CardType=3 как пустую карту (blank). Для конкретных NPC-скриптов торговцев заклинаниями `ng3200` и `ng3201` установлено дополнительное соответствие: третий аргумент в командах `setupGambling.1.1.N` — Spell ID из FBS03. Все 35 таких аргументов в двух TOML-файлах сопоставлены со значениями поля `ID` таблицы FBS03.

Это перекрёстное соответствие данных ресурсов и скриптов; оно не подтверждает само по себе семантику всех трёх аргументов в оригинальном EXE. Подробная таблица значений приведена в [разделе FBS05/TOML](script-language.md#связь-setupgambling-с-fbs03).

### modifyWizform — Item Use (implementation 2)

Источник: https://helco.github.io/zzdocs/internal/script%20commands/modifyWizform/

Команда принимает category и value:

| Category | Название | Описание zzdocs |
|---:|---|---|
| 0 | Heal | лечит фею на заданное значение, только если она жива |
| 1 | AddXP | добавляет заданный EXP; в игре упоминается cut item Amulet of Experience |
| 2 | ClearStatusEffects | снимает Poison, Freeze, Burn и т.п. |
| 7 | Transform | меняет тип феи на переданный ID; evolution stones/dwarven tool |
| 8 | AddNearLevelXP | добавляет EXP до одного меньше порога следующего уровня |
| 9–13 | Set Unknown | неизвестные поля феи, unused |
| 14 | Add Unknown | прибавляет аргумент к неизвестному полю феи, unused |
| 16 | Revive | воскрешает и восстанавливает треть max HP |
| 17 | Fill Mana | заполняет ману всех заклинаний |
| 18 | Rename | переименовывает фею |

Сопоставление с оригинальным EXE уже есть в [modify-wizform-effects.md](../docs/modifications/items/modify-wizform-effects.md): там подтверждены диспетчер ID 0–18 и машинные обработчики. ID 3, 4–6, 15 направляются в общий handler; ID 8 вычисляет EXP до следующего уровня; ID 14 изменяет поле [object+0x54]; ID 18 выставляет код результата 3, а не напрямую пишет имя. Для оригинала машинный анализ сильнее внешней таблицы zzdocs.

### Наблюдаемые формы вызова в скриптах проекта

В проектных NPC/item scripts встречаются следующие короткие формы вызова `modifyWizform`:

| Форма | Зафиксированное назначение | Ограничение |
|---|---|---|
| `;.0.25` | ID 0, лечение на 25 HP | Наблюдение пользователя; обработчик ID 0 проверен в оригинальном EXE |
| `;.1.10` | ID 1, добавление 10 EXP | Наблюдение пользователя; исходный ID 1 добавляет EXP без самостоятельной проверки cap 15000 |
| `;.2...` | ID 2, снятие статусных эффектов | Полный список снимаемых состояний в проектном тесте не зафиксирован |
| `;.8.-1` | ID 8; встречается в сценарии предмета, обозначенного пользователем как морковь | ID 8 в оригинальном EXE вычисляет EXP до следующего уровня; точный смысл аргумента `-1` в этом конкретном вызове не установлен |
| `;.16.-1` | ID 16, воскрешение | В оригинале восстанавливает треть max HP; `-1` в известных сценариях обозначает текущую фею |
| `;.17.-1` | ID 17, восстановление маны | Внутренний состав/объём восстановления в этом исследовании не раскрыт |
| `;.18...` | ID 18, связанный с переименованием | Диспетчер выставляет код результата 3; сам обработчик не записывает имя напрямую |

В известных сценариях пользователь также отмечал значение `-1` для текущей феи и `1` для NPC. Не считать это универсальной схемой аргументов всех команд без проверки конкретного места вызова. Машинное исследование ID 18 особенно важно: оно подтверждает только код результата и переход вызывающей функции к отдельной ветви, а не непосредственную операцию записи имени.

Подробности оригинальных обработчиков и отличий EXE-кандидатов находятся в [modify-wizform-effects.md](../docs/modifications/items/modify-wizform-effects.md).

### wizform и spell — NPC Init/Update

Источники:
- https://helco.github.io/zzdocs/internal/script%20commands/wizform/
- https://helco.github.io/zzdocs/internal/script%20commands/spell/

wizform:
1. deck slot 0–4;
2. Fairy ID;
3. level.

Добавляет фею в инвентарь и назначает слот deck; только NPC scripts.

spell:
1. deck slot 0–4;
2. spell slot 0–3;
3. Spell ID.

Добавляет заклинание и назначает слот; только NPC scripts. zzdocs предупреждает: слоты 0 и 2 должны быть active, 1 и 3 passive; команда сама не проверяет active/passive.

В zzio это соответствует NPCScript.Wizform и NPCScript.Spell, opcode ' и (. Для spell текущий код не показывает проверку active/passive, что согласуется с предупреждением zzdocs.

### fight

Источник: https://helco.github.io/zzdocs/internal/script%20commands/fight/

Два параметра: arena Scene ID (или -1) и флаг single/multiple enemy (0/1). Для multiple enemy собираются NPC, у которых есть хотя бы одна фея и которые находятся не дальше 11 игровых единиц от основного NPC. Если arena=-1, она выбирается semi-randomly по уровню первой феи основного NPC и single/multiple режиму:

| First fairy level | Single arena IDs | Multiple arena IDs |
|---|---|---|
| 0–25 | 220, 223, 229 | 1020, 1023, 1029 |
| 26–40 | 221, 224, 226, 230 | 1021, 1024, 1026, 1030 |
| 41+ | 222, 225, 227, 228 | 1022, 1025, 1027, 1028 |

Команда разрешена только в dialog implementation. В zzio DialogScript.Execute читает второй аргумент в переменную canFlee, но DialogScript.Fight в этом commit лишь вызывает LogUnimplementedInstructionWarning(); имя параметра zzio не подтверждает смысл аргумента и не должно заменять описание zzdocs или исследование оригинала.

### ifPlayerHasCards

Источник: https://helco.github.io/zzdocs/internal/script%20commands/ifPlayerHasCards/

Три параметра: count, CardType, Card ID.
- Item/Spell: count=0 проверяет отсутствие; иначе проверяет минимум count.
- Fairy: count=-1 проверяет наличие феи в инвентаре; любое другое значение проверяет, что фея данного типа стоит первой в deck.

В zzio DialogScript.Inventory.IfPlayerHasCards использует count<0 как actualCount>0, count==0 как actualCount==0, иначе actualCount>=count. Для Fairy при count>=0 вместо количества выполняется сравнение первой феи deck с ID. Это совпадает с описанием zzdocs.

### ifPlayerHasSpecials

Источник: https://helco.github.io/zzdocs/internal/script%20commands/ifPlayerHasSpecials/

- 0 — проверить наличие 5 pixies и затем удалить 5;
- 1 — наличие феи в deck; arg=0 — нет, arg=1 — есть;
- 2 — не менее arg фей;
- 3 — хотя бы одна фея класса arg.

zzio DialogScript.Inventory.IfPlayerHasSpecials реализует все четыре случая, включая расходование пяти pixies в condition 0.

Наблюдаемые формы в проектном TOML-корпусе:

- `0.10` — `npc/nq2001b.toml` и варианты `nq2001c`–`nq2001g`: контекст явно связан с обменом пяти пойманных пикси на награду. В zzio режим 0 всегда проверяет и списывает ровно пять пикси, не используя второй аргумент; поэтому значение `10` в оригинальном TOML остаётся необъяснённым, и нельзя утверждать, что оригинальный EXE его игнорирует.
- `1.1` — встречается, в частности, в `npc/f00a.toml`, `nq0001b.toml` и `nq1001.toml`; ветки говорят, что у игрока уже есть фея. Это согласуется с режимом HasAFairy и arg=1.
- `1.0` — `npc/nq0002.toml`: ветка объясняет, что игроку ещё нужна собственная фея. В zzio arg=0 означает проверку отсутствия феи в первом слоте.
- `2.10` — `npc/ns320d.toml`; `2.30` — `npc/ns3218.toml`. Контекст диалогов задаёт пороги коллекции в 10 и 30 фей. В zzio сравнение выполняется как `Fairies.Count() >= arg`.
- `3.6` — `npc/ns321e.toml`: NPC требует Psi Fairy. В zzio значение класса 6 — `ZZClass.Mental`, которое `UIBuilder.GetClassText` отображает как Psi.

Это примеры оригинального TOML и их контекст, сопоставленные с внешней реализацией zzio. Они не доказывают, что оригинальный EXE реализует проверки побайтно или семантически идентично. Подробный разбор с SHA файлов и ограничениями доказательств: `references/script-language.md`, подраздел «Наблюдаемые формы `ifPlayerHasSpecials` в TOML-корпусе».

### givePlayerCards

Источник: https://helco.github.io/zzdocs/internal/script%20commands/givePlayerCards/

Параметры: count, CardType, ID. Для фей: первая фея в deck получает level 9 и стартовое заклинание по классу (Nature→0 Small Quake, Water→10 Small Waves, Stone→30 Small Stone); последующие получают level 3 и один случайный attack spell, выбираемый с использованием random level 3–9. В zzio DialogScript.Inventory.GivePlayerCards реализует ту же схему. Внешняя страница указывает базу игры v1.010.

### say

Источник: https://helco.github.io/zzdocs/internal/script%20commands/say/

Команда выводит реплику. Внешнее описание zzdocs трактует второй аргумент как silent flag и связывает его с мигающим индикатором после вывода реплики и воспроизведением voice sample. Это описание внешнего источника; наблюдение пользователя об оригинальной игре уточняет фактическую нумерацию режимов отображения:

| Второй аргумент | Наблюдаемое поведение в оригинальной игре | Типичный контекст |
|---:|---|---|
| 0 | режим с мигающим индикатором | начальный диалог |
| 1 | режим без мигающего индикатора | контекст выбора реплик |

Пользователь подтвердил, что именно `0` соответствует мигающему режиму, а `1` — другому режиму. Это уточнение относится к отображению; точное влияние второго аргумента на воспроизведение голоса отдельно не проверялось.

Примеры из TOML:
- `research-temp/scripts/npc/nq0001.toml`, SHA `164f95e40d95e85b30b0525c84c36a5364625369`: `say.<In the Holy Druid's name!>.0`;
- `research-temp/scripts/npc/b000.toml`, SHA `b9094dbb391deb887388a2ee6c2f93245b2e35f7`: `say.<Do you want to read the book?>.1`, непосредственно перед вариантами `choice.0.<Yes>` и `choice.1.<No>`.

Форма inline-текста в декодированном TOML — наблюдение корпуса; zzdocs описывает первый аргумент как UID строки Dialog из FBS06. Механизм преобразования UID в текстовое представление TOML здесь не установлен.

### talk — реплика в обычном диалоге

Команда `talk` (`J`) выводит реплику через систему обычного диалога NPC. В исследуемом `research-temp/scripts/npc/nq0001.toml` (SHA `164f95e40d95e85b30b0525c84c36a5364625369`) после вступительных реплик через `say` сценарий переходит к последовательности `setTalkLabels` и `talk`:

- `setTalkLabels.-1.-1.2` перед последовательностью реплик задаёт режим Continue; несколько последующих команд `talk` используют этот режим, с ожиданием `waitForUser` между репликами.
- `setTalkLabels.10.11.1` перед вопросом задаёт режим Yes/No с переходами на `label.10` и `label.11`; сам текст вопроса выводится следующей командой `talk`.
- `setTalkLabels.-1.-1.0` перед заключительной репликой задаёт режим Exit.

Следовательно, `setTalkLabels` не требуется повторять перед каждой репликой: в zzio команда записывает режим в состояние диалога, а последующие `talk` используют установленное состояние, пока оно не будет изменено. Это объясняет, почему в реальных последовательностях команда задаётся один раз на соответствующий участок диалога.

Внешняя реализация zzio:
- `zzre/game/systems/dialog/DialogScript.Execute.cs`: `CmdTalk` (`J`) читает UID первого аргумента, вызывает `Talk` и возвращает `OpReturn.Pause`; второй аргумент в этом обработчике помечен как неиспользуемый.
- `zzre/game/systems/dialog/DialogScript.cs`, метод `Talk`, устанавливает `messages.DialogTalk` для сущности диалога.
- В том же файле `SetTalkLabels` записывает один из режимов `Exit`, `Continue` или `YesNo`.
- `zzre/game/systems/dialog/DialogTalk.cs` при отсутствии компонента `DialogTalkLabels` использует `DialogTalkLabels.Exit` как значение по умолчанию.

Таким образом, в zzio `talk` передаёт реплику системе диалогов и приостанавливает скрипт, а `setTalkLabels` отдельно задаёт режим окна и варианты ответа. Название enum `Exit` в zzio нельзя автоматически трактовать как завершение взаимодействия с NPC в оригинальной игре: пользователь подтвердил, что `setTalkLabels.0` закрывает текущее диалоговое окно и воспроизводит соответствующий звук, но NPC при этом может оставаться во взаимодействии с игроком.

### choice — вариант ответа в диалоге

Реальный пример:
- `research-temp/scripts/npc/b000.toml`, SHA `b9094dbb391deb887388a2ee6c2f93245b2e35f7`:

```toml
say.<Do you want to read the book?>.1
choice.0.<Yes>
choice.1.<No>
waitForUser
label.0
...
label.1
...
```

В этом сценарии `choice.0` и `choice.1` добавляют варианты ответа, связанные с метками 0 и 1; затем `waitForUser` ожидает выбора/действия игрока. В данном фрагменте `setTalkLabels` не вызывается. Это показывает, что связка `say` + `choice` + `waitForUser` может использоваться без явной настройки `setTalkLabels`; однако этот пример относится к `say`, а не к `talk`, и сам по себе не устанавливает правила поведения команды `J`.

Внешняя реализация zzio:
- `zzre/game/systems/dialog/DialogScript.Execute.cs`: `CmdChoice` читает номер целевой метки и UID текста варианта, вызывает `Choice` и продолжает исполнение.
- `zzre/game/systems/dialog/DialogScript.cs`, метод `Choice`, публикует `DialogAddChoice` с целевой меткой и UID.
- `CmdWaitForUser` вызывает `WaitForUser` и приостанавливает скрипт; если подготовлена реплика `DialogTalk`, ожидание публикует её для отображения.

Это описание механики zzio, а не доказательство идентичной реализации оригинального EXE.

### setTalkLabels — режим диалога (zzio)

Источник: `zzre/game/systems/dialog/DialogScript.cs`, enum `DialogScript.TalkMode` и метод `SetTalkLabels` (commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`).

| Третий аргумент | Enum zzio | Действие в zzio |
|---:|---|---|
| 0 | Exit | устанавливает `DialogTalkLabels.Exit` |
| 1 | YesNo | устанавливает пару меток `labelYes` / `labelNo` |
| 2 | Continue | устанавливает `DialogTalkLabels.Continue` |

Это соответствие описывает enum и поведение zzio. Для оригинальной игры пользователь уточнил практический эффект режима `0`: `setTalkLabels.0` закрывает текущее окно диалога и воспроизводит звук закрытия, но не обязательно завершает взаимодействие с NPC. Поэтому термин `Exit` из enum zzio следует понимать как название режима диалогового окна в этой реимплементации, а не как доказательство вызова команды `exit` или окончания NPC-сценария. Значения первых двух аргументов имеют смысл для YesNo; в режимах 0/2 в TOML часто передаётся `-1`.

### Естественное завершение скрипта и exit

По пользовательскому наблюдению, команда `exit` не обязательна в конце NPC-скрипта. Если выполнение доходит до последней команды, а затем скрипт заканчивается (в том числе если переход `goto` приводит на последнюю метку, после которой команд больше нет), игра естественным образом завершает взаимодействие с NPC. Метка `label` сама по себе не является командой выхода; решающим является отсутствие дальнейших команд после перехода.

Это отдельный механизм от `setTalkLabels.0`: последняя команда закрывает текущее окно диалога со звуковым эффектом, тогда как естественное окончание скрипта завершает взаимодействие с NPC. Явный `exit` остаётся доступной командой для завершения взаимодействия непосредственно из сценария.


### TOML-представление say, talk и choice

Каталог zzdocs описывает `say` как команду с UID строки Dialog из FBS06 и silent flag; строка общей таблицы также задаёт для `choice` UID текста, а для `talk` — UID и дополнительный аргумент. Однако в декодированном TOML-корпусе непосредственно наблюдаются другие формы:
- `say.<Do you want to read the book?>.1` — `npc/b000.toml`;
- `talk.<At last!>` и многострочные `talk.<...>` — `npc/nq0001.toml`;
- `choice.0.<Yes>` — `npc/b000.toml`.

Это не основание объявлять, что оригинальный runtime принимает inline-текст вместо UID. TOML-декодер мог разрешить ссылки на FBS06 в текст, либо представление может отражать иной слой/вариант данных. Поэтому в этом каталоге параметры UID остаются описанием zzdocs, а фактическая форма inline-текста — наблюдением TOML. Механизм преобразования между ними не установлен.


### lookAtPlayer

Источник: https://helco.github.io/zzdocs/internal/script%20commands/lookAtPlayer/

Параметры: duration в десятых долях секунды и режим поворота:
- -1 Idle;
- 1 Hard — snap в XZ;
- 2 Smooth — плавный корпус, голова поворачивается резко;
- 3 Billboard — snap по всем осям.

NPC играет Idle0 во время команды.

### setupGambling — lottery semantics по zzdocs

Источник: https://helco.github.io/zzdocs/internal/script%20commands/setupGambling/

Параметры: count, CardType (значение 3 означает blank), ID. Каждый добавленный элемент — отдельный равновероятный билет: дубликаты увеличивают шанс. Если у игрока есть clover leaf, для каждой blank-записи действует 80% шанс не добавить её в список.

### setCamera — выбор положения и режима камеры

Источник: [zzdocs / setCamera](https://helco.github.io/zzdocs/internal/script%20commands/setCamera/).

Команда принимает один числовой аргумент; короткий opcode — `&`. Значение аргумента задаёт как положение камеры, так и режим ориентации/слежения:

| Аргумент | Назначение по zzdocs |
|---|---|
| `00XX` | Камера у триггера `CameraPosition` № XX, направлена на игрока |
| `1000` | За игроком, слева сверху |
| `1001` | За игроком, слева снизу |
| `1002` | За игроком, слева по центру |
| `1003` | За игроком, справа сверху |
| `1004` | За игроком, справа снизу |
| `1005` | За игроком, справа по центру |
| `1006` | Непосредственно за игроком |
| `1007` | Непосредственно перед игроком |
| `2000`–`2005` | Различные положения за NPC: слева/справа, сверху/снизу/по центру |
| `2100` | Следование за NPC |
| `30XX` | Камера у триггера `CameraPosition` № XX, использует направление триггера |
| `4000` | Камера смотрит на NPC |
| `50XX` | Камера у триггера `CameraPosition` № XX, направлена на NPC |

По zzdocs команда разрешена для script system implementations 1 и 3, то есть в контекстах, где есть NPC, относительно которого задаётся ракурс.

**Примеры из TOML-корпуса:**
- `research-temp/scripts/npc/b000.toml`, SHA `b9094dbb391deb887388a2ee6c2f93245b2e35f7`: `setCamera.1000` перед диалогом с книгой, затем `setCamera.1007` и `setCamera.1006` ближе к завершению сценария. Эти значения согласуются с ракурсами за игроком, перед игроком и непосредственно за ним.
- `research-temp/scripts/triggers/_trigger0.toml`, SHA `fd00c05cebce52fbab2555a205eb4b357b09b3b6`: `setCamera.3000` и `setCamera.3001` чередуются с репликами и звуковыми вставками. Это согласуется с режимом `30XX`, использующим направление соответствующего `CameraPosition`.

Таблица и трактовка числовых режимов приведены по внешней документации Helco/zzdocs. TOML-примеры подтверждают использование отдельных значений в оригинальном скриптовом корпусе, но не являются самостоятельным доказательством внутренней реализации камеры в оригинальном EXE. Названия режимов и их точная геометрия здесь не выводятся из zzio.

### lookAtPlayer — поворот NPC к игроку

Источник: [zzdocs / lookAtPlayer](https://helco.github.io/zzdocs/internal/script%20commands/lookAtPlayer/).

Команда принимает два числовых аргумента; короткий opcode — `+`:
1. длительность в десятых долях секунды;
2. режим поворота NPC к игроку.

Режимы по zzdocs:

| Значение | Название | Описание |
|---:|---|---|
| `-1` | Idle | NPC не поворачивается к игроку |
| `1` | Hard | мгновенный поворот к игроку в плоскости XZ |
| `2` | Smooth | плавный поворот корпуса в плоскости XZ, голова поворачивается мгновенно |
| `3` | Billboard | мгновенный поворот по всем осям |

Во время команды NPC проигрывает анимацию `Idle0`. Указанная длительность выражена в десятых долях секунды.

**Наблюдаемые вызовы в оригинальном TOML-корпусе:**
- `research-temp/scripts/shared/_TradingFaery.toml`, SHA `8c2640c9fdf64688a46968aef0eb278ba5044023`: `lookAtPlayer.1.0` в цикле `UpdateScript` перед проверкой близости игрока.
- `research-temp/scripts/npc/nq0001.toml`, SHA `164f95e40d95e85b30b0525c84c36a5364625369`: такой же вызов `lookAtPlayer.1.0` в цикле обновления NPC.
- `research-temp/scripts/npc/b000.toml`, SHA `b9094dbb391deb887388a2ee6c2f93245b2e35f7`: `lookAtPlayer.0.0`.

**Непрояснённое расхождение:** в реальных TOML-примерах вторым аргументом используется `0`, которого нет в таблице режимов zzdocs. Значение `0` нельзя автоматически приравнивать к `-1` или считать ошибкой данных; его поведение в оригинальной игре требует отдельного подтверждения. Примеры подтверждают использование формы команды, но не доказывают точную реализацию поворота в оригинальном EXE.

### removeNpc и removePlayerCards

- https://helco.github.io/zzdocs/internal/script%20commands/removeNpc/: параметров нет; zzdocs утверждает, что команда добавляет GSModDisableTrigger для сохранения удаления и удаляет NPC из мира. В зависимости от implementation может также закрыть текущий диалог.
- https://helco.github.io/zzdocs/internal/script%20commands/removePlayerCards/: count, CardType, ID; zzdocs сообщает о баге: для Spell/Fairy удаляются все карты выбранного типа/ID, а не указанное количество. В zzio вызов проходит через Inventory.RemoveCards; требуется отдельно проверить, воспроизводит ли zzio оригинальный баг.

## 4. Default scripts: расхождения zzdocs и zzio

zzdocs перечисляет встроенные scripts:
- NPC script 1 (wild fairy attacks): playInArena0.0, exit;
- NPC script 4 (player wins): ветвь killed содержит неизвестную команду ???.10 и npcWizFormEscapes; ветвь catched показывает say/choice/waitForUser/removePlayerCards/catchWizform;
- NPC script 5 (player loses): killPlayer, exit;
- NPC script 2: debug setup пяти фей и их заклинаний, вероятно тестовый бой.

В zzio DialogScript.GetScriptSource.cs fallback scripts другие/не полностью совпадают:
- DefaultTriggerScript: fight.0.0, exit;
- DefaultVictoriousScript: delay.10, npcWizFormEscapes;
- DefaultCaughtScript: диалог yes/no и catch;
- DefaultDefeatedScript: killPlayer, exit;
- DefaultFledScript: npcWizFormEscapes.

Это расхождение должно оставаться явным. В частности, zzio интерпретирует неизвестное ???.10 как delay.10 в fallback для победы, но это сопоставление не подтверждено оригинальным EXE. Также различаются script 1 playInArena0.0 и fight.0.0.

## 5. Расхождения по Stops между zzdocs и zzio

Колонка Stops в общей таблице zzdocs не всегда совпадает с фактическим поведением обработчика zzio и может зависеть от реализации:

| Команда | zzdocs Stops | zzio | Примечание |
|---|---|---|---|
| removeNpc (-) | нет | DialogScript возвращает Stop; NPCScript продолжает | зависит от контекста |
| playAnimation (A) | да | DialogScript продолжает; NPCScript делает Pause при duration > 0 | контекст и duration меняют поведение |
| createSceneObjects (i) | да | DialogScript продолжает | расхождение |
| fight (*) | да | DialogScript возвращает Stop после вызова Fight | Fight сам пока unimplemented |
| changeWaypoint ()) | да | Pause | совпадает по смыслу остановки |
| playInArena (f) | да | Pause | совпадает |
| delay (Q) | да | Pause | совпадает |
| waitForUser (#) | да | Pause | совпадает |
| catchWizform (.) | да | Pause | совпадает |
| startPrelude (E) | да | Pause | совпадает |
| lookAtPlayer (+) | да | Pause | совпадает |
| moveSystem (:) | да | Pause | совпадает |

Не считать zzio authoritative для оригинала: это сравнение двух внешних описаний. Если оригинальный EXE ведёт себя иначе, в первую очередь проверять различие implementation 1/2/3 и контекст вызова.


## 6. Имена команд и границы каталога

Каталог выше предназначен прежде всего для ответа на практический вопрос: **как называется команда и какое назначение описано для неё в базе Helco (zzdocs)**. Это справочная сводка, а не план полного реверс-инжиниринга каждой команды.

Источники сведений следует читать раздельно:

- **Назначение и известные аргументы** — описание соответствующей команды в zzdocs. Это внешний референс; оно не доказывает идентичное поведение оригинального EXE.
- **Opcode и Max args** — значения из общей таблицы zzdocs. Их следует считать данными внешнего каталога, пока конкретное соответствие не подтверждено для оригинального EXE.
- **Написание имени** — если соответствующая строка обнаружена в оригинальном EXE, в документации проекта предпочтительно использовать именно написание EXE. Имя Helco сохраняется как альтернативное/справочное.
- **Реализация zzio** — независимый референс реимплементации. Наличие или отсутствие обработчика в zzio не является доказательством наличия или отсутствия обработчика в оригинале.

В оригинальном `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) обнаружена последовательность null-terminated ASCII-строк около FO `0x1C5534`. Сопоставление различающихся имён приведено в [описании языка скриптов](script-language.md#имена-команд-в-оригинальном-exe). Это свидетельство наличия строк в бинарном файле, но не доказательство opcode, достижимости или семантики соответствующих команд.

**Рабочее правило:** не требуется искать в дизассемблировании обработчик каждой команды только ради заполнения каталога. Если Helco описывает назначение, оно фиксируется как «известно по zzdocs». Исследование оригинального EXE проводится точечно — когда это нужно для конкретной модификации, есть противоречие, либо команда критична для понимания формата/исполнения скриптов.

Строки `enterSpell`, `enterWizform`, `NOP` и `doNotUseThisCommand!`, также обнаруженные в области строк EXE, пока не включаются в перечень обычных команд: их статус не установлен.


### setCollision — переключение физической коллизии NPC

Реальный пример из исследовательского корпуса:
- Файл: `research-temp/scripts/triggers/_trigger0.toml`, SHA `fd00c05cebce52fbab2555a205eb4b357b09b3b6`.
- В `InitScript` команды идут последовательно: `setNpcType.4`, затем `setCollision.0`.
- В этом же файле `TriggerScript` вызывает `deployNpcAtTrigger.24.1`, показывает диалог и завершает взаимодействие командой `removeNpc`; `UpdateScript` проверяет близость игрока и запускает prelude.
- Контекст показывает применение `setCollision.0` к NPC типа Item.
- Пользователь подтвердил наблюдаемое поведение оригинальной игры: команда создаёт вокруг NPC некое физическое поле/границу, не позволяющую игроку пройти сквозь него. Пользователь также предполагает, что команда применяется и к NPC типа Plant; это применение пока отмечено как вероятное, но не подтверждено конкретным примером.
- Важно: для аргумента `0` пользовательское наблюдение не позволяет напрямую переносить полярность из zzio (см. ниже).

Внешняя реализация zzio (commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`):
- `zzre/game/systems/npc/NPCScript.Execute.cs`, обработчик `CmdSetCollision`, разбирает единственный аргумент как целое число и трактует любое ненулевое значение как `true`.
- `zzre/game/systems/npc/NPCScript.cs`, метод `SetCollision`, при `true` добавляет компонент `components.Collidable`, а при `false` удаляет его.

Следовательно, в zzio `setCollision.0` снимает с сущности компонент `Collidable`, а ненулевой аргумент добавляет его. Это поведение zzio расходится с пользовательским наблюдением оригинальной игры, где вызов `setCollision.0` создаёт препятствующее проходу поле вокруг NPC. Возможные объяснения (например, различие смысла компонента `Collidable` и фактического эффекта в оригинале либо различие реализаций) пока не проверены; нельзя объявлять полярность аргумента одинаковой.

Для оригинальной игры зафиксировано пользовательское наблюдение о физическом препятствии при вызове `setCollision.0`. Точное внутреннее устройство этого поля, поведение других значений аргумента и применение команды к NPC типа Plant остаются открытыми вопросами.


### removeNpc — завершение/удаление NPC из сценария

Реальные примеры найдены в исследовательских скриптах триггеров:
- `research-temp/scripts/triggers/_trigger0.toml`, SHA `fd00c05cebce52fbab2555a205eb4b357b09b3b6`;
- `_trigger1.toml`, SHA `52862fd5c2008f07743bb461a7e1938367026582`;
- `_trigger2.toml`, SHA `aa60d96706c8d52187116e9e614818374b1130ac`;
- `_trigger3.toml`, SHA `0c66ee4958ee6138e2965ef9a7edba76945ea9a9`;
- `_trigger4.toml`, SHA `ddc1c292533267bb84105787b16d0c1a856e1824`;
- `_trigger5.toml`, SHA `76c459816a60f92c902e38796785a1a2e1d0c8ff`;
- `_trigger6.toml`, SHA `9c19f8429d14c4eaf683344bd05dd71b9c3bc69f`;
- `_trigger7.toml`, SHA `12f80d1e2cbeaa7ef34082e0b1f7e2e16c8c86d4`.

Во всех восьми сценариях команда вызывается без аргументов в конце `TriggerScript`. Эти скрипты относятся к последовательностям с камерой, репликами и анимацией игрока; до вызова `removeNpc` сценарий проигрывает небольшую сцену, после чего завершает работу. Во всех восьми файлах `InitScript` содержит `setNpcType.4` и `setCollision.0`, то есть объект инициализируется как NPC типа Item с настроенной коллизией. Это устойчивый паттерн корпуса: временный объект-триггер обслуживает сцену и затем вызывает `removeNpc`.

**Ограничение вывода:** по одному только положению команды в конце скрипта нельзя заключить, удаляет ли оригинальная игра сам объект NPC, отключает связанный триггер, освобождает его слот или выполняет несколько действий. Подтверждено пользовательским наблюдением для `setCollision` выше; отдельного пользовательского подтверждения внутреннего эффекта `removeNpc` пока нет.

Внешняя реализация zzio (commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`):
- `zzre/game/systems/npc/NPCScript.Execute.cs`, обработчик `CmdRemoveNPC`, вызывает `RemoveNPC(entity)` без аргументов.
- `zzre/game/systems/npc/NPCScript.cs`, метод `RemoveNPC`, публикует `UnreserveNextWaypoint`, публикует `GSModDisableTrigger` для индекса trigger текущей сущности и освобождает запись через `recorder.Record(entity).Dispose()`.
- Комментарий непосредственно в методе zzio: `Unused in the original game`. Это замечание автора реимплементации; оно не доказывает, что команда отсутствует или не работает в оригинале, особенно с учётом реальных вызовов в исследуемых TOML.

Таким образом, zzio связывает `removeNpc` с отключением trigger и освобождением записи NPC, но это описание внешней реализации. Оригинальная семантика команды остаётся неустановленной; реальные сценарии показывают лишь её типичное место — конец сценического `TriggerScript`.

### deployNpcAtTrigger — размещение NPC или игрока у триггера

Команда присутствует в реальных скриптах исследовательского корпуса. В общей таблице zzdocs она обозначена именем `deployNpcAtTrigger`, opcode `P`, двумя аргументами; в строковой таблице оригинального EXE встречается вариант имени `deployAtTrigger`.

Примеры:
- `research-temp/scripts/npc/nq0001.toml`, SHA `164f95e40d95e85b30b0525c84c36a5364625369`:
  - в `TriggerScript`: `deployNpcAtTrigger.99.1`;
  - в `UpdateScript`: `deployNpcAtTrigger.59.0`.
- `research-temp/scripts/triggers/_trigger0.toml`, SHA `fd00c05cebce52fbab2555a205eb4b357b09b3b6`:
  - в начале `TriggerScript`: `deployNpcAtTrigger.24.1`.

Внешняя реализация zzio (репозиторий `Helco/zzio`):
- `zzre/game/systems/npc/NPCScript.Execute.cs`, обработчик `CmdDeployNPCAtTrigger`, читает два аргумента: индекс триггера и селектор. При селекторе `0` вызывает `DeployMeAtTrigger`, при `1` — `DeployPlayerAtTrigger`; другие значения ничего не делают.
- `zzre/game/systems/npc/NPCScript.cs`, методы `DeployMeAtTrigger` и `DeployPlayerAtTrigger`, публикуют `CreaturePlaceToTrigger`: в первом случае для текущей NPC-сущности, во втором — для сущности игрока.
- Файл `NPCScript.Execute.cs` в проверенной версии zzio имеет blob SHA `f9463c5d9b2e5496c84a30b7cd90dbbcb76cc312`; `NPCScript.cs` — `8c6062f974a66c2d94befbe042adee61a10e2daa`.

Таким образом, **по zzio** аргументы трактуются как `trigger index, target selector`: `0` — переместить текущего NPC к триггеру, `1` — переместить игрока к триггеру. Это хорошо согласуется с контекстом примеров: `nq0001.toml` размещает самого NPC у триггера 59 в цикле `UpdateScript`, а вызовы с селектором `1` стоят в сценических `TriggerScript` и, по модели zzio, размещают игрока у указанных триггеров.

**Статус для оригинальной игры:** пользователь считает такую трактовку вероятной. Поэтому соответствие `0` — текущий NPC, `1` — игрок фиксируется как вероятная семантика оригинальной игры, согласующаяся с zzio и контекстом реальных вызовов, но пока не как непосредственно подтверждённый факт.**

**Ограничение:** Точная механика перемещения (позиция, ориентация, высота и обработка неподходящего/неактивного триггера) здесь не установлена. Поиск по GitHub Code Search не дал дополнительных TOML-совпадений; это не является доказательством отсутствия других вызовов в полном корпусе.

### startPrelude — инициирование диалога NPC

Команда без аргументов; opcode `E` по таблице zzdocs. В реальных скриптах она обычно вызывается из `UpdateScript` после проверки условия, например близости игрока или состояния триггера:
- `research-temp/scripts/shared/_TradingFaery.toml`, SHA `8c2640c9fdf64688a46968aef0eb278ba5044023`: `ifPlayerIsClose.8` → `startPrelude`;
- `research-temp/scripts/npc/nq0001.toml`, SHA `164f95e40d95e85b30b0525c84c36a5364625369`: `ifTriggerIsActive.13` → `startPrelude`.

**Пользовательское наблюдение:** команда, по всей видимости, заставляет NPC самому первым вступить в диалог с игроком, то есть инициирует разговор со стороны NPC, а не ожидает обычного начала разговора по действию игрока. Формулировка пока предварительная.

Внешняя реализация zzio:
- `zzre/game/systems/npc/NPCScript.Execute.cs` связывает команду `E` с методом `StartPrelude` и возвращает `OpReturn.Pause`;
- `zzre/game/systems/npc/NPCScript.cs`, метод `StartPrelude`, если игровой процесс находится в состоянии `GameFlow.Normal`, публикует `StartDialog(entity, DialogCause.Trigger)`.

Это согласуется с трактовкой команды как запуска диалога по инициативе сценария/NPC. Однако реализация zzio не доказывает идентичный механизм в оригинальном EXE; точные различия между prelude и последующим обычным диалогом пока не установлены.

### idle — перевод NPC в состояние ожидания

Команда без аргументов; opcode `X` по таблице zzdocs. В сводной таблице она описана как установка состояния ожидания NPC.

**Пользовательская оценка:** вероятно, команда заставляет NPC перейти к обычному состоянию/анимации ожидания. Пользователь отдельно отметил, что вспомогательные команды поведения NPC исследовал мало, поэтому это предварительная оценка, а не подтверждённое наблюдение оригинальной игры.

Внешняя реализация zzio:
- `zzre/game/systems/npc/NPCScript.Execute.cs`, обработчик `CmdIdle`, вызывает `Idle(entity)` и возвращает `OpReturn.Pause`;
- `zzre/game/systems/npc/NPCScript.cs`, метод `Idle`, устанавливает `NPCIdle.Default` и `NPCState.Idle`.

Следовательно, в zzio команда переводит NPC в состояние Idle и приостанавливает дальнейшее исполнение текущего скрипта. Это согласуется с предварительной трактовкой, но не подтверждает, что оригинальная игра использует точно такую же внутреннюю реализацию или что idle обязательно соответствует одной конкретной анимации ожидания.

