# Фрагменты строковых таблиц скриптовых команд в оригинальном EXE

> **Тип результата:** статическое исследование строк и частичный cross-reference анализ оригинального EXE.  
> **Метод:** точный поиск ASCII-строк, PE section mapping, дизассемблирование отдельных parser/dispatcher paths и проверка call/data flow.  
> **Дата:** исходная инвентаризация 2026-12-29; дополнение 2026-12-31.

## 1. Проверенные образцы

Все пять файлов доступны в текущем исследовательском наборе:

| Файл | SHA-256 |
|---|---|
| `zanthp.exe` | `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc` |
| `zanthp.1366x768_help_tables.exe` | `4213429ce71cb8ecd66e57b07cae76448b7865d98bfa36a417fd6339afbc0919` |
| `zanthp.1366x768_book_fix.exe` | `f5436fa87ec10c1b30a904730f5af0dfc35ae37772c81c568ddedd426503a23c` |
| `zanthp.1366x768_clear.exe` | `35a2131ed68f968bba3e2d48b987eead0e099780180ed1ff5e2d9ac9c12134f5` |
| `zanthp.1366x768.exe` | `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456` |

Все 72 printable ASCII-записи в сегменте A присутствуют по одинаковым file offsets во всех пяти образцах. Четыре короткие строки (`ask`, `goto`, `talk`, `dance`) имеют дополнительные вхождения за пределами сегмента; для остальных записей в проверенных файлах найдено по одному вхождению. Это показывает, что перечисленные сегменты строк не сдвинуты и не изменены в этих пяти образцах.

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

## 3. Сегмент A: имена команд и control-flow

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


## 4. Сегмент B: имена команд и проверок

В другом участке той же секции `.data` найдена дополнительная группа строк. Она включает имена `camera`, `wizform`, `spell`, `fight` и набор условных/инвентарных команд. Не утверждается, что это продолжение того же массива: структура и связи между сегментами пока не восстановлены.

| File Offset | ASCII-строка |
|---:|---|
| 0x1CA3DC | camera |
| 0x1CA3E4 | wizform |
| 0x1CA3EC | spell |
| 0x1CA3F4 | fight |
| 0x1CA3FC | removeNpc |
| 0x1CA408 | tradingCurrency |
| 0x1CA418 | tradingItem |
| 0x1CA424 | tradingSpell |
| 0x1CA434 | tradingWizform |
| 0x1CA444 | ifPlayerHasCards |
| 0x1CA458 | ifPlayerHasSpecials |
| 0x1CA46C | ifTriggerIsActive |
| 0x1CA480 | modifySpeed |
| 0x1CA48C | ifIsWizform |
| 0x1CA498 | deployNpcAtTrigger |
| 0x1CA4AC | ifCloseToWaypoint |
| 0x1CA4C0 | removeWizForms |
| 0x1CA4D0 | ifNpcModifierHasValue |
| 0x1CA4E8 | ifPlayerIsClose |
| 0x1CA4F8 | ifNumberOfNpcsIs |
| 0x1CA50C | ifTriggerIsEnabled |

В этой группе также обнаружена строка `Fatal Script Error!` по FO `0x1CA3C8` непосредственно перед `camera`.

## 5. Связанные диагностические строки

В том же образе найдены строки:
- FO `0x1C9B50`: `spell card id %d, mana id: %d`;
- FO `0x1C9B84`: `spell card id %d, damage id: %d`.

Они могут быть особенно полезны для исследования соответствия полей FBS Spell `Mana` и `Damage` внутренним значениям движка. Сам факт наличия строки не доказывает, что соответствующий лог вызывается в обычной игровой сборке; требуется найти ссылки из кода.


## 6. Первичные code references

После поиска строк выполнен первичный поиск абсолютных указателей на них в оригинальном `zanthp.exe` и дизассемблированы отдельные места из `.text`. Это уже не просто наличие строк: код загружает их адреса и передаёт в процедуры обработки строк.

| Строка | File Offset строки | VA инструкции в .text | RVA / FO инструкции | Наблюдаемая операция |
|---|---:|---:|---:|---|
| modifyWizform | 0x1C59AC | 0x00401911 | 0x00001911 | `mov edi, 0x005C59AC`, затем strlen-подобная функция и буферная процедура |
| modifyWizform | 0x1C59AC | 0x0040E656 | 0x0000E656 | аналогичная передача строки в строковые процедуры |
| modifyWizform | 0x1C59AC | 0x00484E0A | 0x00084E0A | аналогичная передача строки в строковые процедуры |
| setGlobal | 0x1C58D0 | 0x0048502C | 0x0008502C | `mov edi, 0x005C58D0`, затем strlen-подобная функция и буферная процедура |
| beginIf_globalHasValue | 0x1C58B8 | 0x00485056 | 0x00085056 | `mov edi, 0x005C58B8`, затем strlen-подобная функция и буферная процедура |

