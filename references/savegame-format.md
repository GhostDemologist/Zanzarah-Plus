# Savegame — структура сохранения (внешний референс)

> **Статус:** внешняя модель формата с частичным подтверждением структуры и сериализации по оригинальному EXE; пользовательские hex-дампы пока не привязаны к исходным путям/именам файлов.  
> **zzdocs:** [Resources / DAT](https://helco.github.io/zzdocs/resources/DAT/) (порядок секций Savegame и описание InventoryCard/InventoryFairy), [Internal / Global variables](https://helco.github.io/zzdocs/internal/GlobalVars/) и [Internal / ZZVersion](https://helco.github.io/zzdocs/internal/ZZVersion/), дата обращения 2026-12-31.  
> **zzio:** [Savegame.cs](https://github.com/Helco/zzio/blob/16a1aa90e818e8b568727f7480d5835c22b5ad35/zzio/Savegame.cs), [ZZVersion.cs](https://github.com/Helco/zzio/blob/16a1aa90e818e8b568727f7480d5835c22b5ad35/zzio/ZZVersion.cs), [InventoryCard.cs](https://github.com/Helco/zzio/blob/16a1aa90e818e8b568727f7480d5835c22b5ad35/zzio/InventoryCard.cs).  
> **Commit zzio:** 16a1aa90e818e8b568727f7480d5835c22b5ad35.

## Назначение и границы

zzio содержит сериализуемую модель zzio.Savegame, включая чтение из BinaryReader/Stream и запись через BinaryWriter. В модели присутствуют версия, имя, время игры, прогресс, позиция/сцена, изменения состояния сцен, инвентарь, счётчики pixies, глобальные переменные и параметр Switch Game.

Это доказывает наличие такой модели в zzio, но само по себе не устанавливает, что все поля, порядок или детали сериализации идентичны оригинальному формату сохранений.

## ZZVersion

Согласно zzdocs, общая структура версии применяется в EXE, сценах и save-файлах. В zzio/ZZVersion.cs она представлена полями:

1. Author — zstring;
2. BuildCountry — int32 enum;
3. BuildType — int32 enum;
4. Unknown1 — uint32;
5. BuildVersion — uint32;
6. Date — zstring;
7. Time — zstring;
8. Year — uint32;
9. Unknown2 — uint32.

ReadNew и Write читают и записывают поля в этом порядке. В enum zzio присутствуют специальные значения ZZIO/ZZIODebug, которых нет среди перечисленных игровых build types на странице zzdocs. Это различие между моделью реимплементации и игровыми значениями.

## Поля Savegame в zzio

| Поле | Тип в модели | Роль по имени или использованию |
|---|---|---|
| version | ZZVersion | структура версии |
| name | string | имя сохранения |
| secondsPlayed | int | время игры в секундах |
| progress | int | прогресс |
| sceneId | int | ID текущей сцены, начальное значение -1 |
| entryId | int | ID точки входа, начальное значение -1 |
| gameState | Dictionary<string, List<IGameStateMod>> | модификации состояния по сценам |
| inventory | List<InventoryCard> | записи инвентаря |
| pixiesHolding | uint | счётчик pixies |
| pixiesCatched | uint | счётчик пойманных pixies |
| globalVars | GlobalVar[49] | глобальные переменные |
| switchGameMinMoves | uint | минимум ходов для Switch Game, default 9999 |

## Порядок чтения в Savegame.ReadNew

В commit zzio 16a1aa90e818e8b568727f7480d5835c22b5ad35 метод ReadNew(BinaryReader) читает:

1. ZZVersion;
2. zstring name;
3. int32 secondsPlayed;
4. int32 progress;
5. uint32 размер location block; ожидается константа 8;
6. int32 sceneId;
7. int32 entryId;
8. uint32 sceneCount;
9. для каждой сцены: zstring sceneName, int32 modCount, затем modCount объектов через IGameStateMod.ReadNew;
10. uint32 itemCount, затем itemCount объектов InventoryCard.ReadNew;
11. uint32 pixiesHolding;
12. uint32 pixiesCatched;
13. int32 число globalVars; ожидается GlobalVar.Count (49);
14. 49 структур GlobalVar, каждая из двух uint32;
15. uint32 switchGameMinMoves.

Метод проверяет размер блока локации и число глобальных переменных; при несовпадении выбрасывает InvalidDataException.

## Важное расхождение ReadNew и Write

В том же файле Savegame.Write(BinaryWriter) после записи ZZVersion и name сразу пишет location block size, sceneId и entryId. Он **не записывает** secondsPlayed и progress, хотя ReadNew читает эти два int32 сразу после name.

Это несоответствие методов чтения и записи в исследуемом commit zzio. Оригинальный EXE writer `0x420AC1` после ZZVersion и name записывает два DWORD: `[root+0x474]`, затем результат `0x425A8C(root+0x264)`, вычисляемый как `sceneStateEntryCount * 100 / 102`. Разбор трёх пользовательских hex-дампов по length-prefixed save name подтверждает семантику и порядок этих полей: `Jani Test Bug` (13 bytes) → secondsPlayed=3130, progress=24; `Amy` (3 bytes) → secondsPlayed=826, progress=6; `Walkthrough` (11 bytes) → secondsPlayed=699, progress=9. Далее во всех трёх случаях идёт location block size=8, затем соответственно sceneId=3011/1243/2420, entryId=0/11/0 и sceneCount=25/7/10. В первых двух дампах байт `0x3A` визуально выглядит как завершающее двоеточие имени, но фактически является младшим байтом DWORD secondsPlayed (`3A 0C 00 00` и `3A 03 00 00`); двоеточие не входит в имя. Это сильное прямое подтверждение того, что первый DWORD соответствует secondsPlayed, несмотря на отдельный string-like callsite `0x42104A` → `0x443B8C` (его роль остаётся необъяснённой и не отменяет согласованную разметку трёх save samples). Второй DWORD соответствует progress-like формуле EXE. Следовательно, пропуск обоих полей в `zzio.Savegame.Write` не соответствует наблюдаемому writer оригинала. Точные исходные имена/пути файлов всё ещё не переданы, поэтому привязка к конкретным `_NNNN.dat` остаётся открытой.

## Сверка схемы DAT из zzdocs

Страница [Resources / DAT](https://helco.github.io/zzdocs/resources/DAT/) описывает последовательность: `ZZVersion`, имя игрока, location block size (8), scene ID, entrance trigger ID, число `GameStateScene`, массив `InventoryCard`, два счётчика pixies, число `GlobalVar` (49), массив `GlobalVar` и `SwitchGameMinTries`. В этой схеме после имени сразу идёт location block; поля `secondsPlayed` и `progress`, присутствующие в `zzio.Savegame.ReadNew`, не перечислены.

Для `InventoryCard` zzdocs подтверждает поля `CardId`, `atIdx`, `dbUID`, `amount`, `isUsed` и type-specific payload. Для Fairy описаны `InventoryFairy` данные, включая level/XP, spell requirements/indices, deck slot, status, current HP и name. Это полезный внешний ориентир для анализа связи inventory Fairy с runtime Fairy registry, но не доказательство, что оригинальный EXE сериализует их именно в таком виде.

**Неразрешённое расхождение:** `zzio.Savegame.ReadNew` читает `secondsPlayed` и `progress`, тогда как страница zzdocs DAT их не указывает; `zzio.Savegame.Write` в исследованном commit также не записывает эти два поля. Пока нет реального оригинального save-файла, нельзя определить, какая схема соответствует конкретной версии игры и является ли расхождение ошибкой/неполнотой zzio или документации.

## Инвентарные записи

InventoryCard.cs задаёт общий порядок чтения InventoryCard:

1. CardId (uint32);
2. atIndex (uint32);
3. dbUID;
4. amount (uint32);
5. isInUse (bool);
6. специфические поля подкласса.

Тип CardId выбирает подкласс: Item → InventoryItem; Spell → InventorySpell; Fairy → InventoryFairy.

Дополнительные данные:
- InventorySpell: usageCounter (uint32), mana (uint32).
- InventoryFairy: levelChangeCount, level, unknown1, unknown2, xpChangeCount, xp; четыре SpellReq по три байта; четыре spellIndices int32; slotIndex int32; status int32 enum; 20 неизвестных байтов; mhpChangeCount; currentMHP; name zstring.

В InventoryFairy отдельно объявлены поля, помеченные в коде как unsaved: maxMHP, moveSpeed, jumpPower, jumpMana, maxJumpMana, criticalHit. Не считать их частью сериализованной записи.

## GlobalVar

В Savegame.cs структура GlobalVar состоит из двух uint32: ChangeCount и Value. Константа Count равна 49. CreateSet() создаёт 49 записей с Value=0 и случайным ChangeCount. Это согласуется с описанием zzdocs о 49 переменных и случайном счётчике изменений, но соответствие оригинальному save-файлу требует независимой проверки.

## Предварительная сверка трёх пользовательских hex-дампов

Пользователь прислал три больших hex-представления файлов, предположительно игровых DAT savegame. Пути и исходные имена файлов не указаны; бинарные вложения и контрольные суммы пока отсутствуют. Поэтому это **наблюдения по переданному hex-тексту**, а не воспроизводимый побайтовый аудит исходных файлов.

В начале каждого дампа видны одинаковые элементы, согласующиеся с внешней схемой ZZVersion: length-prefixed author string `Funatics`, несколько DWORD полей версии, length-prefixed build date/time и год `0x07EA` (2026). Далее видны length-prefixed save names:
- `Jani Test Bug:` — дата `30.12.2026`, время `4:11`;
- `Amy` — дата `31.10.2026`, время `12:46`;
- `Walkthrough` — дата `31.10.2026`, время `11:47`.

Во всех трёх дампах далее присутствует DWORD-последовательность `31 00 00 00` (49), за которой следует длинный повторяющийся участок пар DWORD, а в конце — `0F 27 00 00` (9999). Это **согласуется** с внешней схемой zzdocs/zzio: 49 записей GlobalVar по два uint32 и завершающий SwitchGameMinTries со значением 9999. Однако точные границы массива, число реально прочитанных пар, смещения полей и полная структура предшествующих блоков пока не подтверждены независимым парсером.

Нельзя по одному совпадающему заголовку заключить, что эти файлы совпадают с внутренним root descriptor `..\\Save\\_NNNN.dat`, который EXE записывает через `0x420D1A`. Нужны исходные файлы с именами/путями и SHA-256, затем точная разметка и сравнение с сериализатором `0x420C0C`/registry serializer `0x438306`. Аналогично, наличие в этих дампах GlobalVar-подобного хвоста ещё не подтверждает, что InventoryFairy из zzio полностью совпадает с Fairy payload `0x439AB2`.

## Частичное подтверждение схемы DAT по оригинальному EXE

Статический анализ оригинального `zanthp.1366x768.exe` (SHA-256 `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456`) обнаружил writer `0x420D1A`, который строит путь `..\\Save\\_NNNN.dat`, открывает файл с `CREATE_ALWAYS` и вызывает `0x420AC1` и `0x420C0C`. Сериализатор `0x420C0C` записывает следующие секции в таком порядке:

1. DWORD `8` и 8-byte location block из `root+0x46C`;
2. scene-state collection через `0x425C04`;
3. typed card collection из `root+0x7C` через `0x438306`;
4. два DWORD через `0x42A70F` (счётчики pixies);
5. число `49` и 49 пар DWORD через `0x48D084`;
6. глобальное значение SwitchGameMinTries через `0x443984`; default `9999` устанавливается в `0x4439A3`.

Эта последовательность согласуется с порядком секций DAT из zzdocs. Функция `0x420AC1` записывает prefix: сериализует ZZVersion из `[root+0x08]+0x7244` через `0x4174DB`, затем string по `root+0x60` (save name), DWORD `[root+0x474]` и DWORD, вычисленный `0x425A8C(root+0x264)` как `entryCount * 100 / 102`. Два DWORD после имени: первый `[root+0x474]` по трём пользовательским дампам подтверждён как secondsPlayed (3130, 826 и 699); второй вычисляется как `sceneStateEntryCount * 100 / 102` и совпадает с progress (24, 6 и 9). `0x42104A` использует адрес `[root+0x474]` как `%s`-аргумент в одном initialization/debug context; причина этого альтернативного использования остаётся открытой. Это подтверждает, что оригинальный EXE имеет DAT save path с совместимой последовательностью основных секций и двумя полями после имени. Однако путь содержит префикс `_` (`_NNNN.dat`), а три пользовательских hex-дампа были переданы без исходных имён и путей. Поэтому пока нельзя утверждать, что именно эти три дампа являются файлами, создаваемыми этим конкретным writer.

### Оригинальный EXE: InventoryCard и InventoryFairy

`0x438306` сериализует collection `root+0x7C`. Для каждой записи EXE записывает:
- DWORD `[entry+0x04]` — packed CardId (через `0x498FB0`);
- DWORD из параллельного массива collection `[container+0x14 + index*4]` (структурно соответствует `atIdx` в zzdocs, но имя поля в оригинале отдельно не установлено);
- DWORD `[entry+0x08]`, DWORD `[entry+0x0C]`, BYTE `[entry+0x10]`;
- type-specific payload через virtual slot `+0x18` (`0x48156F`).

Порядок common fields после CardId/atIdx структурно совпадает с `dbUID`, `amount`, boolean `isInUse` из `zzio/InventoryCard.cs`; zzdocs называет этот флаг `isUsed`. Это schema correspondence, а не установленные оригинальные имена полей.

Для Fairy entry vtable `0x5A63E4`, slot `+0x18` ведёт на `0x439AB2`. Она записывает шесть DWORD, четыре 3-byte records (через `0x44B67B`), 16 bytes, два DWORD (включая slot/status-поля), 20 bytes, два DWORD и string. Последовательность/ширины соответствуют `zzio/InventoryCard.cs` → `InventoryFairy.ReadSub/Write` (commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`): levelChangeCount, level, unknown1/2, xpChangeCount, xp; four SpellReq; four spellIndices; slotIndex; status; 20-byte unknown3; mhpChangeCount; currentMHP; name. В EXE это соответственно шесть DWORD `+0x38..+0x4C`, четыре 3-byte records `+0x80..+0x8B`, 16 bytes `+0x18`, slot `+0x7C`, status `+0x68`, unknown3 `+0xB4`, mhpChangeCount/currentMHP `+0x58/+0x5C` и string `+0x8C`. Это очень сильное структурное совпадение; имена полей получены из внешней реализации и не являются оригинальными символами.

Загрузка выполняется через `0x438360`: collection очищается, записи создаются через `0x437E7C`, common/type-specific поля читаются через `0x4815A5`; для CardType 2 с установленным state byte восстанавливается отдельный active-slot object в root+0xC0. Следовательно, сериализуемая `root+0x7C` collection является typed card/inventory collection в этом save path, а не просто UI-only list. При этом статический writer подтверждает только сериализацию текущего содержимого коллекции; полнота owned-Fairy roster зависит от producer/synchronization paths и требует отдельного анализа.

**Образец и проверка:** функции `0x420D1A`, `0x420C0C`, `0x438306`, `0x438360`, `0x48156F`, `0x439AB2`, `0x439B98`, `0x48D084` и `0x443984` проверены в 1366x768 baseline. Сравнение соответствующих code/vtable ranges с vanilla `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) показало byte-identical ranges для всех перечисленных функций и Fairy vtable. Поэтому описанный save serializer не является особенностью BookFix или 1366x768 candidate.

## Неизвестные/требующие проверки поля

- Точная семантика DWORD `[root+0x474]`, который writer сохраняет после имени; `0x42104A` использует его адрес как строковый буфер для `MESSAGE: %s`, тогда как `zzio.Savegame.ReadNew` трактует его как `secondsPlayed`.
- Внутренний формат IGameStateMod и его разновидностей.
- Точная структура UID и поля dbUID в контексте save-файла.
- Значения и семантика unknown1, unknown2, unknown3, mhpChangeCount, levelChangeCount, xpChangeCount.
- Различия региональных и патч-версий.
- Совпадение bool/enum-размеров и выравнивания с сериализацией оригинала.

## Следующий этап независимой проверки

1. Снять копии нескольких оригинальных save-файлов разных стадий прохождения.
2. Сопоставить длины, заголовки и границы блоков с порядком ReadNew.
3. Проверить 49 GlobalVar в конце файла и сравнить счётчики/значения между сохранениями.
4. Проверить InventoryCard для предмета, заклинания и феи.
5. Отдельно исследовать сериализацию gameState/IGameStateMod.
6. Не редактировать исходные save-файлы до получения воспроизводимого round-trip теста на копиях.
