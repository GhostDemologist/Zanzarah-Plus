# Таблица имён скриптовых команд в оригинальном EXE

> **Тип результата:** статическое исследование строк оригинального EXE.  
> **Метод:** точный поиск ASCII-строк в бинарных файлах; проверка PE-секций через `file` и `objdump -h/-p`. Дизассемблирование обработчиков и cross-reference анализ в рамках этого отчёта ещё не выполнены.  
> **Дата:** 2026-12-29.

## 1. Проверенные образцы

Все пять файлов доступны в текущем исследовательском наборе:

| Файл | SHA-256 |
|---|---|
| `zanthp.exe` | `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc` |
| `zanthp.1366x768_help_tables.exe` | `4213429ce71cb8ecd66e57b07cae76448b7865d98bfa36a417fd6339afbc0919` |
| `zanthp.1366x768_book_fix.exe` | `f5436fa87ec10c1b30a904730f5af0dfc35ae37772c81c568ddedd426503a23c` |
| `zanthp.1366x768_clear.exe` | `35a2131ed68f968bba3e2d48b987eead0e099780180ed1ff5e2d9ac9c12134f5` |
| `zanthp.1366x768.exe` | `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456` |

Во всех пяти образцах перечисленные ниже строки найдены ровно по одному разу и по одинаковым file offsets. Это показывает, что данный участок строковой таблицы не изменён в этих пяти образцах.

## 2. Расположение

PE32, Intel i386, ImageBase `0x00400000`.

Секция:
- имя: `.data`;
- VirtualAddress: `0x005C3000`;
- RVA: `0x001C3000`;
- PointerToRawData / File Offset: `0x001C3000`.

Для рассматриваемых строк file offset совпадает с RVA, но VA отличается на ImageBase:
`VA = 0x00400000 + RVA`.

Пример: строка `modifyWizform`:
- File Offset: `0x001C59AC`;
- RVA: `0x001C59AC`;
- VA: `0x005C59AC`.

## 3. Найденные строки и адреса

Адреса указаны как file offset; для этих строк RVA совпадает с FO.

| File Offset | ASCII-строка |
|---:|---|
| 0x1C5604 | givePlayerPresent |
| 0x1C5618 | deploySound |
| 0x1C5624 | playAmyVoice |
| 0x1C5634 | createDynamicModel |
| 0x1C5648 | playPlayerAnimation |
| 0x1C565C | modifyEffect |
| 0x1C566C | subGame |
| 0x1C5674 | defaultDeck |
| 0x1C5680 | endGame |
| 0x1C5688 | unlockDoor |
| 0x1C5694 | removeBehaviour |
| 0x1C56A4 | evolveWizform |
| 0x1C56B4 | createSceneObjects |
| 0x1C56C8 | endActorEffect |
| 0x1C56D8 | startActorEffect |
| 0x1C56EC | playInArena |
| 0x1C56F8 | playSound |
| 0x1C5704 | beginIf_triggerIsEnabled |
| 0x1C5720 | lookAtTrigger |
| 0x1C5730 | revive |
| 0x1C5738 | removeNpcAtTrigger |
| 0x1C574C | playVideo |
| 0x1C5758 | createDynamicItems |
| 0x1C576C | tradeWizform |
| 0x1C577C | setCollision |
| 0x1C578C | setTalkLabels |
| 0x1C579C | startEffect |
| 0x1C57A8 | beginIf_numberOfNpcsIs |
| 0x1C57C0 | beginIf_playerIsClose |
| 0x1C57D8 | idle |
| 0x1C57E0 | defaultWizForm |
| 0x1C57F0 | setNpcModifier |
| 0x1C5800 | beginIf_npcModifierHasValue |
| 0x1C581C | removeWizFormsFromPool |
| 0x1C5834 | beginIf_closeToWaypoint |
| 0x1C584C | gotoLabelByRandom |
| 0x1C5860 | delay |
| 0x1C5868 | deployAtTrigger |
| 0x1C5878 | setNpcType |
| 0x1C5884 | chafferWizForms |
| 0x1C5894 | ask |
| 0x1C5898 | goToRandomLabel |
| 0x1C58A8 | goto |
| 0x1C58B0 | talk |
| 0x1C58B8 | beginIf_globalHasValue |
| 0x1C58D0 | setGlobal |
| 0x1C58DC | dance |
| 0x1C58E4 | npcWizFormEscapes |
| 0x1C58F8 | startPrelude |
| 0x1C5908 | beginIf_isWizform |
| 0x1C591C | setModel |
| 0x1C5928 | setupGambling |
| 0x1C5938 | playAnimation |
| 0x1C5948 | beginIf_playerHasSpecials |
| 0x1C5964 | movementSpeed |
| 0x1C5974 | modifyTrigger |
| 0x1C5984 | beginIf_triggerIsActive |
| 0x1C599C | lockUserInput |
| 0x1C59AC | modifyWizform |
| 0x1C59BC | moveSystem |
| 0x1C59C8 | removePlayerCards |
| 0x1C59DC | else |
| 0x1C59E4 | endIf |
| 0x1C59EC | beginIf_playerHasCards |
| 0x1C5A04 | trading_Currency |
| 0x1C5A18 | trading_Wizform |
| 0x1C5A28 | trading_Spell |
| 0x1C5A38 | trading_Item |
| 0x1C5A48 | givePlayerCards |
| 0x1C5A58 | killPlayer |
| 0x1C5A64 | doNotUseThisCommand! |