Пример последовательности для `setGlobal` в VA `0x0048502C`:

```asm
mov edi, 0x005C58D0       ; pointer to "setGlobal"
push edi
call 0x00533FF0          ; null-terminated string length routine
pop ecx
push eax                 ; length
push edi                 ; string pointer
mov ecx, ebx
call 0x00401267          ; append/copy into object buffer
```

В дизассемблировании `0x533FF0` выполняет поиск нулевого байта и возвращает длину строки — это strlen-подобная процедура. `0x401267` получает указатель и длину, проверяет/расширяет буфер и вызывает `0x5341D0`, чья реализация содержит копирование блоками (`rep movs`) — это буферная операция. Пока корректно говорить, что код использует эти имена при построении/заполнении строковых объектов. Нельзя пока утверждать, что это непосредственно таблица opcode → handler или что конкретная строка вызывает соответствующий обработчик.

**Практический результат:** строки `setGlobal` и `beginIf_globalHasValue` имеют найденные code references в оригинальном EXE. Это даёт конкретные точки входа для дальнейшего восстановления общей регистрации команд и обработки global variables.

## 7. Что это подтверждает

Подтверждено непосредственно в бинарнике:
- оригинальный `zanthp.exe` содержит строки имён скриптовых команд и условных команд;
- присутствуют `modifyWizform`, `defaultWizForm`, `defaultDeck`, `setGlobal`, `beginIf_globalHasValue`, `playInArena`, `beginIf_triggerIsEnabled` и другие имена;
- те же строки и offsets присутствуют во всех четырёх предоставленных модифицированных образцах.

Это сильная опорная точка для анализа скриптового движка: термины zzdocs можно использовать для поиска строковой таблицы оригинального EXE, а затем устанавливать связи с диспетчером команд.

## 8. Что пока НЕ подтверждено

- Строковая таблица сама по себе не доказывает, что каждый элемент используется в активном исполнении.
- По одному наличию строки нельзя установить opcode, число/тип аргументов, контекст реализации или поведение команды.
- Порядок строк не является доказательством порядка opcode.
- Cross-reference по указателям на строки ещё не исследован: обнаруженные многочисленные указатели могут принадлежать разным таблицам/структурам.
- Не установлено, какие команды относятся к NPC Init/Update, Item Use, NPC Trigger/Victory/Defeat или общему control flow.

## 9. Важные сопоставления с zzdocs/zzio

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

## 10. Следующие шаги

1. Найти все ссылки на адреса строковой таблицы в .text и определить, какие структуры используют эти имена.
2. Найти функцию, которая сопоставляет длинные имена с однобуквенными opcode.
3. Сопоставить opcode с `RawInstruction` и конкретными обработчиками из zzio, не предполагая идентичности заранее.
4. Найти диспетчеризацию реализации по контексту: NPC Init/Update, Item Use, NPC Trigger/Victory/Defeat.
5. Для `beginIf_globalHasValue` и `setGlobal` отдельно восстановить количество аргументов, индексы глобальных переменных, операции чтения/записи и формат сохранения.
6. Сверить команды с реальными скриптами в FBS и воспроизводимыми игровыми сценариями.



## 11. Частичный cross-reference анализ command-like strings и event-state dispatcher (2026-12-31)

Дополнительно исследованы отдельные строки из другого участка .data и связанный parser path. Эти сведения относятся к внутреннему command/event parser; **не считать их автоматически командами FBS05 или opcode из внешнего каталога zzdocs**.

### 11.1 Строка "load"

- VA строки: 0x005CC53C.
- В parser function 0x004A2CCB адрес строки передаётся в string-compare helper 0x00416E2E (call site около 0x004A3770–0x004A3780).
- При совпадении ветвь 0x004A3784–0x004A3799:
  1. получает ECX = outer+0x7320;
  2. вызывает 0x00420EAD;
  3. вызывает 0x00421073 с value из ESI.

0x00421073 записывает DWORD в [object+0x284]. В данном call site object = outer+0x7320. ESI получен ранее из helper 0x004A40D5, который ищет байт из одного string object в другом и возвращает позицию/offset. Это не доказанный integer parser; семантика ESI и конкретное значение при исполнении не установлены.

### 11.2 Строка "exit"

- VA строки: 0x005C5B00.
- В parser function 0x004A2CCB строка сравнивается через 0x004784D6 (call site 0x004A2EFD–0x004A2F0E).
- Если event object существует, ветвь 0x004A2F12–0x004A2F38 вызывает 0x004A5CD3 с literal value 4 и выходит на epilogue.

Следовательно, в этом конкретном parser branch "exit" устанавливает state code 4. Она не устанавливает 16. Call site 0x004A3B04 вызывает virtual slot +4 = 0x00413587 (false-return stub), а не dispatcher 0x004A98C2.

### 11.3 Связь с event dispatcher

Event object constructor 0x004A973D получает три указателя от outer:
- arg1 = outer+0x77AC;
- arg2 = outer+0x7320;
- arg3 = outer+0x77E8.

Base initializer 0x004A5BA9 сохраняет arg2 в eventObject+0x08, arg1 в +0x0C, arg3 — отдельно в +0x2FC. Поэтому dispatch method 0x004A98C2 читает state field [outer+0x7320+0x284] через getter 0x0042106C. Outer+0x7320 — embedded object с vtable 0x005A5DC0, constructor 0x0041E99D и destructor 0x0041ED58.

При state code 16 dispatch method выбирает handler 0x004ADEB1, который активирует Book child state 6 и вызывает Book content helper 0x004629CA. Это подтверждает downstream mapping, но **не устанавливает**, какая именно команда/входные данные записывают value 15.

### 11.4 Ограничения и следующие проверки

- Среди просмотренных direct calls 0x004A5CD3 не найден immediate argument 0x0F. Immediate 0x15 в одном call site — hex 0x15 = decimal 21, не decimal 15.
- Ветвь "load" передаёт динамический ESI в [outer+0x7320+0x284], но без понимания ESI нельзя утверждать, что именно она формирует code 15.
- Строки "load"/"exit" и данный dispatcher не отождествляются с FBS05 one-character opcodes: требуется отдельное восстановление grammar and producer chain.
- Нужны caller/producer analysis для 0x004A2CCB, всех register-value setters, а также runtime sample для фактических значений ESI и payload fields.

### 11.5 Сверка образцов

Диапазоны кода, участвующие в этой цепочке, побайтно совпадают между BookFix image (SHA-256 f5436fa87ec10c1b30a904730f5af0dfc35ae37772c81c568ddedd426503a23c) и baseline 1366x768 image (SHA-256 b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456). Это означает, что parser/dispatcher findings относятся к общей исходной логике этих образцов, а не к добавленному BookFix code.


### Дополнение к section 11: точный dispatch index и payload producer

Уточнение по jump table 0x004A98C2: table entry 16 (не 15) указывает на block 0x004A9976 → 0x004ADEB1. Entry 15 ведёт к 0x004A990D → 0x004AADC9.

В 0x004AE523 branch for input type/tag 17 устанавливает state code 16 через 0x004A5CD3 и копирует input fields +0x08/+0x04/+0x0C в eventObject +0x28/+0x2C/+0x30 соответственно. Эти поля затем читаются Book handler 0x004ADEB1. Entry 0x004AE523 не имеет найденного прямого static xref; reachability остаётся открытой.

Коррекция vtable: event object vtable 0x005A7888 slot +4 = 0x00413587 (возвращает false), slot +8 = 0x004A98C2 (state-code dispatcher). Поэтому call site 0x004A3B10 с CALL [EAX+4] не является вызовом dispatcher.


### Дополнение: реальный вызов state-code dispatcher из outer update

Call path 0x004A98C2 подтверждён через parent update:
- 0x004A3E5F вызывается из 0x0040340B;
- в конце 0x004A3E5F вызывает 0x004A3D6B(this, ESI) на 0x004A4099;
- 0x004A3D6B проверяет [parent+0x7860] и при ненулевом event object вызывает virtual slot +8;
- vtable 0x005A7888 slot +8 = 0x004A98C2, state-code dispatcher.

До этого dispatcher outer update вызывает vtable slot +0 у embedded objects parent+0x7320, +0x77AC и +0x77E8. Последний — отдельный callback manager (vtable 0x005A7840), update method 0x0058C443 проходит две callback collections (+0x2C..+0x30 и +0x3C..+0x40, stride 0x14) и вызывает virtual +0 каждого entry. Точная связь callback entries с Book activation code16 пока не установлена.

Таблица 0x004A98C2 проверена по DWORD entries: index 16 → 0x004A9976 → 0x004ADEB1; index 15 → 0x004A990D → 0x004AADC9. Поэтому Book handler однозначно относится к state code 16.

Функция 0x004AE523 содержит branch input tag 17, который устанавливает state code 16 и копирует input+8/+4/+0C в event payload +0x28/+0x2C/+0x30. Прямой static caller/registration для 0x004AE523 пока не найден; это кандидатный writer path, reachability остаётся открытой.