## 4. Что это подтверждает

Подтверждено непосредственно в бинарнике:
- оригинальный `zanthp.exe` содержит строки имён скриптовых команд и условных команд;
- присутствуют `modifyWizform`, `defaultWizForm`, `defaultDeck`, `setGlobal`, `beginIf_globalHasValue`, `playInArena`, `beginIf_triggerIsEnabled` и другие имена;
- те же строки и offsets присутствуют во всех четырёх предоставленных модифицированных образцах.

Это сильная опорная точка для анализа скриптового движка: термины zzdocs можно использовать для поиска строковой таблицы оригинального EXE, а затем устанавливать связи с диспетчером команд.

## 5. Что пока НЕ подтверждено

- Строковая таблица сама по себе не доказывает, что каждый элемент используется в активном исполнении.
- По одному наличию строки нельзя установить opcode, число/тип аргументов, контекст реализации или поведение команды.
- Порядок строк не является доказательством порядка opcode.
- Cross-reference по указателям на строки ещё не исследован: обнаруженные многочисленные указатели могут принадлежать разным таблицам/структурам.
- Не установлено, какие команды относятся к NPC Init/Update, Item Use, NPC Trigger/Victory/Defeat или общему control flow.

## 6. Важные сопоставления с zzdocs/zzio

| Оригинальная строка | zzdocs / zzio | Примечание |
|---|---|---|
| beginIf_globalHasValue | beginIf_global / `I` в BaseScript | В оригинале полное имя длиннее, чем сокращённое обозначение в обзоре zzdocs |
| setGlobal | `H` в BaseScript | Строка присутствует, но zzio BaseScript помечает реализацию как TODO |
| modifyWizform | `ItemRow.Script`, Implementation 2 | В zzio найден парсер ItemRow.Script, но отдельный полноценный Item Use executor в этом срезе не обнаружен |
| defaultWizForm | `W` / `DefaultWizform` в NPCScript | Различается капитализация Form/form |
| defaultDeck | `n` / `DefaultDeck` в NPCScript | Внешний ориентир для групп колод |
| playInArena | `f` в DialogScript | Команда останавливает выполнение до продолжения |
| removeBehaviour | `removeBehavior` в zzdocs | Различие написания; оригинальная строка использует британское Behaviour |
| deployAtTrigger | `deployNpcAtTrigger` в zzdocs | Оригинальная строка короче/иначе названа |

## 7. Следующие шаги

1. Найти все ссылки на адреса строковой таблицы в .text и определить, какие структуры используют эти имена.
2. Найти функцию, которая сопоставляет длинные имена с однобуквенными opcode.
3. Сопоставить opcode с `RawInstruction` и конкретными обработчиками из zzio, не предполагая идентичности заранее.
4. Найти диспетчеризацию реализации по контексту: NPC Init/Update, Item Use, NPC Trigger/Victory/Defeat.
5. Для `beginIf_globalHasValue` и `setGlobal` отдельно восстановить количество аргументов, индексы глобальных переменных, операции чтения/записи и формат сохранения.
6. Сверить команды с реальными скриптами в FBS и воспроизводимыми игровыми сценариями.

