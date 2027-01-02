# Оригинальная Fairy Book: модель данных, UI и взаимодействия

**Состояние сводки:** 2026-12-31  
**Тип материала:** профильная сводка результатов статического анализа оригинального EXE.  
**Не является:** описанием реализации BookFix/ZBook, полной спецификацией всех пользовательских действий или отчётом о runtime-тестировании.

## 1. Назначение и границы

Документ описывает оригинальную игровую Fairy Book: как родительский экран регистрирует Fairy UI entries, как Book строит собственный список, как идентифицирует фею в сетке и передаёт выбор панели подробностей, а также как связана отметка активной феи с отдельной системой пяти слотов.

Уникальная реализация постраничной навигации, hooks, INI, секции .zbook и управления дополнительными ресурсами относится к отдельной модификации [BookFix / ZBook](../../modifications/other/book-fix-zbook.md). Здесь описываются только исходные механизмы Fairy Book, которые ZBook использует как основу.

## 2. Образцы и происхождение результатов

Основной проход по оригинальным root-screen registry и generic UI entries выполнен по `zanthp.exe` и `zanthp.1366x768.exe`; базовый 1366x768-образец имеет SHA-256 `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456`. Выводы ниже относятся к оригинальному коду, а не к добавленной реализации ZBook. Для отдельных диапазонов выполнялось побайтовое сравнение с BookFix-образцом, чтобы проверить, что исследуемые оригинальные функции там не изменены; сама модификация и её hooks описаны отдельно.

Источники утверждений разделяются так:

- **Оригинальный EXE:** дизассемблирование функций, поля объектов, call paths, ветвления и lifecycle.
- **Raw FBS01:** фактические записи Fairy и значения CardId; структура ресурса и идентификаторные связи сверяются с [аудитом исходных FBS](../../../references/fbs-original-resource-audit.md) и [описанием Fairy/XP](level-xp-and-fairy-roster.md).
- **Пользовательские подтверждения:** визуальные роли отдельных ресурсов и смысл Book overlay, отмеченные ниже отдельно.
- **Внешний референс:** конкретные определения из zzio используются только для сопоставления. Они не доказывают идентичность реализации оригинала; см. [реестр внешних источников](../../../references/zzio.md).

Runtime-проверка полного набора сценариев не проводилась. Статически прослеженный путь не следует автоматически считать доказательством всех игровых условий, при которых этот путь вызывается.

## 3. Родительский экран и владение объектами

### 3.1. Два разных дочерних компонента

Родительский компонент содержит как минимум три отдельных дочерних объекта:

- Root-screen host — объект по parent+0x1C, constructor `0x462F61`, собственная vtable `0x5A6E3C`; его embedded subobject по host+0xB4 получает vtable `0x5A6CF0`.
- Fairy-slot/preview component — объект по parent+0x60, constructor `0x47093C`, vtable `0x5A6EFC`.
- Fairy Book — отдельный объект по parent+0x64, constructor `0x46FC48`, vtable `0x5A6ED0`.

Конструкторы root-screen host и Fairy Book вызываются одним parent constructor (`0x42697F` и `0x4268D7`) с одинаковым первым stack argument EDI — указателем на root-screen instance. Общий base constructor `0x4430FF` сохраняет этот аргумент в объекте `+0x0C` (`0x443126`), поэтому `[host+0x0C]` и `[Book+0x0C]` указывают именно на root screen. Embedded host+0xB4 reconciliation method `0x46D282` и Book-visible registry `[Book+0x0C]+0x7C` тем самым используют один и тот же rootScreen+0x7C collection. Context wrapper хранится отдельно по rootScreen+0x08. При этом host+0xB4 и Book+0xB4 — разные subobjects с разными constructors/vtables.

Все три объекта имеют отдельные поля, функции и lifecycle. Компонент parent+0x60 управляет взаимодействием с активными слотами и коллекцией root+0xC0; Book по parent+0x64 отображает состояние Fairy entries, но не владеет этой системой слотов.

### 3.2. Две коллекции root screen

У root screen различаются две коллекции:

- root+0x7C — owning InventoryCard collection UI entries разных типов. Это не Fairy-only массив; он сериализуется в DAT и используется Book grid.
- root+0xC0 — отдельная owning collection ёмкостью пять связанных объектов активных Fairy slots.

Book сохраняет root-screen pointer в [Book+0x0C] и при построении локального списка читает registry [Book+0x0C]+0x7C, то есть rootScreen+0x7C.

### 3.3. Объект Book и его локальный список

Основные поля Book:

| Поле | Установленная роль |
|---|---|
| Book+0x0C | root screen context |
| Book+0x164 | details child |
| Book+0x170 | локальный список указателей на Fairy UI entries |
| Book+0x194 | выбранный globalIndex |
| Book+0x198 | convenience pointer на отдельный state child |

Book manager по Book+0x1C владеет шестью дочерними объектами: пять tagged children с IDs 0x6100, 0x6101, 0x6102, 0x6103, 0x6204 и отдельным state child с tag 0. Объект Book+0x198 — отдельная heap allocation, принадлежащая manager, а не embedded substructure.

Book main object constructor `0x46FC48` first calls shared base constructor `0x4430FF`, which initializes the base UI context and component-manager field `+0x1C` and temporarily installs base vtable `0x005A64C0`. The derived Book constructor then installs final vtable `0x005A6ED0`; its slot 0 is input/event method `0x470460`, and slot `+0x04` is method `0x470506`. Generic dispatch helpers `0x4431D7` and `0x4431FA` use the final vtable of the object passed in ECX, not a fixed wrapper vtable.

Список по Book+0x170 — **не владеющий** список указателей на уже зарегистрированные Fairy UI entries. Book находит entries в root registry, но не создаёт и не удаляет их в процессе обычного построения списка.

## 4. Fairy UI entry и идентификаторы

### 4.1. Не смешивать типы registry objects

Root registry содержит несколько классов entries. В частности:

- 0x437EC1 создаёт Fairy UI entry размером 0xD4 через constructor 0x438B66; vtable 0x5A63E4.
- 0x437FC2 создаёт другой generic wrapper размером 0x18 через 0x481375; vtable 0x5A7444.
- 0x437F43 создаёт ещё один вариант размером 0x20.

Book Fairy grid использует 0xD4-byte Fairy UI entries, а не 0x18-byte generic wrapper. Поэтому поля и lifecycle этих типов нельзя объединять в одну структуру.

### 4.2. Поля Fairy UI entry

Для 0xD4-byte Fairy UI entry установлено:

| Поле | Роль | Уверенность / ограничение |
|---|---|---|
| +0x04 | полный packed CardId raw | подтверждено оригинальным EXE |
| +0x08 | UID-style key для global-map lookup | роль ключа подтверждена; отождествление с конкретным raw FairyRow UID — высокая уверенность, но runtime equality descriptor value не наблюдалось |
| +0x0C | registry reference/count field | подтверждено helper-ами add/remove |
| +0x10 | отдельный runtime state flag | для Fairy entries state 1 связан с активным слотом |
| +0x14 | non-owning pointer на разрешённый Fairy record | подтверждено constructor/getter/destructor path |
| +0x7C | active-slot index либо -1 | подтверждено setter/clear path |

Constructor 0x438B66 строит packed CardId из CardType 2 и переданного 16-bit EntityId, затем разрешает Fairy record по property index 3. Полный CardId сохраняется в +0x04, а указатель на record — в +0x14. Destructor не освобождает этот record pointer: он не владеет глобальными данными FairyRow.

### 4.3. CardId и Book globalIndex

Book использует **Fairy CardId.EntityId** как globalIndex сетки. Это не UID строки FairyRow и не порядковый номер элемента в локальном списке.

Установленная цепочка:

1. Book initializer 0x43870E перечисляет глобальные Fairy records.
2. Helper 0x492980 читает property index 3 и записывает полный DWORD CardId в переданный out DWORD.
3. 0x4381D1 сравнивает содержимое этого DWORD с [entry+0x04] у объектов root registry и возвращает первый совпавший entry.
4. Book добавляет найденный entry pointer в локальный список.
5. В draw path Book снова извлекает CardId и использует его старший WORD как globalIndex.
6. Hit-test сравнивает EntityId с WORD [entry+0x06], то есть со старшим WORD сохранённого CardId.

Raw FBS01 sample содержит 79 Fairy records с EntityId 0–76, 140 и 141. Структура CardId из pinned zzio/primitives/CardId.cs согласуется с извлечением старшего WORD как EntityId, но внешняя реализация служит только cross-check: вывод о том, какую часть CardId использует Book, подтверждается оригинальным EXE и raw FBS01. Полный разбор диапазона и ограничений данных находится в [документе по Fairy roster](level-xp-and-fairy-roster.md).

### 4.4. Кто создаёт Fairy UI entries

Подтверждены два разных механизма пополнения/восстановления root registry.

**A. Test-layout bootstrap for OWN/OTHER Wizardforms (`0x42301C`)**

- Registration block `0x449CE4–0x44B7D0` calls `0x58A535` for 60 named variables. The names are stored in `.data` around VA `0x005C9170–0x005C9560`: five `OWN_WIZFORM_n` groups and five `OTHER_WIZFORM_n` groups, each with `ID`, `LEVEL`, `FIRST_ATTACK_SPELL`, `SECOND_ATTACK_SPELL`, `FIRST_SUPPORT_SPELL`, and `SECOND_SUPPORT_SPELL`.
- The 60 small registration wrappers (first `0x449D04`, then `0x449D47` at `0x43`-byte intervals, last `0x44AC75`) appear contiguously as function pointers in `.data` table VA `0x005C3258–0x005C3344` (60 DWORDs). This is consistent with a static-initializer callback table; the runtime dispatcher for that table has not yet been traced.
- Each CVar object has its pointer-to-runtime-float in `[CVarObject+0x04]`. Constructor `0x58A535` resolves/creates the named variable through `0x58A81C`, stores the returned pointer at `+0x04`, and writes the default value when creating a new variable. `0x58A81C` uses manager/helper chain `0x58B170` → `0x58B05F`; the same manager is populated by the config loader `0x58A67D` → `0x58B75E`/`0x41893C` → `0x418C88` → parser `0x58AA30` → insertion helper `0x58AFB2`. The `WizForm` + `*` request is issued by `0x44ACB8`; the user-supplied sample now confirms a matching file and all 60 variable names/values, while actual runtime opening and callback execution order relative to the 60 registration wrappers remain unconfirmed. Thus the previous direct absolute-write scan missed the generic indirect `this+0x04` CVar assignment.
- `0x58B170` lazily creates/returns the singleton manager at global `0x00619958`; `0x58B05F` performs a name lookup in its tree/map through `0x58B51F` and string comparison helper `0x4178F5`. `0x58A81C` returns the value-storage address at node `+0x1C`; `0x42301C` reads the float at that address and converts it to integer.
- A direct setter exists at `0x58A9CA`: it resolves the named CVar, parses the supplied text through `0x545CA9`/`0x592D62`, and writes the resulting float to the value storage. Its only direct `.text` caller found is the console-command handler's `set` branch at `0x4A3AF8`, selected by command string `set` at VA `0x005CC4D4`. This proves a console route for setting CVar values, but not that it is the only writer or the startup source of the OWN/OTHER values.
- A separate config-file loading path is present. `0x58A67D` uses its first argument to construct a configuration filename with the `.cfg` extension object at VA `0x005ED2B8` (visible `.cfg` bytes begin at `0x005ED2BA`), then passes the filename and second argument to file-object constructor `0x58B75E` → `0x41893C`. `0x418C88` validates/opens the resulting path; on success, the loaded buffer is passed to parser `0x58AA30`, which inserts parsed name/value records into the same manager via `0x58AFB2` → `0x58B170`. The file-loader error format at VA `0x005ED29C` is `Can't find config-file %s`.
- Crucially, caller `0x44ACB8–0x44AD57` invokes `0x58A67D` with first argument `WizForm` (string VA `0x005C98C8`) and second argument `*` (string VA `0x005C7464`). This establishes a static load request for the `WizForm` configuration namespace with wildcard selector. The loader's extension-handling code references the `.cfg` string/object at VA `0x005ED2B8` (the visible bytes `.cfg` begin at `0x005ED2BA`). This supports interpreting the request as a `WizForm.cfg` load. The user has supplied a matching `wizform.cfg` sample; the static trace still does not prove that this exact file was opened in the runtime session associated with the reported test. **User-confirmed scope:** this configuration is a test layout for the player's and opponent's Fairies; it is not evidence for the ordinary player-owned Fairy inventory or the normal Fairy Book population path. The archive contains two activation descriptions for the same named/size-matched wizform.cfg sample: an earlier user report says it is used by the -duelstart launch parameter supplied through the game shortcut (conversation Zanzarah 2, message 714fac76-c64f-48c3-8c20-3dcec349fd6c), while a later description refers to activation through a special console command. It is not yet established whether these are two routes into the same test subsystem or separate entry points; do not silently collapse them into one mechanism. The user also reports that the game exits/crashes after the battle in this test flow; this is a gameplay observation, not yet a traced cause.
- **Uploaded sample validation:** the user supplied `wizform.cfg` (2,235 bytes; SHA-256 `e74cdb6a8faba0656e87c606193dbe6b1a8665b04711609ab2a43ef168d4bf19`). Decoding it according to the external [zzdocs CFG variable format](https://helco.github.io/zzdocs/resources/CFG/CFG_Vars/) yields exactly 60 variables, and every decoded name matches one of the 60 CVar registrations listed above. The stored 16-byte digest `0e68039fe673c2c36813c5ef5b460cc4` exactly equals MD5 of the variable array from file offset `0x19` to EOF. The preceding 3-byte header is `8C FD 12` (meaning unknown); the initial unnamed CfgValue is float `10002.25`, empty string, trailing byte `FF` (meaning unknown). Each variable name is XOR-decoded with `0x75`; all 60 values are float32, all string lengths are zero, all name terminators are zero, and all value trailing bytes are `01`. The table below records the actual numeric values from this uploaded sample; values are not interpreted as proof of a normal inventory format.
+
+| Test side / slot | Fairy ID | Level | Attack 1 | Attack 2 | Support 1 | Support 2 |
+|---|---:|---:|---:|---:|---:|---:|
+| OTHER 1 | 46 | 59 | 20 | -1 | 61 | -1 |
+| OTHER 2 | 47 | 59 | 36 | -1 | 66 | -1 |
+| OTHER 3 | 48 | 0 | 39 | -1 | 84 | -1 |
+| OTHER 4 | 49 | 0 | 36 | -1 | 85 | -1 |
+| OTHER 5 | 60 | 0 | 24 | -1 | 70 | -1 |
+| OWN 1 | 69 | 50 | 41 | 1 | 60 | 61 |
+| OWN 2 | 70 | 50 | 5 | 6 | 65 | 60 |
+| OWN 3 | 71 | 50 | 30 | 31 | 90 | 91 |
+| OWN 4 | 72 | 50 | 25 | 26 | 85 | 96 |
+| OWN 5 | 73 | 50 | 10 | 11 | 70 | 71 |
+
+- **Evidence boundary:** this confirms that the supplied file is structurally consistent with the zzdocs CFG description and contains the exact OWN/OTHER CVar names expected by the EXE bootstrap. The format description is external reimplementation documentation, not proof of identical parser implementation in the original EXE; the EXE's static load request and parser path are independent evidence. No dynamic file-open trace was performed, and the post-battle crash reported for this test flow remains unexplained.
- Other direct callers of `0x58A67D` include `0x49D9FA` (first argument `DEBUG_AI`, second `*`) and `0x4B4B45` (runtime-built first/second arguments); these show the loader is shared, but their domains are not needed to establish the Wizardform configuration path.
- Entry stub `0x449CE4` sets `ECX=0x005F8A28` and tail-jumps to `0x44ACB8`, the method containing the `WizForm` load call. This ties the loader invocation to a global object in the same data region as the OWN Wizardform CVar wrappers; it does not by itself establish the relative execution order of all global registration callbacks.
- The initializer pointer table around VA `0x005C3250` contains `0x00449CDA` at `0x005C3254`, followed by the first CVar registration callback `0x00449D04` at `0x005C3258`; the remaining 60 registration callbacks occupy the documented range through `0x005C3344`. This is a confirmed table-order observation. The table dispatcher was not traced here, so actual callback execution order is not promoted to a confirmed runtime fact; if it walks the table in ascending order, the `WizForm` load callback precedes the 60 CVar registration callbacks.
- Direct `.text` call inventory for manager insertion helper `0x58AFB2` found two call sites: `0x58A7AD` from `0x58A755` (the create/default path used by CVar constructor `0x58A535`) and `0x58ABFE` from parser `0x58AA30`. Direct `.text` call inventory for value setter `0x58A9CA` found the console `set` branch at `0x4A3AF8`. This accounts for the observed direct insertion/update routes, but does not exclude indirect calls or writes through a resolved value pointer.
- Byte-for-byte comparison between vanilla `zanthp.exe` and the 1366x768 baseline confirms identical code/data for `0x58A67D–0x58A754`, `0x58AA30–0x58AC6A`, `0x58B75E–0x58B77A`, `0x41893C–0x41897A`, `0x418C88–0x418CDC`, `0x44ACB8–0x44AD56`, `0x449CE4–0x449CE9`, `0x58AFB2–0x58B05C`, `0x58A535–0x58A5ED`, and strings at `0x005C98C8`/`0x005ED29C–0x005ED2BF`. Thus the identified config-loading and CVar manager path is unchanged between these two samples.
- The EXE also contains a `game.cfg`/`..\\configs` path (`0x005C68E8`/`0x005C72C0`) and a separate parser around `0x4167D7–0x41738F` using keys `ConfigInput`, `ConfigInputOptions`, `ConfigInputBindings`, and `ConfigInputEnd`. No call chain from this input-configuration parser to the Wizardform CVar manager or `0x58A9CA` was found; `game.cfg` is therefore not established as the source of OWN/OTHER values.
- The pointer cells read by `0x42301C` are listed below in semantic field order. They are pointer cells, not the float values themselves:

| Set | ID | LEVEL | FIRST_ATTACK | SECOND_ATTACK | FIRST_SUPPORT | SECOND_SUPPORT |
|---|---:|---:|---:|---:|---:|---:|
| OWN_WIZFORM_1 | `0x5F8A14` | `0x5F89F4` | `0x5F89DC` | `0x5F89C4` | `0x5F89AC` | `0x5F8994` |
| OWN_WIZFORM_2 | `0x5F897C` | `0x5F8964` | `0x5F894C` | `0x5F892C` | `0x5F8914` | `0x5F88FC` |
| OWN_WIZFORM_3 | `0x5F88E4` | `0x5F88CC` | `0x5F88B4` | `0x5F889C` | `0x5F8884` | `0x5F8864` |
| OWN_WIZFORM_4 | `0x5F884C` | `0x5F8834` | `0x5F881C` | `0x5F8804` | `0x5F87EC` | `0x5F87D4` |
| OWN_WIZFORM_5 | `0x5F87BC` | `0x5F879C` | `0x5F8784` | `0x5F876C` | `0x5F8754` | `0x5F873C` |
| OTHER_WIZFORM_1 | `0x5F8724` | `0x5F870C` | `0x5F86F4` | `0x5F86DC` | `0x5F86C4` | `0x5F86AC` |
| OTHER_WIZFORM_2 | `0x5F8694` | `0x5F867C` | `0x5F8664` | `0x5F864C` | `0x5F8634` | `0x5F861C` |
| OTHER_WIZFORM_3 | `0x5F8604` | `0x5F85EC` | `0x5F85D4` | `0x5F85BC` | `0x5F85A4` | `0x5F858C` |
| OTHER_WIZFORM_4 | `0x5F8574` | `0x5F855C` | `0x5F8544` | `0x5F852C` | `0x5F8514` | `0x5F84FC` |
| OTHER_WIZFORM_5 | `0x5F84E4` | `0x5F84CC` | `0x5F84B4` | `0x5F849C` | `0x5F8484` | `0x5F846C` |

- `0x42301C` takes a one-byte `includeOwn` argument. If it is zero, the initial branch jumps directly to the `OTHER_WIZFORM` block at `0x4231F8`; if nonzero, it processes the five `OWN_WIZFORM` groups first and then always processes the five `OTHER_WIZFORM` groups. For each included set it calls the target object's virtual slot `+0x28` five times with slot indices 0–4 and the six CVar values (float-to-int conversion via `0x535370`), then creates 120 generic `0x20` wrappers for EntityId values 0–119 through `0x437F43`.
- Parent state transition `0x4A7BFC` calls `0x42301C` twice: first with `ECX` equal to the object returned by `0x58F3A3` (size `0x1CC`, vtable `0x005A71C4`) and `includeOwn=0`; its slot `+0x28` is `0x477503`, so this object receives only the five `OTHER_WIZFORM` entries and their 120 generic wrappers. It then calls `0x42301C` with `ECX=[state+0x08]` and `includeOwn=1`; the root-screen class path uses vtable `0x005A5DC0`, slot `+0x28 = 0x421F02`, and receives five OWN plus five OTHER Wizardform entries, with 120 generic wrappers per set.
- `0x421F02` interprets the Fairy ID, level and four spell values, creates a `0xD4` Fairy UI entry through `0x437EC1`, creates up to four associated `0x20` wrappers through `0x437F43`, and inserts a `0x324` active-slot object through `0x42CF4A`/`0x42FB9D`. The auxiliary object's `0x477503` method follows a parallel Fairy/active-slot insertion path, but differs from `0x421F02` in the level-update sequence (`0x43910D`/`0x439124`) and active-slot object constructor (`0x42D0EF` versus `0x42CF4A`).
- The literal `OWN`/`OTHER` variable names establish two distinct five-Wizardform sets. In light of the user's clarification, interpret them within this special test-layout path (player side and opponent side), not as a description of the normal owned-Fairy inventory. The reported post-battle crash belongs to this test flow and has not been causally analyzed. The code ranges `0x42301C–0x4233C5` and `0x449CE4–0x44B7D0`, plus the variable-name data range `0x5C9170–0x5C9580`, are byte-identical between vanilla `zanthp.exe` and the 1366x768 baseline.

**Interpretation boundary:** this confirms the CVar names, pointer fields, two-set test bootstrap and the exact `includeOwn` branch behavior. The CVar/config path is a separate test-layout mechanism and must not be used as evidence for the ordinary player inventory or the Fairy Book's normal data source. The crash reported after the test battle is not explained by this static trace.

**B. Rebuild root registry из save-backed descriptor**

- Восстановление вызывается из 0x420FBD → 0x420C65 → 0x438360.
- Передаваемый descriptor строится/читается через 0x420E38. В базовом EXE строка по VA 0x005C80D0 / FO 0x001C80D0 — `_%04d` (байты `5F 25 30 34 64 00`); вместе с `..\Save\` (0x005C80BC) и `.dat` (0x005C80C8) функция формирует `..\Save\_NNNN.dat`, где NNNN — переданный числовой индекс с дополнением нулями до четырёх цифр. Это composite root-screen state descriptor path; writer `0x420D1A` установлен (§4.6), но полная семантика и соответствие registry полному owned roster пока не восстановлены.
- 0x438360 очищает root+0xC0 и старую registry, перечисляет descriptor entries, создаёт typed UI objects через 0x437E7C и применяет descriptor data через 0x4815A5.
- Для Fairy CardType 2 с установленным state flag функция восстанавливает связанный 0x324-byte active-slot object и добавляет его в root+0xC0.

Пока не доказано, что registry, сериализуемая в save-backed descriptor, содержит полный roster всех owned Fairies, а не только текущие root-screen entries. Writer файла установлен как `0x420D1A`; остаются неизвестными условия наполнения registry и triggers rebuild/update.

### 4.5. Дублирование записей

0x437EC1 при каждом вызове создаёт и добавляет новый 0xD4-byte Fairy UI entry; сам helper не выполняет CardId deduplication. 0x4381D1 возвращает первый совпавший CardId, и Book добавляет только его. Полный rebuild 0x438360 сначала очищает registry, что предотвращает накопление дублей в рамках одного такого rebuild. Для прямых add paths uniqueness/cleanup зависит от caller и не доказана во всех сценариях.

Возможное расхождение overlay при двух entries с одинаковым CardId остаётся структурной гипотезой, а не воспроизведённой runtime-ошибкой.

### 4.6. Запись и восстановление root registry через save descriptor

В базовом EXE подтверждены обе стороны сериализации файла `..\Save\_NNNN.dat`:

- Writer `0x420D1A` получает индекс из `[root+0x290]`, вызывает `0x420E38` для построения имени, открывает файл через `0x418A9B` и затем вызывает `0x420AC1` и `0x420C0C`; в конце закрывает stream через `0x418D35`.
- `0x418A9B` вызывает `CreateFileA` с `GENERIC_WRITE` (`0x40000000`) и `CREATE_ALWAYS` (`dwCreationDisposition=2`), то есть создаёт/перезаписывает целевой файл.
- `0x420C0C` сериализует несколько частей root-screen state: 8 байт из `root+0x46C`, объект `root+0x264` через `0x425C04`, registry `root+0x7C` через `0x438306`, объект `root+0x47C` через `0x42A70F`, глобальный объект `0x5FAD30` через `0x48D084` и дополнительную структуру через `0x443984`. `0x420AC1` дополнительно сериализует контекст родителя `parent+0x7244`, поле root+0x474 и объект root+0x264.

Сверка с оригинальным EXE уточнила назначение этой структуры. Writer `0x420D1A` открывает `..\\Save\\_NNNN.dat` с `CREATE_ALWAYS` и вызывает `0x420AC1`, затем `0x420C0C`. Вторая функция записывает последовательность, структурно совпадающую с основной схемой DAT из zzdocs: DWORD размера location block (=8), 8-byte location block, GameState через `0x425C04`, typed card collection через `0x438306`, два DWORD-счётчика через `0x42A70F`, 49 пар GlobalVar через `0x48D084` и SwitchGameMinTries через `0x443984`. В `0x48D084` число 49 задано непосредственной константой `0x31`; `0x443984` записывает глобальное значение по `0x005C8B8C`, для которого `0x4439A3` задаёт default 9999. `0x420AC1` записывает prefix: ZZVersion из `[root+0x08]+0x7244` через `0x4174DB`, string по `root+0x60` (save name), DWORD `[root+0x474]` и DWORD, вычисленный `0x425A8C(root+0x264)` как `sceneStateEntryCount * 100 / 102`. Три пользовательских DAT-дампа подтверждают первый DWORD как `secondsPlayed` (3130, 826 и 699), а второй — как `progress` (24, 6 и 9); после них следуют location block size=8, sceneId, entryId=0/11/0 и sceneCount=25/7/10. В первых двух дампах `0x3A` (двоеточие на вид) является первым байтом DWORD secondsPlayed и не входит в save name. Отдельный callsite `0x42104A` передаёт адрес `[root+0x474]` в `0x443B8C` с шаблоном `MESSAGE: %s`; причина такого string-like использования поля остаётся открытой, но повторяющаяся структура трёх save samples подтверждает его savegame-семантику как secondsPlayed. Это уже не просто произвольный UI snapshot: формат и порядок секций указывают на savegame DAT-контейнер. Точное соответствие трёх пользовательских дампов именно файлам `_NNNN.dat` пока не установлено, поскольку их исходные имена и пути не были переданы.

#### Сериализация typed card collection и Fairy payload

`0x438306` записывает число записей коллекции, затем проходит элементы через iterator `0x42386B`. Для каждой записи наблюдается следующий порядок:

1. `0x498FB0` записывает DWORD `[entry+0x04]` — packed CardId.
2. Записывается DWORD из параллельного массива коллекции `[container+0x14 + index*4]`; по положению в последовательности это соответствует полю `atIdx` в схеме zzdocs, но точное имя поля в оригинале отдельно не установлено.
3. `0x48156F` записывает DWORD `[entry+0x08]`, DWORD `[entry+0x0C]` и BYTE `[entry+0x10]`, после чего вызывает virtual slot `+0x18` для type-specific payload. По порядку полей это структурно соответствует `dbUID`, `amount` и boolean `isInUse` в `zzio/InventoryCard.cs` (zzdocs называет последний флаг `isUsed`); это сопоставление имён остаётся внешней schema correspondence, а не доказательством оригинальных символов.

У Fairy UI entry vtable `0x5A63E4` slot `+0x18` указывает на `0x439AB2`. На стороне EXE функция записывает:
- шесть DWORD из `entry+0x38..+0x4C`;
- четыре трёхбайтовые записи из `entry+0x80` (каждая через `0x44B67B`, которая записывает ровно три BYTE);
- 16 байт из `entry+0x18`;
- DWORD `entry+0x7C`;
- DWORD `entry+0x68`;
- 20 байт из `entry+0xB4`;
- DWORDs `entry+0x58` и `entry+0x5C`;
- строковое поле по `entry+0x8C` через string writer `0x4190B1`.

Порядок и ширины этих полей соответствуют внешней схеме `InventoryFairy` из zzdocs/zzio: шесть полей level/XP; четыре SpellReq по три байта; четыре 32-bit spell indices; slotIndex; status; 20-byte unknown3; `mhpChangeCount`; `currentMHP`; имя. Эти имена и порядок подтверждаются внешним `zzio/InventoryCard.cs` (`InventoryFairy.ReadSub/Write`, commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`), тогда как оригинальный EXE подтверждает соответствующие offsets/widths, но не имена. Это сильное структурное совпадение, но названия отдельных полей оригинальной структуры не подтверждены одними только смещениями. Fairy-specific read/update virtual slot `+0x1C` указывает на `0x439B98`, который читает те же группы полей и восстанавливает derived/runtime state через `0x439A3D`.

Load path `0x438360` очищает старую root registry, читает число записей и для каждой вызывает `0x437E7C` (typed object construction) и `0x4815A5` (common + virtual payload read). После чтения CardType 2 с установленным state byte создаётся/восстанавливается отдельный active-slot object размером `0x324` и добавляется в root+0xC0. Следовательно, `root+0x7C` в этом save path — сериализуемая typed card/inventory collection, а не только временный UI list. Это не доказывает, что в ней всегда присутствует полный roster всех owned Fairies: состав определяется содержимым коллекции в момент сохранения.


#### Дополнительные consumers и component-local views

Помимо полного read/rebuild через `0x438360`, найдены incremental paths, которые работают с `root+0x7C`:

- `0x43848D` вызывается из `0x421DF2` внутри root-screen method `0x421D47`. Последний проверяет root flag `[root+0x500]`, перечисляет collection `root+0x33C` и отбирает элементы, у которых `[item+0x20] == 0x2A`; затем передаёт временную collection в `0x43848D` вместе с `root+0x7C`. Сам `0x43848D` дополняет временную 8-byte collection данными, полученными при обходе существующих CardType-2 entries. Это collection-merge/view path; прямое изменение root registry в этой функции не подтверждено. Точное назначение исходных элементов остаётся открытым.
- `0x43851C` уже исследована в журнале (раздел “Generic screen-registry view synchronization: 0x43851C”). Она получает root registry и четыре component-local collections, очищает/перестраивает четыре non-owning pointer lists по CardType и сортирует их по соответствующим ключам. В наблюдаемом пути она не меняет root registry, Fairy active flag, reference count или `root+0xC0`; следовательно, это consumer/view builder, а не producer Fairy entries.

Эти пути нужно учитывать как consumers и view-building зависимости, но не считать источниками наполнения root registry.

#### Root-screen host lazy registration of the selected Fairy

The Book's Fairy list and lazy registration both use the saved root-screen InventoryCard collection. The key constructor arguments are:

- Root-screen instance is constructed at parent+0x7320 through `0x41E99D`; its first constructor argument is the context wrapper. The root-screen constructor stores that wrapper at rootScreen+0x08 and constructs its own collection at rootScreen+0x7C.
- The root-screen host component is constructed at rootScreen+0x188 through `0x426835`/`0x462F61`. `0x426835` passes the root-screen pointer as the first argument to `0x462F61`; base constructor `0x4430FF` stores it at host+0x0C.
- The Fairy Book object is constructed as a child of that component through `0x46FC48`, also receiving the root-screen pointer as its first argument. Its base constructor stores the pointer at Book+0x0C. Therefore `[Book+0x0C]+0x7C == rootScreen+0x7C`.
- During Book initialization, `0x470730` allocates the `0xB90`-byte detail child, constructs it through `0x487A22` with the root-screen pointer from `[Book+0x0C]`, and stores it at `Book+0x164`.
- `0x47078B` calls `0x43870E` with `ECX = [Book+0x0C] + 0x7C` and `Book+0x170` as the local-list output. This enumerates the global database map, extracts property 3/CardId, looks up each CardId in rootScreen+0x7C, and appends found entries. The Book grid therefore reads the same collection that DAT serializes.
- Root-screen host component state handler calls `0x4689B7` directly at `0x465391` (after `0x46891B`). In `0x4689B7`, dispatch case `[host+0xB0C] == 3` enters the branch at `0x468B28`; when its timer condition is met, execution reaches the active-Fairy path at `0x468B7C`.
- That path reads an active-slot index from `[host+0xB08]+0xF4`, obtains the selected active-slot object from the collection rooted at `[host+0xB08]+0xC0` (internal array at +0x20), and reads its Fairy record pointer at activeSlot+0x284.
- It reads property index 3 via `0x492980`, extracts `WORD [property3Value+0x02]` as EntityId, and calls `0x437EC1` with `ECX = [host+0x0C] + 0x7C = rootScreen+0x7C`, arguments `(-1, EntityId)`. It then initializes/updates the returned Fairy entry through `0x439124`, `0x439A3D` and `0x439589`.
- If the secondary value returned through `0x42F6EB` has `AH == 1`, the method calls `0x437F43` against rootScreen+0x7C and attaches that secondary wrapper through `0x439960`. It then checks rootScreen+0xC0; if the relevant active slot is absent, it allocates a `0x324`-byte active-slot object and constructs/inserts it through `0x42CF4A`/`0x42FB9D`.

This is a confirmed root-screen host lazy-registration path for the currently selected Fairy and its related active-slot state. It updates the saved InventoryCard collection consumed by the Fairy Book grid; it is not a separate context-wrapper registry path. It does not by itself prove that the entire Fairy roster is bulk-loaded.

#### Root-screen host transaction-like CardType update (`0x4665AD`)

The direct caller `0x4652F1` reaches `0x4665AD` with `ECX = hostComponent+0x150`. The owner pointer is constructor-proven:

- Root-screen host component `0x462F61` receives rootScreen as arg1. It constructs its +0x150 subcomponent through `0x463474`, passing rootScreen as arg1; `0x463474` stores that pointer at subcomponent+0x00.
- Therefore `[this]` inside `0x4665AD` is rootScreen, and the collection used by the method is rootScreen+0x7C. This is the same serialized InventoryCard collection used by the Book grid and DAT writer.
- The call is reached when the component's +0x160 counter is positive and `0x42CEED(component, 0)` returns 3. `0x42CEED` returns the DWORD at component+0x14 after updating a referenced object's +0x58 state byte and global pointer `0x005F956C`; other callers compare it against object/type-like constants. The meaning of value 3 in this branch remains unknown.
- `0x4665AD` computes a per-entry index from this+0x28, reads CardType from a 0x14-byte-stride table beginning at this+0x130, reads source CardId from this+0x24 and the amount from this+0x134+index*0x14.
- It finds the source CardId in rootScreen+0x7C through `0x4381FF`, then calls `0x4380B4` with the source entry's CardId field address, the per-entry amount, and state byte 0. `0x4380B4` subtracts the amount from entry+0x0C and removes the entry through `0x438879` when exhausted.
- It resolves a destination database record through singleton `0x489FFF`/`0x428379`, reads property 3 via `0x492980`, and dispatches by CardType: type 2 → `0x437EC1` (0xD4-byte Fairy entry), type 1 → `0x437F43` (0x20-byte entry), type 0 → `0x437FC2` (0x18-byte entry). Passing -1 as atIdx appends the destination record.
- It then updates host-local state through `0x463643`, `0x466704`, `0x4666CD`, and `0x422453`.

**Interpretation:** this is a typed consume/decrement-and-create operation over rootScreen+0x7C, not a Book-local registry. Its exact gameplay label (trade, reward, purchase, crafting or another conversion) is not established by static evidence.

#### Root-screen embedded +0xB4 InventoryCard reconciliation

The `0x46D282` global-map scan is a method of the root-screen host's embedded subobject, not a method of the Fairy Book object. Constructor arguments establish the owner:

- Root-screen instance is at parent+0x7320 and is constructed by `0x41E99D`. Its first argument is the context wrapper; rootScreen+0x08 stores that wrapper, and rootScreen+0x7C is its inline InventoryCard collection.
- `0x41E99D` constructs the host component at rootScreen+0x188 through `0x426835`. `0x426835` passes rootScreen as the first argument to `0x462F61`; base `0x4430FF` stores it at host+0x0C.
- The host component's embedded subobject at host+0xB4 is initialized through `0x48EBD1` and receives vtable `0x005A6CF0` at `0x46316B`. For this subobject, `this-0xA8 == host+0x0C == rootScreen`.
- The Fairy Book object is a separate child constructed through `0x46FC48`; it also receives rootScreen as its first argument and stores it at Book+0x0C. Thus `[Book+0x0C]+0x7C` and `[this-0xA8]+0x7C` in the host subobject are both rootScreen+0x7C.
- The context wrapper is at the outer parent's +0x38 and is reachable through rootScreen+0x08. The semantic role and object type of its +0x7C field have not been established; there is no current evidence that this field is an InventoryCard collection.
- In embedded-subobject vtable `0x005A6CF0`, slot +0x54 at VA `0x005A6D44` points to `0x46C16C`; slot +0x124 at VA `0x005A6E14` points to `0x46CD5B`; slot +0x148 at VA `0x005A6E38` points to `0x46D282`. The virtual call at `0x46D30D` uses `[vtable+0x54]`, so its target for this subobject is `0x46C16C`, not `0x46CD5B`.
- `0x46D282` initializes an iterator via `0x48CF06` with index/category 0, then walks the global singleton map at `0x005FA218` using `0x48CF3B` and `0x42388B`. The singleton is lazily initialized by `0x489FFF`/`0x489F22`; its +0x04 field supplies the collection being iterated. The exact semantic membership of this global map remains open.
- For each object, `0x46D282` reads property index 3 via `0x492980`, checks whether a wrapper already exists in rootScreen+0x7C through `0x4381D1`, and, if absent and `WORD [property3Value+0x02] < 0x4D`, calls host-subobject vtable slot +0x54 with `(1, BYTE [property3Value+0x01], WORD [property3Value+0x02])`.
- Actual target `0x46C16C` treats the first argument as count, the second as CardType, and the third as EntityId. It builds a typed descriptor through `0x498F81` and creates the entry through `0x437E7C` in rootScreen+0x7C. For CardType 2 it performs Fairy-specific setup, including secondary wrapper creation/attachment through `0x437F43`/`0x439960` and conditional active-slot creation through `0x42CF4A`/`0x42FB9D`.
- The only direct code call found for virtual slot +0x148 is `0x48F84B` inside generic dispatcher `0x48F002`. Its four direct callers construct temporary objects through `0x48EB3F`; their vtable `0x005A75E4` resolves slot +0x148 to `0x45D7B9`, not `0x46D282`. No receiver-specific runtime trigger for the `0x46D282` override is yet proven; its raw DWORD occurrence is the vtable entry at `0x005A6E38`.

**Interpretation (static only):** this host-subobject method reconciles the global map into rootScreen+0x7C, the same saved InventoryCard collection consumed by the Book grid and DAT writer. The EntityId<0x4D condition is a local precondition, not proof of a universal 77-Fairy limit. The singleton's membership and the normal runtime trigger remain open.

#### Root-screen five-slot random Fairy initialization (`0x422048` / `0x423621`)

A second, distinct root-screen population path uses the same global map and the same parent-screen registry fields:

- Root-screen method `0x422048` starts by clearing active-slot collection `root+0xC0` through `0x42F9F3` and the typed UI registry `root+0x7C` through `0x4382F4`.
- It iterates five fixed Class0 values `{1, 3, 7, 9, 11}`. For each value it calls `0x423621` with the root-screen pointer in ECX, two caller-supplied DWORD arguments, and the current Class0 value as the third stack argument.
- The constants `{1, 3, 7, 9, 11}` are compared against original EXE FairyRow property index 2 (`Class0`). Do not identify them with `GroupId` values in external `references/random-fairy-selection.md` (`zzdocs`/`zzio` AttackGroups); no mapping between those fields is established.
- `0x423621` enumerates the singleton map through `0x48CF06`/`0x48CF3B`, obtains property index 3 via `0x492980`, and constructs a temporary Fairy UI entry through `0x438B66` using the EntityId from that CardId. It keeps candidates with EntityId `< 0x4A`; when the Class0 argument is nonzero it also compares it with `0x49294D`, which reads FairyRow property index 2 (Class0). The candidate array is capped at 500 entries. A random candidate is selected using `0x521610`.
- For the selected record, `0x423621` calls `0x437EC1` on `root+0x7C` with `(-1, EntityId)`, then resolves/initializes the selected Fairy's secondary data through `0x492C13` and `0x439124`.
- Back in `0x422048`, four related wrappers are obtained through `0x4233C3`/`0x4234F2` and attached to the Fairy UI entry through `0x439960`. A `0x324`-byte active-slot object is then constructed through `0x42CF4A` and inserted into `root+0xC0` through `0x42FB9D`. This repeats for all five Class0 values.
- The only direct caller of `0x422048` found is `0x4B138C`; it passes `ECX = [EBX+0x3D0]` and arguments from `[EBX+0x284]`/`[EBX+0x288]`. This is a root-screen context, but static analysis alone does not establish that this runtime root pointer is the exact parent instance stored in a particular Book object's `+0x0C`.

**Interpretation:** this path proves that the global singleton map contains records that can be used as Fairy-selection candidates, and that the root-screen registry can be explicitly cleared and repopulated with five Class0-selected Fairy UI entries. It does not populate the complete owned roster. The `<0x4A` test is local to this random-selection path, not a universal EntityId limit. The relationship between this path's root instance and the Book parent root remains to be established dynamically or through a stronger caller/object chain.


#### Additional root-registry synchronization from server/client game slot controllers (`0x4CED10`)

A further original-EXE path creates or updates Fairy UI entries in a root-screen registry from records held by server/client game subobjects. It is distinct from the five-slot bootstrap, Book-selected lazy registration and Book+0xB4 reconciliation.

- Server-game constructor `0x4BB990` creates its `+0x54` subobject (size `0xA4`) through `0x4C75D0`; its diagnostic string at VA `0x005CEA78` is `G: Server game created.`. Client-game constructor `0x4BDAD0` creates its `+0x54` subobject through `0x4CC4B0`; its diagnostic string at VA `0x005CEC08` is `G: Client game created !`.
- Both derived constructors call shared base constructor `0x4CEBC0`, which installs base vtable `0x005A7D94`, stores its first argument at `[controller+0x74]` and second at `[controller+0x78]`, and initializes ten slot subobjects referenced from `[controller+0x7C]`. Server constructor callsite `0x4BBB1C` passes `[serverManager+0x04]` and `&serverManager+0x08` to `0x4C75D0`; client callsite `0x4BDC0D` passes `[clientManager+0x04]` and `&clientManager+0x08` to `0x4CC4B0`. `0x4CED10` dereferences `[controller+0x74]+0x08` (not `[controller+0x78]`) and uses that target's `+0x7C` registry. The exact identity of this context-derived target remains unknown. A distinct wrapper family is also present: `0x4CF6B0` constructs a model via `0x58ED7E`, stores its pointer at wrapper+0x08 through `0x4C99F0`, and installs vtable `0x005A7DB4`. Constructors `0x4C83D0` (vtable `0x005A7C10`) and `0x4CD0D0` (vtable `0x005A7D44`) use this path; their callers `0x4BBC50` and `0x4BDD20` store returned wrappers in indexed arrays at manager+0x0C. Whether these array entries are passed to controller slot `+0x1C` remains unproven. The manager+0x04 wrapper is constructed separately on the two paths: server wrapper constructor `0x4C80F0` installs vtable `0x005A7BD8`; client wrapper constructor `0x4CCC10` installs vtable `0x005A7D0C`. Both use common base constructor `0x4BD4B0` → `0x4C99F0`, which stores pointer fields at wrapper+0x08 and wrapper+0x0C. The source and runtime identity of wrapper+0x08—the pointer actually dereferenced by `0x4CED10`—remain open. Controller vtable slot `+0x1C` is a separate rebind method: server `0x4C7F00`, client `0x4CCCE0`; each can replace controller+0x74 with the pointer stored at its argument address under state guards. Thus the initial manager+0x04 wrapper passed into `0x4CEBC0` need not remain the long-lived context used by `0x4CED10`.
- Shared method `0x4CED10` is called from server-side methods at `0x4C7B6F`/`0x4C7BBD` and client-side method at `0x4CC8CC`. Its server caller is reached from vtable method `0x4C7650` (slot `+0x04`), which iterates ten slot entries and conditionally calls helper `0x4C7AE0`; the client caller is inside vtable method `0x4CC740` (slot `+0x0C`), which also iterates ten slots. The server/client vtable slot `+0x08` setters are `0x4C75F0` and `0x4CC4D0`; they update per-slot state bytes. These update paths trigger registry synchronization only under their observed slot/state conditions. It dereferences `[controller+0x74]+0x08` as a root-like target object and uses that target's `+0x7C` typed registry. The exact target identity is not yet proven: it must not be labelled the UI root screen solely because the offsets match. It checks existing entries through `0x43823D`; for a CardType-2 record it extracts EntityId from the packed CardId and calls `0x437EC1(root+0x7C, -1, EntityId)` at `0x4CEEC6`.
- Inside `0x4CED10`, the selected bank is chosen from the slot record's first two DWORDs. The method performs four outer iterations over primary record groups and four-entry reconciliation passes. It decodes packed CardIds through `0x477832`; CardType 1 creates a generic `0x20` wrapper through `0x437F43`, while CardType 2 creates a Fairy UI entry through `0x437EC1` using the EntityId from the decoded CardId. Newly created Fairy entries are then updated through `0x439124`, and related wrappers are attached through `0x439960`. The handler therefore processes multiple CardType-1/2 records per `0x178` slot payload, not just a single Fairy. The semantic names of the four primary groups and their four associated positions remain unresolved.
- The method also reconciles related wrapper/state records through `0x43998C` and `0x43810D`, then updates the created Fairy UI entry through `0x439124`. This is a producer/update path for rootScreen+0x7C, the same InventoryCard collection read by Book+0x170.
- Base constructor `0x4CEBC0` registers the controller for internal event `0x38`: it walks the sentinel list at VA `0x005CFAF8`, whose first entry is `0x38` and next entry is `-1`, and calls registration helper `0x4BA7B0`. Event dispatcher `0x4BA860` routes event `0x38` to the registered object's vtable slot 0; base handler `0x4CECF0` checks the event ID and forwards the payload to derived vtable slot `+0x0C`.
- The server handler `0x4C7BD0` copies `0x2E` DWORDs (`0xB8` bytes) from one of the two payload banks into the selected slot subobject, then copies the state byte at payload `+0x174`. The client handler `0x4CC740` compares/reconciles the two banks across slot records and calls `0x4CED10` when the state conditions are met.
- Each allocated `0x178`-byte slot subobject has two `0xB8`-byte data banks at `+0x04` and `+0xBC`, plus a state byte at `+0x174`. Event payloads published by `0x4C1E94` and `0x4C677B` are assembled by copying `0x5E` DWORDs (`0x178` bytes) before dispatching event `0x38`.
- A server-game message-dispatch branch for code `0x39` at `0x4B5C77` calls `0x4B6A70`; in its `EBX==0` branch (`0x4B6AAF`) it publishes the received payload pointer to event `0x38`. This links at least one game-message path to the slot-controller event pipeline. The exact transport/protocol meaning of code `0x39` is not established by this trace.
- A bounded direct-call scan found three direct publishers of event `0x38` in the analyzed `.text`: `0x4B6AAF`, `0x4C1E94` and `0x4C677B`. Their containing paths are: message-dispatch method `0x4B5980` (vtable `0x5A78E4`), message code `0x39` → `0x4B6A70` → `0x4B6AAF`; virtual action dispatcher `0x4C1CC0` (vtable `0x5A7AEC`) → `0x4C1E94`; and virtual action dispatcher `0x4C63A0` (vtable `0x5A7B60`) → `0x4C677B`. The latter two dispatch on a byte field in their input record; the exact semantic names of these action codes and classes remain unresolved. This does not exclude indirect or external-module publishers.
- The target is reached through the wrapper's `+0x08` field. Server initialization is now proven to resolve to root-screen instance parent+0x7320, so its target+0x7C is the saved DAT InventoryCard collection. Client initialization sources parent+0x160 and remains a separate unresolved path. The controller can later rebind controller+0x74, so the initial source is not necessarily the long-lived target. Nor do the ten-slot source records prove the complete owned-Fairy roster rather than a game/session subset.
- The code ranges `0x4CEBC0–0x4CFB90`, `0x4C75D0–0x4C7BC8`, `0x4CC4B0–0x4CC90C`, `0x4B0F96–0x4B1144`, `0x4BB990–0x4BBB6C` and `0x4BDAD0–0x4BDC50` are byte-identical between vanilla `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) and `zanthp.1366x768.exe` (SHA-256 `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456`).

**Interpretation boundary:** this confirms an additional producer path into a root-screen typed registry from server/client game slot records. It does not establish full-roster semantics, exact runtime object identity with a specific Book parent, or the upstream source of every slot record.

#### Controller target provenance and descriptor layout refinement

A closer trace of both controller constructors narrows the source of the target pointer, although it still does not identify the target object's runtime class.

- The shared constructor `0x4CEBC0` stores its first argument at controller+0x74 and its second at controller+0x78. It allocates ten independent `0x178`-byte slot descriptors and stores their pointers in controller+0x7C through controller+0xA0. Each descriptor is initialized by `0x4CDDE0): it contains two vector-like bank regions beginning at +0x04 and +0xBC (each region spans 0xB8 bytes), and a state byte at +0x174. The constructor's two vector initializers are `0x4CF520); the initial state byte is zero.
- Server path: parent constructor `0x4B149A` passes its field `[parent+0x3D0]` as the first argument to `0x4BB990). That constructor creates a wrapper through `0x4C80F0), passing this pointer as the wrapper's first argument. `0x4C80F0` → `0x4BD4B0` → `0x4C99F0`; `0x4C99F0` stores its first argument at wrapper+0x08. The wrapper is retained at serverManager+0x04, and the controller constructor receives that wrapper as its first argument at `0x4BBB1C`. Therefore the initial server target expression `[controller+0x74]+0x08` resolves to the pointer originally supplied as `[parent+0x3D0]`.
- Client path: the client parent constructor `0x4B245A` passes `[parent+0x160]` as the first argument to `0x4BDAD0). The client manager creates its wrapper through `0x4CCC10), which shares the `0x4BD4B0` → `0x4C99F0` base path and stores that first argument at wrapper+0x08. The wrapper is retained at clientManager+0x04 and passed to `0x4CC4B0` at `0x4BDC0D`. Thus the initial client target expression `[controller+0x74]+0x08` resolves to the pointer originally supplied as `[parent+0x160]`.
- The server and client source fields are not the same offset (`parent+0x3D0` versus `parent+0x160`). Their target objects may implement the same root-like collection interface, but their identity/equivalence is not established by this trace.
- The target is not universally immutable: server method `0x4C7F00` (server vtable slot +0x1C) can replace controller+0x74 with the pointer read from its argument structure, subject to state guards. Client method `0x4CCCE0` (client vtable slot +0x1C) does not directly write controller+0x74 in its analyzed body; no client-side +0x74 rebind has been identified. The +0x78 pointer is not read by `0x4CED10`; it must not be conflated with the target source.
- `0x4CED10` receives a pointer to one of the ten slot descriptors, not a raw root pointer. Its caller selects the descriptor from controller+0x7C using an index. The routine resolves the current target through `[controller+0x74]+0x08`, then accesses target+0x7C. This is a controller-driven reconciliation path over a descriptor payload and a target registry.
- The ten descriptors each have two vector-like 0xB8-byte regions and a state byte. The routine selects between inline/alternate storage based on the begin/end state of those regions, then processes four primary groups with four associated positions. This confirms a multi-record payload; semantic names of those groups/positions are still unknown.

**Correction to earlier wording:** describe this as synchronization into the *controller target's typed registry*, not as a confirmed write into the Book registry or the specific UI root-screen instance. The initial server/client target pointer sources are now traced, but the pointed-to object's runtime type and equivalence to the Book-visible context wrapper remain unproven.


#### Server target resolves to the saved root-screen InventoryCard collection

The server-side initial target can now be identified by a complete constructor argument chain:

- Root-screen parent constructor callsite `0x4A272E) invokes `0x4B0D95). The pushed arguments include `&[parent+0x7320]` as the second argument (callsite `0x4A2720`); `0x4B0D95) reads that second argument at `[EBP+0x0C]` and stores it at `[serverParent+0x3D0]` at `0x4B0E14).
- The same server parent later creates the server manager through `0x4BB990), passing `[serverParent+0x3D0]` as its first argument at `0x4B149A).
- `0x4BB990) passes that first argument to wrapper constructor `0x4C80F0). Its common base path `0x4BD4B0) → `0x4C99F0) stores the first argument at wrapper+0x08. The wrapper is passed to `0x4C75D0), whose base `0x4CEBC0) stores it at controller+0x74.
- Therefore, before any later rebind, server `[controller+0x74]+0x08 == parent+0x7320`. The server-side `0x4CED10) target+0x7C is the root-screen instance's inline collection — the same collection serialized by DAT writer `0x438306) and rebuilt by `0x438360). This is now constructor/callsite-proven, not merely an offset-based inference.
- The client path initially appears to use parent+0x160, but `0x4B21F0` operates on a subobject at parent+0x270, so +0x160 resolves to parent+0x3D0. The client parent constructor `0x4B0F96` stores the same root-screen pointer at +0x3D0. Therefore the initial server and client targets are both rootScreen parent+0x7320.
- This identifies the server slot-controller path as a producer/updater of the saved InventoryCard collection used by the Book grid. The context wrapper's +0x7C field is not accessed by this path; its type and role are not established.


#### Client target resolves to the same root-screen instance

The client-side apparent difference at parent+0x160 is explained by a subobject-relative address, so the server/client initial target identity is now the same:

- Client parent constructor `0x4A2B29` calls `0x4B0F96` and passes `&[parent+0x7320]` as its second argument. `0x4B0F96` reads arg2 at `[EBP+0x0C]` and stores it in `[clientManager+0x3D0]` at `0x4B100D`. Thus clientManager+0x3D0 is the root-screen instance at parent+0x7320.
- The client controller creation path is reached from method `0x4B21F0`, where `EBX` is a subobject pointer and the function repeatedly accesses its parent through `[EBX-0x270]` (for example `0x4B220A`, `0x4B2255`, `0x4B2305`). At `0x4B2454`, it pushes `[EBX+0x160]` as the first argument to `0x4BDAD0`. Since `EBX = clientManager+0x270`, this field is exactly `clientManager+0x3D0`, not a distinct parent field.
- Client wrapper constructor `0x4CCC10` stores this first argument at wrapper+0x08 through `0x4BD4B0` → `0x4C99F0`. The wrapper is passed to `0x4CC4B0`, whose base `0x4CEBC0` stores it at controller+0x74.
- Therefore both initial controller paths resolve `[controller+0x74]+0x08` to parent+0x7320. Both server and client calls to `0x4CED10` operate on rootScreen+0x7C, the saved DAT InventoryCard collection, unless a later state transition changes controller+0x74. The server-side rebind method `0x4C7F00` is confirmed; a corresponding client rebind of +0x74 has not been identified.
- The slot-controller path synchronizes rootScreen+0x7C, which is also the Book grid's source collection. It does not access the context wrapper's +0x7C field.

#### Correction: client vtable slot +0x1C is not a +0x74 rebind

The earlier statement that both server `0x4C7F00` and client `0x4CCCE0` rebind controller+0x74 was incorrect.

- Server vtable `0x005A7BA8` slot +0x1C is `0x4C7F00`; its body contains writes to `[controller+0x74]` from the pointer stored at the argument address (`0x4C7F53`, `0x4C7F70`).
- Client vtable `0x005A7CF8` slot +0x1C is `0x4CCCE0`; its analyzed body does not contain a write to `[controller+0x74]`. It reads controller+0x08 and performs a different state/active-slot update path. Do not label it a rebind method based only on matching vtable slot number.
- A full `.text` scan for direct DWORD stores to object+0x74 finds the constructor store at `0x4CEBE5` and the server method stores at `0x4C7F53`/`0x4C7F70`; no client-controller method store was identified. This does not exclude an indirect write through a helper or external module, but no such client path is currently proven.

**Current conclusion:** both controllers initially target rootScreen parent+0x7320. Server controller+0x74 can be rebound by `0x4C7F00`; client controller+0x74 has no identified rebind path in the analyzed `.text`.

#### Separate root-like Fairy model instance

`0x58ED7E` constructs a distinct root-like model instance: it calls base initializer `0x4226D6`, which initializes typed registry `this+0x7C` through `0x437E32` and five active slots at `this+0xC0` through `0x42F947`, then installs derived vtable `0x5AAE04`. Vtable slot `+0x28` is `0x58EFCF`, a second Fairy-plus-spell/active-slot builder using those fields. `0x4CF6B0` allocates and constructs this model, then passes it to `0x4C99F0`, which stores it at wrapper `+0x08`; `0x4C83D0` and `0x4CD0D0` both use `0x4CF6B0`. This is a separate instance family from the large UI root-screen object (vtable `0x5A5DC0`). The exact pointer identity between this model wrapper and the object dereferenced by `[controller+0x74]+0x08` in `0x4CED10` remains open; matching offsets alone are insufficient to merge them.

#### Capacity of the root-screen InventoryCard collection

The original root-screen constructor initializes its collection at `rootScreen+0x7C` through a shared base constructor:

- Main root-screen constructor `0x41E99D` calls `0x4226D6`; the latter calls `0x437E32` with `ECX = this+0x7C`.
- At VA `0x437E37`, `0x437E32` pushes the immediate `0x5DC` (1500), then passes option byte `1` to `0x55E604`.
- `0x55E604` stores the capacity in collection fields `+0x00` and `+0x0C`, allocates two parallel DWORD arrays of `capacity * 4` bytes through allocator wrapper `0x533FDC`, stores their pointers at `+0x10` and `+0x14`, and initializes each entry in the first array to zero and the corresponding entry in the second array to `0xFFFFFFFF`.
- The collection at rootScreen+0x7C is the InventoryCard collection consumed by the Fairy Book grid and serialized in the save descriptor (see the preceding registry and DAT sections). The value 1500 is therefore the original container capacity, not a demonstrated limit on the number of distinct Fairy definitions in the global database.
- The same base constructor `0x4226D6` is also called from `0x474834` and `0x58ED7E`. These call sites create other objects using the same `+0x7C` collection layout; their complete runtime ownership and whether they are simultaneously instantiated with the main root screen are not established. A change to the shared immediate in `0x437E32` therefore has a wider constructor scope than the single Book-visible collection.

This is the original-engine basis for [MOD_INVENTORY_CAPACITY](../../modifications/gameplay/inventory-capacity/README.md). The modified value and its candidate coverage belong in that modification's binary patch record, not in this reverse-engineering description.

## 5. Сетка, выбор и панель подробностей

### 5.1. Геометрия сетки и штатный hit-test

Оригинальная Book использует геометрию сетки 9×9 с шагом ячейки 45 пикселей. В штатном коде hit-test вычисляет позицию в этой сетке и сопоставляет её с Fairy EntityId у зарегистрированных entries. Само разделение глобального пространства EntityId на страницы, вычисление `page = EntityId / 81` и `localCell = EntityId % 81`, а также перелистывание не относятся к оригинальному механизму: это добавления [BookFix / ZBook](../../modifications/other/book-fix-zbook.md).

### 5.2. Выбор Fairy

Book hit-test определяет globalIndex по координатам ячейки и сравнивает его с EntityId у entries локального списка. При совпадении Book вызывает 0x487EDC(globalIndex) на details child [Book+0x164]; выбранное значение сохраняется в [Book+0x194].

Details child не полагается на pointer из Book local list как на собственный источник данных. 0x487E1C повторно перечисляет Fairy records, извлекает CardId.EntityId и разрешает соответствующую запись; pointer на выбранный Fairy record сохраняется в [details+0xD8].

### 5.3. Данные и модель выбранной Fairy

По оригинальному EXE прослежены обращения details path к следующим Fairy properties:

| Property index | Установленное поле / роль |
|---:|---|
| 0 | Mesh; источник имени ActorEx description file (.aed) |
| 1 | Name ForeignKey; first DWORD is consumed by the Book details path at `0x46638E` and stored at details `+0x110`; full user-visible text resolution remains unproven |
| 2 | Class0 |
| 3 | CardId |
| 5–14 | Level0–Level9, packed LevelData |
| 15 | Info |
| 16 | MHP |
| 17 | EvolCId |
| 18 | EvolVar |
| 19 | MovSpeed |
| 20 | JumpPower |
| 21 | CriticalHit |
| 22 | Sphere |
| 23 | Glow |

Индексы выше относятся к позиционным property accessors, а не к произвольному raw ColumnIndex. Сопоставление с реальным FBS01 и ограничения schema описаны в [аудите исходных FBS](../../../references/fbs-original-resource-audit.md) и [FBS schema reference](../../../references/fbs-schema.md).

При выборе Fairy details child обновляет текстовые/статистические данные и готовит ActorEx model preview. Для модели используется FairyRow.Mesh (property 0) как источник .aed filename. ActorEx description содержит Body/Wings model fields; details child хранит Body wrapper по +0x140, optional Wings wrapper по +0x144 и resource manager/collection по +0x148. Прежняя гипотеза, что .aed filename непосредственно строится из EvolCId/EvolVar, superseded: эти поля участвуют в соседних detail/evolution lookups, но прямой источник имени .aed — Mesh.

Точная семантика всех видимых текстовых/статистических полей и форматирования ещё не восстановлена. В частности, нельзя автоматически приписывать каждый прочитанный property index конкретной подписи панели без прослеженного consumer path.

#### 5.4. Parent-screen action dispatcher and Fairy Book UI-string builder

В оригинальном `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) обнаружены встроенные строки `LevelUp`, `Sphere`, `Glow`, `CriticalHit`, `JumpPower`, `MovSpeed`, `EvolVar`, `EvolCId`, `MHP` и `Level9`…`Level0`. Их наличие подтверждает строки в EXE, но само по себе не доказывает соответствие позиционной схеме zzio. Метод `0x0042701F` — крупный parent-screen switch handler: ветви генерации UI-строк и ветви обработки экранных действий находятся в одной функции. Входной путь F1-associated action `0x18` → action 7 → Book child `[parent+0x64]` подтверждён тем же машинным кодом в vanilla и 1366x768 baseline; соответствующие диапазоны сверены побайтно.

- Строки расположены в `.data`, начиная с FO `0x001CB1F4` / VA `0x005C81F4`.
- Для `JumpPower` найдены прямые xref из VA `0x004272A4`, `0x004274B4`, `0x00427512`, `0x0042756A`, `0x004275DC`, `0x0042772D`. Код передаёт строку в strlen-подобную функцию `0x00533FF0`, затем в `0x00401267`, добавляющую её в текстовый объект.
- Для `LevelUp`, `Sphere` и `Glow` прямые 32-битные xref на VA строк не найдены. Это не исключает индексированный или косвенный доступ.
- Метод `0x0042701F` вызывается с `this` в ECX и integer argument. Это крупный parent-screen switch handler с таблицей по VA `0x0042785D`: отдельные ветви меняют текущий экранный child/action, другие строят UI-строки. В прослеженных text-building ветках `MHP`, `EvolCId`, `JumpPower`, `MovSpeed` и `EvolVar` читаются из runtime-объекта по смещениям `+0x7C`, `+0x80`, `+0x84`, `+0x88` и `+0x98` соответственно. Подписи добавляются через `0x00401267`, затем объект передаётся контейнеру по `ESI+0x1C`.
- Вызовы по VA `0x004A1FE5`, `0x004A20FE`, `0x004A2188` и другим передают в ECX адрес `object+0x74A8`, что указывает на использование метода как UI-компонента.

Эти смещения относятся к runtime-объекту построителя UI-строк, а не к позициям ячеек FBS01. Источник заполнения объекта и связь его полей с FairyRow пока не установлены. Следующий шаг — найти constructor/initializer этого объекта и проследить заполнение полей; только затем проверять связь с FBS01 reader.

#### 5.5. FBS01 Name ForeignKey: Book details consumer (static trace)

Static analysis of `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) identifies two consumers of FBS01 property 1 that build resource-state keys; a separate special-case FBS02 text lookup in the parent-screen state handler is documented in §5.6.

- Generic accessor `0x490741` checks property index 1 with `0x4995EE` and returns the cell payload pointer through `0x4995DB`. In the Book details path around `0x4662BE`, the row obtained from the local iterator is passed to `0x490741` at `0x46638E`; the first DWORD at the returned payload is read and stored in `[details+0x110]` (`0x466393–0x466398`). The raw FBS audit classifies FBS01 position 1 as `ForeignKey` / Name. Only the first DWORD is consumed at this site; the second DWORD of the 8-byte raw ForeignKey is not interpreted here.
- A second details-child path in `0x466704` independently consumes the same property 1: it resolves the Fairy row using `[details+0x24]`, calls `0x490741` at `0x46679D`, reads `WORD [payload+0x02]` (the high WORD of the first ForeignKey DWORD), and stores it in a local. It also looks up fixed key `0x070EE421`, reads property 0 from that record, and formats the result with `0x40C561` at `0x4667CB` using the same `"%s {3%d}x%d"` format and numeric arguments `[details+0x20]` plus the extracted WORD. The formatted string is copied into a temporary string object and passed to constructor `0x48164B`, which installs vtable `0x005A7484`. Its destructor `0x4816B5` calls resource-state cleanup `0x55D656`; virtual method `0x481849` applies resource state through `0x55D5B1`. This makes a resource-state/key role for the formatted output more likely than a visible text label, although the exact resource semantics are not yet established. This is a second concrete consumer of the Name ForeignKey.
- Method `0x468528` later consumes `[this+0x110]`. It looks up the fixed key `0x070EE421` through `0x48CF06`/`0x48CF3B`, reads property 0 of the returned record via `0x492920`, then calls the variadic formatter `0x40C561` with format string at VA `0x005CA678` (`"%s {3%d}x%d"`) and arguments including that property-0 string, integer `4`, and `[this+0x110]`.
- `0x468528` is called from Book-details code at `0x467849` and `0x467CB5`. In the `0x467849` caller, the returned string is passed into constructor `0x48164B`, which installs the same vtable `0x005A7484` described above. The current static trace therefore supports a resource-state/key role for the formatted output; it does not establish a visible Fairy-name label or the exact resource semantics.
- The fixed lookup key `0x070EE421` has low nibble 1. This is consistent with the Text module convention recorded in the FBS audit and external `zzio/primitives/UID.cs` (`UID.Module = raw % 16`), but that external convention is corroboration only. The original EXE evidence proves the key is used in the generic record-map lookup; without the raw FBS02 source, the exact content and semantic role of that record cannot be verified.
- The compared code ranges `0x46638E–0x4663BB`, `0x468528–0x468570`, `0x490741–0x490776`, `0x492920–0x492928`, `0x48CF06–0x48CF42` and `0x4995DB–0x4995EE` are byte-identical between vanilla `zanthp.exe` and `zanthp.1366x768.exe` (SHA-256 `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456`).

**Conclusion:** the Book details code reads FBS01 Name ForeignKey and consumes parts of its first DWORD in two formatted-string/resource paths (`0x466704` and `0x468528`); the fixed record key `0x070EE421` supplies the `%s` string used by both. These paths do not directly resolve the ForeignKey UID as a row key. A separate parent-screen state path does map four observed ForeignKey subvalues to fixed Text UIDs and writes the looked-up string into a child text component; see §5.6. General Name lookup for all Fairy records remains unresolved.

#### 5.6. Special-case FBS02 text lookup from Name ForeignKey in parent-screen state handler

Vanilla `zanthp.exe` contains a separate parent-screen state path that uses FBS01 Name ForeignKey bytes to select one of four fixed Text UIDs, reads the selected row's property 0, and passes the resulting string to a child text-component setter. This is a bounded special-case path, not a general lookup of the ForeignKey UID.

- In parent-screen handler `0x427B1B`, when the current child/state conditions match, the code calls `0x462EF0` to obtain the pointer stored at `[ActorEx+0x1A8]`, which originates from FBS01 property 1 via `0x490741` in the ActorEx setup path around `0x462B93`.
- The handler checks `BYTE [NameForeignKeyPayload+0x01] == 0`, then reads `WORD [NameForeignKeyPayload+0x02]`. Four observed values select four fixed Text UIDs and an associated internal action code:

| `WORD [FK+0x02]` | Internal action value | Text UID passed to `0x48CF42` |
|---:|---:|---:|
| `0x001D` | `1` | `0x4D702231` |
| `0x003A` | `7` | `0xAD901121` |
| `0x003B` | `2` | `0x12ED1D21` |
| `0x003E` | `4` | `0xF5E099A1` |

- The code initializes a lookup object through `0x48CF06` with immediate `1`, then uses `0x48CF42` with the selected fixed UID. It obtains the resulting row through `0x48CF3B` and reads property 0 via `0x492920`.
- The returned property-0 string is passed to `0x42C9A0` at `0x427C9B`. `0x42C9A0` formats a string using the template at VA `0x005C8328` and writes it to the child object `[parentState+0x300]` through `0x477E84`. This establishes a text-component update path; the exact rendered content cannot be recovered without the original FBS02 row strings.
- All four fixed UIDs have low nibble 1. This is consistent with the Text module convention recorded in the FBS audit and external `zzio/primitives/UID.cs` (`UID.Module = raw % 16`), but the external convention is corroboration only. The original EXE evidence proves the constants are used in this lookup path; the actual text values remain unavailable.
- The compared ranges `0x427BB6–0x427D20`, `0x462EF0–0x462EFF`, `0x42C9A0–0x42CA9F`, `0x48CF42–0x48CF8E`, `0x477E84–0x477EA7` and `0x492920–0x492928` are byte-identical between vanilla and 1366x768 baseline.

**Interpretation boundary:** this confirms a special-case text lookup for four Name ForeignKey payload values and a write into a child text component. It does not prove that these four cases cover all Fairies, nor that the selected strings are the ordinary Fairy names rather than state labels or another UI text. The exact strings and general FBS01 Name → FBS02 mapping remain open.

## 6. Активная Fairy и corner overlay

У Fairy UI entry packed CardId занимает +0x04, поэтому BYTE [entry+0x05] — CardType, WORD [entry+0x06] — EntityId, а BYTE [entry+0x10] — отдельный state flag.

Связь state flag с пятью активными слотами прослежена:

- Root screen +0xC0 — owning collection ёмкостью пять active-slot objects.
- Exact byte setter is `0x481565`: `BYTE [ECX+0x10] = AL`. On a Fairy UI entry, `0x439A1A` writes slot index to `[entry+0x7C]` and calls `0x481565(1)`; its observed caller is `0x42FBBC` inside active-slot insertion `0x42FB9D`.
- `0x439A0E` writes `0xFFFFFFFF` to `[entry+0x7C]` and calls `0x481565(0)`; observed callers are `0x42D73D` (active-slot removal) and `0x4383FD` (registry rebuild/clear). `0x439960`/`0x43998C` also call `0x481565`, but with a secondary wrapper as ECX, so those calls affect the wrapper's own `+0x10`, not the Fairy entry's active-state flag.
- Book draw path проверяет этот state flag и рисует дополнительный corner overlay для state-1 Fairy entries.
- Соседний компонент parent+0x60 управляет active-slot collection; Book parent+0x64 только отображает состояние общего Fairy UI entry.

**Пользовательское подтверждение:** corner overlay означает, что Fairy находится в текущем активном deck игрока; ресурс overlay — INF000T/M. Роли ресурса и визуальная семантика являются пользовательским подтверждением. Внутренний EXE path подтверждает, что draw condition зависит от state flag, а setter/clear связаны с пятью active slots.

Открытым остаётся caller/event path, который инициирует изменения активных слотов при игровых действиях, а также точная синхронизация этих изменений с Book при уже открытом экране.

## 7. Пользовательские уточнения по внешнему виду и данным

Следующие сведения принадлежат владельцу проекта и не должны выдаваться за результаты дизассемблирования:

- COL000T — оригинальный фон Fairy Book.
- DND001T и DND002T — изображения стрелок.
- INF000T/M — corner/bookmark overlay активной Fairy.
- FBS01 — источник Fairy records, параметров и сведений об уровне эволюции.
- FBS03 — spell database, не источник Fairy records.
- Панель выбранной Fairy визуально включает 3D model, пять параметров, evolution-level label при наличии и descriptive text.
- Из пяти подписей параметров владелец помнит Health, Speed, Jump ability и Accuracy; пятая подпись пока не установлена.

Связь FBS01 Name ForeignKey с FBS02 теперь частично прослежена: Book details читает первый DWORD property 1 в `[details+0x110]` (`0x46638E`), а `0x468528` использует это значение в форматировании строки через фиксированную запись `0x070EE421`. Однако прямое разрешение ForeignKey UID в FBS02 row и назначение результата в видимую подпись Fairy не доказаны. Не называть этот путь завершённым FBS02 name lookup; подробности в §5.5.

## 8. Ограничения, исправленные гипотезы и открытые вопросы

### Исправленные интерпретации

- Book globalIndex — CardId.EntityId, не FairyRow UID и не индекс списка.
- Fairy UI entry — 0xD4-byte object от 0x437EC1; generic 0x18-byte wrapper от 0x437FC2 — другой тип.
- `0x46D282` и guard `<0x4D` не доказывают лимит в 77 Fairy EntityIds. Для Book+0xB4 virtual slot `+0x54` разрешается в `0x46C16C`, который обрабатывает CardType 2 и создаёт Fairy UI entry; прежнее утверждение об игнорировании CardType 2 относилось к другой функции `0x46CD5B` (slot `+0x124`) и было исправлено.
- .aed filename строится из FairyRow.Mesh (property 0), не непосредственно из EvolCId/EvolVar.
- Fairy index memory-corruption/crash cause не установлен. Для base FBS01 EntityIds 0–76, 140 и 141 остаются в пределах 200-byte cleared marker buffer; в прослеженных Book/registry paths другой прямой EntityId-indexed fixed array не найден. Это не исключает проблемы в не исследованных подсистемах, malformed descriptors или object lifetime.

### Что ещё не установлено

1. Установить, содержит ли save-backed descriptor из ..\Save\_%04d.dat полный roster owned Fairies или только текущий screen/UI state; найти producer этого descriptor и runtime source пяти active-slot global pointer groups. Определить условия rebuild и синхронизации при изменении roster.
2. Полная семантика открытия/закрытия Book и все keyboard/controller actions. F1-associated input action code `0x18` maps to action 7, which selects `[parent+0x64]`, constructed through `0x46FC48` with Book main vtable `0x5A6ED0`. The physical F1 binding is based on the existing user/config observation; EXE code proves the internal action path in both compared samples. `Book+0x198` is a `0x6C`-byte resource-state tween object constructed by `0x47E70C` (vtable `0x5A7300`); it updates/applies a resource state through `0x47E75C`/`0x47E7A9` and is started/stopped by `0x47E7C3`/`0x47E7D5`. Its visual purpose and direct relationship to F1 remain unresolved.
3. **Producer of `[Book+0x5C]` / `[Book+0x60]` is now identified.** In generic pre-update `0x443171`, `EDI=Book+0x44`; `0x422464` returns the enable BYTE at `[Book+0x44]`. The embedded input context is initialized by `0x4430FF` → `0x47855A` → `0x4222BA`: the constructor stores the owner pointer at `[Book+0x48]`, sets `[Book+0x44]=1`, zeroes context coordinates at `+0x18/+0x1C` (= Book `+0x5C/+0x60`) and initializes context subobject `+0x20` through `0x422676`. `0x422345` is the matching cleanup path; later enable/disable transitions are not yet fully enumerated. If nonzero, `0x4223A9` is called with `ECX=Book+0x44`; it calls Win32 `GetCursorPos` through IAT slot `0x005A5278` (import-name record `0x005C1B10`), `GetTopWindow` through `0x005A5298` (`0x005C1B00`), and `GetClientRect` through `0x005A52B0` (`0x005C1AF0`), then writes context offsets `+0x18/+0x1C`, i.e. exactly `[Book+0x5C]`/`[Book+0x60]`. `0x443171` then forwards the coordinates to `0x47869B` on `[Book+0x1C]` for child hit-testing; Book method `0x47037D` consumes the same fields for grid hit-testing. `0x4223A9` additionally calls `0x4078F1` with `[Book+0x48]+0x7D4` and a local point; that routine uses context dimensions `+0x13C/+0x140` and virtual methods on the context owner. The ranges `0x4223A9–0x422430`, `0x422464–0x422467`, and `0x443171–0x4431D7` are byte-identical across vanilla, 1366x768 baseline and BookFix samples. The Book main-object dispatch remains: F1-associated action `0x18` → internal action 7 selects `[parent+0x64]` and stores it at `[parent+0x38]`; constructor path `0x426835` creates it through `0x46FC48` with Book vtable `0x005A6ED0`; parent update `0x42824A` → `0x4431D7` → Book slot 0 `0x470460`; parent draw `0x428274` → `0x4431FA` → Book slot `+0x04` `0x470506`. `0x470460` queries action `0x0C` through `0x4070F1`/`0x417A6A` and calls `0x47037D`. `0x4431D7` also dispatches child-component slot `+0x04` through `0x478716`. The separate `0x427FAB` path dispatches root+`0x54` object vtable `0x5A5EF4`/`0x42969F`, not Book slot 0; generic `0x42588F` callsites `0x42A481` (transform helper) and `0x465C8D` (Fatal Script Error dialog) are unrelated.
4. Полное соответствие пяти видимых параметров property indices, точное имя пятого параметра, evolution label condition и descriptive-text/FBS02 lookup.
5. Runtime-проверка sparse EntityIds, пустых ячеек, re-open/rebuild, duplicate registration и обновления active deck при открытом Book. Проверка границ и перелистывания страниц относится к [BKF-007 для ZBook](../../modifications/other/book-fix-zbook.md).
6. Точная внешняя семантика некоторых resource-manager callbacks и полная renderer-side интерпретация ActorEx resources.

### Граница доказательств

Отрицательные результаты ограничены реально прослеженными функциями и диапазонами. Отсутствие найденного producer или out-of-bounds write в рассмотренном Book path не доказывает, что такого поведения нет в других игровых подсистемах. Пользовательские наблюдения и zzio references остаются отдельно маркированными и не повышают автоматически уверенность EXE-выводов.

## 9. Основные первичные материалы

- [Журнал исследования BookFix/ZBook](../../../logs/exe-analysis/bookfix-section-analysis.md) — хронология исследования модификации и проверок её интеграции с оригинальным кодом; чистые выводы об оригинальной Fairy Book остаются в этом документе.
- [BookFix / ZBook](../../modifications/other/book-fix-zbook.md) — профильное описание только уникальной реализации модификации.
- [Fairy roster, уровни и EXP](level-xp-and-fairy-roster.md) — фактические диапазоны FBS01 EntityId и сопутствующие исследования.
- [Аудит исходных FBS](../../../references/fbs-original-resource-audit.md) и [FBS schema](../../../references/fbs-schema.md) — raw data и ограничения позиционной схемы.
- [zzio reference](../../../references/zzio.md) — внешний cross-check, не доказательство идентичной реализации оригинала.


#### Manager dispatch loop and possible controller context rebinding

Server manager vtable `0x005A7990` slot `+0x1C` is `0x4BC370`. This handler receives an ESI payload pointer and iterates the dynamic pointer collection at manager+0x08 via `0x4BCFE0`, `0x4BCFF0), and `0x4BD020`. At `0x4BC4A5)/`0x4BC551` it calls each element's virtual slot `+0x1C`, passing the same ESI payload. A client-side loop contains a corresponding virtual slot `+0x1C` call at `0x4BE41A`.

The server/client controller vtables `0x005A7BA8`/`0x005A7CF8` have slot `+0x1C` targets `0x4C7F00`/`0x4CCCE0`. Server method `0x4C7F00` writes controller+0x74 from an argument-provided pointer under state guards. Client method `0x4CCCE0` does not directly write controller+0x74 in its analyzed body. If manager+0x08 collection elements have these controller vtables, the manager loop reaches the respective virtual methods; only the server method is presently established as a +0x74 rebind path.

The manager+0x08 pointer collection is distinct from the manager+0x0C indexed wrapper array. The latter is populated by `0x4BBC50)/`0x4BDD20` with wrappers constructed through `0x4C83D0)/`0x4CD0D0`; these wrappers carry a model pointer at wrapper+0x08 via `0x4CF6B0) → `0x58ED7E`. The ESI payload's relation to this wrapper array is still unknown.


#### Cross-binary verification for the current EXE trace

The controller/registry findings above were initially disassembled in `zanthp.1366x768.exe`, then byte-compared against both the original `zanthp.exe` and the BookFix target `zanthp.1366x768_book_fix.exe`.

- Original SHA-256: `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.
- 1366×768 baseline SHA-256: `b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456`.
- BookFix SHA-256: `f5436fa87ec10c1b30a904730f5af0dfc35ae37772c81c568ddedd426503a23c`.
- The following relevant ranges are byte-identical across all three samples: root-screen host constructor `0x462F61–0x463400`; host reconciliation method `0x46D282–0x46D3B0`; controller base constructor `0x4CEBC0–0x4CED50`; server +0x74 rebind method `0x4C7F00–0x4C8140`; client controller method `0x4CCCE0–0x4CD100` (not established as a +0x74 rebind); server manager dispatch `0x4BC370–0x4BC8E0`; client loop range `0x4BE3D6–0x4BE500`; and registry synchronizer `0x4CED10–0x4CEF20`.
- Fairy Book constructor range `0x46FC48–0x470407) and following range `0x47040C–0x470460) are also identical. The only difference in this tested span is the five-byte BookFix patch at `0x470407–0x47040C), the known relative JMP from `0x470407` to `.zbook+0x57` (`0x682057`).

**Scope:** the new host/controller/registry facts are not artifacts of the 1366×768 baseline; they are present in the original executable and BookFix target. The BookFix-specific behavior begins at the patched callsite `0x470407`; the constructor and synchronization code compared above remains unchanged.


#### Book grid and DAT use the same root-screen InventoryCard collection

The earlier distinction between a saved inventory list and a separate Book-visible parent registry was based on a misidentified constructor argument. The Book's +0x0C field is the root-screen pointer, not the context-wrapper pointer:

- Root-screen instance at parent+0x7320 is constructed by `0x41E99D`; rootScreen+0x7C is constructed by `0x4226D6`/`0x437E32`, serialized by `0x438306`, and rebuilt by `0x438360`.
- `0x426835` constructs the Fairy Book child through `0x46FC48` and passes rootScreen as its first argument. `0x46FC48` calls base `0x4430FF`, which stores this pointer at Book+0x0C.
- Book local-list builder `0x43870E` uses `[Book+0x0C]+0x7C`, which is exactly rootScreen+0x7C. It iterates the global database map, reads property 3/CardId, looks up each CardId in that collection through `0x4381D1`, and appends found entry pointers to Book+0x170.
- The Book grid therefore enumerates the saved InventoryCard collection; it does not use contextWrapper+0x7C. The collection is global-database-driven for candidate definitions but gated by CardId presence in rootScreen+0x7C.
- RootScreen+0x7C is the confirmed InventoryCard collection. RootScreen+0x08 points to the context wrapper, but the context wrapper's +0x7C field has not been established as a collection; its type and role remain unresolved.

**Correction:** Book-visible Fairy list and DAT InventoryCard serialization share rootScreen+0x7C. The prior claim that the Book used contextWrapper+0x7C is withdrawn.

#### Book registry population and the +0x10 state byte

With the Book owner corrected, the state-byte consumers also resolve to rootScreen+0x7C:

- `0x43870E` initializes Book+0x170, iterates the global database map, reads property 3/CardId, looks up each CardId in `[Book+0x0C]+0x7C` (rootScreen+0x7C) via `0x4381D1`, and appends found entries. The list builder itself does not test entry+0x10.
- Host-subobject method `0x46C6A4` resolves `[this-0xA8]` to rootScreen, adds +0x7C, and calls `0x4387E9`. Thus the count routine is applied to the same saved collection consumed by the Book grid.
- `0x4387E9` iterates the supplied collection, filters CardType 2, and counts only entries whose byte +0x10 == 1, using Fairy EntityId to resolve class information. This proves the common state byte is used by Book-related host queries; its exact original-game semantic (active, selected, discovered or another state) is not proven. The `zzio` label `isInUse/isUsed` remains only a structural reference.
- Host-subobject method `0x46C7B8` looks up a Fairy CardId in rootScreen+0x7C, checks the found entry's +0x10 byte, and only then takes a secondary random/effect path. Book draw method `0x470601` checks the same byte on local-list entries and draws an extra overlay when nonzero.
- The Book local list is therefore global-database-driven and rootScreen-inventory-gated. It does not directly test the +0x10 byte while building the list; that byte affects later host queries and presentation.

#### Controller sync target: root-screen InventoryCard collection

The synchronizer `0x4CED10` resolves its target as `[controller+0x74]+0x08`, then uses target+0x7C for `0x43823D`, `0x43998C`, `0x43810D`, and `0x437EC1`.

- Server initialization chain proves the initial target is rootScreen at parent+0x7320: parent constructor `0x4A272E` passes `&[parent+0x7320]` to `0x4B0D95`, which stores it at serverParent+0x3D0; `0x4BB990` wraps that pointer and `0x4CEBC0` stores the wrapper at controller+0x74.
- Client path also resolves to the same rootScreen: `0x4B0F96` stores rootScreen at clientManager+0x3D0; method `0x4B21F0` operates on a subobject at parent+0x270 and passes `[subobject+0x160]`, which equals parent+0x3D0, to `0x4BDAD0`.
- Therefore both initial server and client controller paths use rootScreen+0x7C, the saved InventoryCard collection also consumed by the Book grid.
- Server vtable slot +0x1C method `0x4C7F00` can rebind controller+0x74 under state guards. Client slot +0x1C method `0x4CCCE0` does not directly write controller+0x74 in its analyzed body; no client rebind has been identified.
- A separate model constructor `0x58ED7E` also uses the `0x4226D6` collection layout, but it is not the initial target proven by these server/client constructor chains.
- The context wrapper's +0x7C field is not the target of the initial `0x4CED10` paths; its type and semantic role remain unknown.

#### Global map source used by Book list/reconciliation

The singleton map iterated by `0x46D282` and `0x43870E` is the object at `0x005FA218`, created/retrieved by `0x489FFF` at startup. Startup immediately calls `0x48A05A` with this singleton as ECX.

- `0x48A05A` is a database-connection workflow. Its UI strings include “Connect Database at position”, “Browse for DataBase”, “*.fbs”, and default filename `_fb0x00.fbs`. It can prompt for a database path and validates/opens a selected FBS module. The actual runtime-selected file path is not statically established.
- The function uses parser/record helpers including `0x499391`, `0x499632`, `0x423942`, `0x48AD9D`, and the tree/map helpers around `0x48AE67`/`0x48AE8A`. `0x48AE67` constructs a small key/value descriptor; it is not itself the tree insertion routine. The exact full parser-to-map data flow remains to be reconstructed.
- Therefore the literal `_fb0x00.fbs` is confirmed as a default file-dialog filename, not proof that the singleton map contains FBS00 rows. Nor does it prove that the map is identical to FBS01.
- Both `0x46D282` and `0x43870E` obtain this same singleton through `0x48CF06`/`0x48CF3B` and iterate its map. They read property 3/CardId from returned records. The host reconciliation path further filters to CardType 2 and EntityId below `0x4D` before creating missing rootScreen InventoryCard entries.

**Resource cross-check:** the existing raw FBS audit identifies `_fb0x00.fbs` as a 51-entry column-name index and `_fb0x01.fbs` as the Fairy table with 79 rows. Since `_fb0x00.fbs` is only the default filename shown by the EXE's database-connect dialog, the actual file selected at runtime and the relationship between this singleton map and FBS01 remain open. Keep the EXE connection/parser path and raw FBS inventory as separate evidence until the selected module and parser resolution are established.

#### Additional root-screen InventoryCard mutation methods in the host subobject

Further direct-call enumeration of `0x437EC1` found another root-screen producer path, distinct from reconciliation method `0x46D282`:

- `0x46C560` is present in embedded host-subobject vtable `0x005A6CF0` at slot +0xEC (entry VA `0x005A6DDC`). Its receiver-relative `this-0xA8` resolves to rootScreen through host+0x0C.
- The method reads active-slot state from rootScreen+0xC0, checks/updates rootScreen+0x7C, and calls `0x437EC1(rootScreen+0x7C, -1, EntityId)` to create or obtain the Fairy entry. It then allocates a 0x324 active-slot object through `0x42CF4A`, inserts it into rootScreen+0xC0 through `0x42FB9D`, calls `0x42E0EA`, creates a secondary wrapper through `0x437F43`, and attaches it via `0x439960`.
- `0x46C663` is another host-vtable method (slot +0x68 at VA `0x005A6D58`). It builds a typed descriptor via `0x498F81` and inserts it into rootScreen+0x7C via `0x4380B4`.
- `0x46C690` is host-vtable slot +0x60 (VA `0x005A6D50`) and exposes registry/active-slot queries: it calls `0x4387E9` for a state-filtered Fairy count, `0x438B37` for a typed count/query, and `0x42FA54` against rootScreen+0xC0.
- No direct call to `0x46C560` exists in `.text`; it is a virtual entry. Generic slot+0xEC call sites exist at `0x4076FB`, `0x4091BA`, and `0x490013`, but receiver vtable identity at those sites is not proven. This establishes a callable virtual path, not a confirmed runtime trigger.

**Interpretation:** host-subobject methods `0x46D282`/`0x46C16C` and `0x46C560`/`0x46C663` mutate or query rootScreen+0x7C, the saved InventoryCard collection consumed by the Book grid. No access to contextWrapper+0x7C is shown in these methods.

#### Directly called root-screen InventoryCard mutation from the host component (`0x4665AD`)

A directly called producer path into rootScreen+0x7C was reconstructed from the root-screen host component:

- Root-screen host constructor `0x462F61` receives rootScreen as arg1. It constructs the embedded subcomponent at host+0x150 through `0x463474`, passing rootScreen as arg1; `0x463474` stores it at subcomponent+0x00. Thus `[this]` inside `0x4665AD` is rootScreen.
- Direct caller `0x4652F1` sets `ECX=host+0x150` and calls `0x4665AD`. The call is reached when host+0x160 is positive and `0x42CEED(host, 0)` returns 3. `0x42CEED` returns the DWORD at host+0x14 after updating a referenced object's +0x58 state byte and global pointer `0x005F956C`; other callers compare it against object/type-like constants. The meaning of value 3 in this branch remains unknown.
- `0x4665AD` computes a per-entry index from this+0x28, reads CardType from a 0x14-byte-stride table beginning at this+0x130, and reads source CardId from this+0x24. It first finds the source in rootScreen+0x7C through `0x4381FF` and decrements/removes it through `0x4380B4` using state byte 0 and the per-entry amount.
- It resolves a destination database record through singleton `0x489FFF`/`0x428379`, reads property 3 via `0x492980`, and dispatches by CardType: type 2 → `0x437EC1` (Fairy entry), type 1 → `0x437F43`, type 0 → `0x437FC2`. Passing -1 as atIdx appends the destination entry.
- It then updates host-local state through `0x463643`, `0x466704`, `0x4666CD`, and `0x422453`.

**Interpretation:** this is a typed consume/decrement-and-create operation over the saved rootScreen InventoryCard collection. It is not a separate Book-local or context-wrapper registry. The exact gameplay feature name remains unproven.

#### Root-screen InventoryCard consumer in the host component (`0x4676B6`)

The host component also contains a direct consumer of rootScreen+0x7C:

- Parent state handler calls `0x4676B6` at `0x464FBB` with `ECX=host+0x300`. Constructor `0x46366C` stores rootScreen at subcomponent+0xCC and the pointer `rootScreen+0x08` (context wrapper) at subcomponent+0xD4.
- `0x4676B6` queries rootScreen+0x7C through `0x43808D`, passing constant key `0x0A` (10). `0x43808D` builds a descriptor through `0x498F81` and calls `0x438199`; the latter returns a matching entry only when CardId at entry+0x04 and state byte at entry+0x10 match the descriptor.
- Presence of this descriptor-key-10 entry controls allocation/setup of a local UI object. This is a rootScreen InventoryCard presence check, not a query against the context wrapper's +0x7C field.
- The semantic identity of descriptor key 10 and the UI action gated by its presence remain unresolved.

#### DAT load-time active-slot pointer fix-up (`0x439ED1` / `0x4399CA`)

The end of DAT inventory rebuild performs a pointer fix-up for active Fairy slot objects; this is separate from Book registry population:

- After `0x438360` rebuilds rootScreen+0x7C and active slots at rootScreen+0xC0, it iterates active-slot objects through rootScreen+0xD0 (`0x438451–0x438473`). For each active-slot object it reads the Fairy record pointer at activeSlot+0x284 and calls `0x439ED1`, passing the rebuilt rootScreen collection.
- `0x439ED1` loops four positions. For each position whose stored index at activeSlot+0x18+index is not `0xFFFFFFFF`, it calls `0x4399CA` with the collection and that index, then stores the returned pointer at activeSlot+0x28+index.
- `0x4399CA` calls `0x43823D` when the cached pointer is null. `0x43823D` indexes the collection's internal pointer array at collection+0x10 by the supplied index and returns the entry pointer. This is an atIdx/index-based relink, not a CardId lookup.
- Thus active-slot objects contain four serialized/indexed references at +0x18..+0x24 and four runtime pointer caches at +0x28..+0x34. After load, the pointer caches are reconstructed from the rebuilt rootScreen+0x7C collection using the stored indices.
- This fix-up is confined to rootScreen+0x7C, which is also the collection consumed by the Book grid. It does not access contextWrapper+0x7C; the type and role of that field remain unknown.


## Critical collection-owner correction (2026-12-31)

A constructor-argument audit corrected the earlier claim that Book+0x0C points directly to the context wrapper. It points to the root-screen instance.

- `0x41E99D` constructs rootScreen at parent+0x7320 with contextWrapper as arg1. Root-screen constructor stores contextWrapper at rootScreen+0x08 and constructs rootScreen+0x7C.
- `0x41E99D` then constructs the host component at rootScreen+0x188 through `0x426835`. That constructor passes rootScreen as the first argument to `0x462F61`; `0x4430FF` stores it at host+0x0C.
- The same `0x426835` call constructs the Fairy Book through `0x46FC48`, passing rootScreen as its first argument; its base `0x4430FF` stores it at Book+0x0C.
- Consequently, `host+0x0C == Book+0x0C == rootScreen`. The Book grid builder `0x43870E` uses `[Book+0x0C]+0x7C == rootScreen+0x7C`, the same collection serialized by DAT.
- Host embedded-subobject methods `0x46D282`, `0x46C560`, `0x46C663`, `0x46C690`, root-screen host methods `0x4665AD`/`0x4689B7`, and consumer `0x4676B6` therefore operate on or query rootScreen+0x7C, not contextWrapper+0x7C.
- The context wrapper's +0x7C field is not shown to be a collection at all; its type and semantic role remain open.

**Withdrawn:** the previous split “DAT InventoryCard collection = rootScreen+0x7C” versus “Book-visible registry = contextWrapper+0x7C” was incorrect. The Book grid and DAT use the same rootScreen+0x7C collection.
#### Active-slot manager binding lifecycle (`host+0xB08` ← `rootScreen+0x294`)

The manager pointer consumed by `0x4689B7` has a concrete binding path:

- `0x463E44` is a host-component method. If host+0xB08 is null, it loads the manager pointer from `[rootScreen+0x294]` (rootScreen is `[host+0x0C]`) and stores it at host+0xB08. It also reads manager+0x13C and calls `0x49629F` as part of setup.
- `0x463E44` has direct callers at `0x427366`, `0x4273B1`, `0x4273C5`, `0x427438`, and `0x463DEC`. The last caller is a host state transition helper: `0x463DE5` calls `0x463E44(1,-1)`, then calls `0x46400D` with state value 3 and `0x469973`.
- The rootScreen+0x294 field is managed by a pair: `0x421775` stores the supplied manager pointer at rootScreen+0x294, stores `[manager+0x74]` at rootScreen+0x298, and sets byte rootScreen+0x488 to 1; `0x421792` clears rootScreen+0x294 and +0x488 when its argument matches the current manager.
- The host embedded-subobject method beginning at `0x46B2E4` (the setter call is at block `0x46B37C`) calls `0x421775` with ECX=rootScreen and argument `[this+0xA54]`. Thus the manager object held by the embedded subobject is published to rootScreen+0x294. Before publishing, it calls `0x421792` with the current rootScreen+0x294 pointer; if the supplied pointer matches, `0x421792` clears rootScreen+0x294 and byte +0x488, after which `0x421775` publishes the new manager.
- The matching +0xA54 field is initialized to zero by `0x428621`; `0x429251` and `0x42928F` set it to an object returned by `0x5550F8` using the resource/source at +0xA64; `0x4292DF` clears it through `0x555351`, and `0x4292FF` also resets +0xA58. These helpers are called by UI paths including `0x428AF8`, `0x4774D2`, `0x4774F9`, and `0x478F12`. The exact constructor/receiver identity linking all these +0xA54 operations to the same embedded subobject is still being checked.
- `0x4689B7` then uses host+0xB08 as the active manager: selected index at manager+0xF4, active-slot collection at manager+0xC0, and active-slot object record pointer at +0x284. It creates/updates the corresponding Fairy entry in rootScreen+0x7C and ensures the rootScreen active-slot object at rootScreen+0xC0.

**Lifecycle interpretation:** an embedded UI/model object is created or rebound at subobject+0xA54, published to rootScreen+0x294, copied into host+0xB08 by `0x463E44`, and then consumed by `0x4689B7` during state case 3. This closes the previously open host+0xB08 setter. The exact semantic identity of the manager object and the UI meaning of the triggering states remain unresolved.
**State-3 activation path:** `0x463DE5` is directly called from `0x427483`. Immediately before that call, the parent handler reads the selected object from `[argObject+0xE0][argObject+0xF4]`, passes it to `0x42CAA2` through the UI subobject at `[this+0xD4]`, and then invokes `0x463DE5` on the host component pointer at `[this+0x38]`. `0x463DE5` calls `0x463E44(1,-1)`, sets host state to 3 through `0x46400D`, and calls `0x469973`. This gives a concrete transition from a selected object in the parent UI list into the host state-3 path consumed by `0x4689B7`. The exact user-facing action label remains unknown.
#### Binary identity check for the reconstructed lifecycle

The newly traced constructor, collection, state-machine and manager-binding ranges were compared byte-for-byte across `zanthp.exe`, `zanthp.1366x768.exe`, and `zanthp.1366x768_book_fix.exe`. All tested ranges are identical in all three binaries:

- `0x41E99D–0x41EA70`, `0x426835–0x4269D0`, `0x462F61–0x463474`
- `0x463DE5–0x46400D`, `0x463E44–0x46400D`, `0x421775–0x4217A0`
- `0x46B2E4–0x46B3B2`, `0x4689B7–0x4693C1`, `0x4665AD–0x466704`
- `0x4676B6–0x4683C1`, `0x46D282–0x46D35C`, `0x46C560–0x46C663`

This confirms that the corrected rootScreen/Book pointer chain and the active-manager lifecycle are present unchanged in the original executable, the 1366x768 baseline and the BookFix build.
**Additional rootScreen+0x294 manager sources:**

- Server/game-state handler at `0x4AE6DA` sets rootScreen+0x294 through `0x421775`, passing the manager object in ESI. Immediately before publication it obtains the selected active-slot object from the manager's array at +0xE0 using selected index +0xF4, then calls `0x42E817` with that active-slot object and rootScreen.
- `0x42E817` checks the active Fairy record at activeSlot+0x284 and queries rootScreen+0x7C for descriptor keys `0x11`, `0x12`, and `0x13` (17, 18, 19) through `0x43808D`. It stores the chosen key at activeSlot+0x28C. This is an active-Fairy-dependent inventory presence check, not an amount check.
- Client-side handler at `0x4AF0FA` obtains a manager object through `0x43AF97`, which iterates a collection and matches each object's +0x74 value against the rootScreen+0x298 key, then publishes the manager through `0x421775` to rootScreen+0x294.
- UI-side conditional path at `0x474E97` compares a candidate manager against rootScreen+0x294; it can replace it through `0x421775`, or clear the current binding through `0x421792` when the candidate matches.
- These paths confirm that rootScreen+0x294 is a manager object with selected index +0xF4 and active-slot pointer array at +0xE0 (the +0xC0 subobject's internal array at +0x20). `0x4689B7` consumes exactly this layout through host+0xB08.


#### FBS module reader primitives (`0x499391` / `0x499632`)

The database-connect path reaches a reusable binary stream reader and a small parser object. This is useful for reconstructing the singleton map's source, but it does not yet identify the actual file selected at runtime.

- Parser constructor `0x499391` installs vtable `0x005A7750`, stores a BYTE mode/type at +0x04, clears +0x08/+0x0C/+0x10, and returns a parser object.
- Parser method `0x499632` reads header values through `0x41906D` (DWORD reader), then loops over a count and builds 0x10-byte descriptor records. Each record contains several DWORD fields and may allocate/read a variable-length payload. Exact meanings of these fields are not yet established.
- Stream method `0x419027` performs a byte-counted read using the file/stream state at +0x20/+0x24; it uses the Windows `ReadFile` import when no buffered reader is present and `0x419AB8` for the buffered path.
- `0x41906D` wraps a 4-byte read; `0x41907B` wraps a 1-byte read; `0x4190B1` reads a DWORD length followed by that many bytes and null-terminates the temporary buffer.
- The database-connect workflow `0x48A05A` constructs parser object `0x499391` and invokes `0x499632` on the selected stream. Later map/tree helpers consume the parsed descriptors.

**Limit:** this reconstructs reader primitives and the shape of one parser descriptor, not the full FBS record schema. Field meanings, file selection, table identity and the path from parsed descriptors to the Book's property-3/CardId records remain open.
#### Manager binding unbind/rebind contract and cleanup paths

Reinspection of all statically visible calls to `0x421792` and `0x421775` refines the manager lifecycle contract:

- `0x421775(rootScreen, manager)` unconditionally writes manager to rootScreen+0x294, copies manager+0x74 to rootScreen+0x298, and sets byte rootScreen+0x488 to 1. It dereferences manager+0x74 without a null check; callers must supply a valid manager.
- `0x421792(rootScreen, candidate)` clears rootScreen+0x294 and byte rootScreen+0x488 only when candidate equals the currently published manager. It does **not** clear rootScreen+0x298. This is a conditional unbind, not a full reset of all binding metadata.
- RootScreen constructor `0x41E99D` initializes +0x294 and +0x298 to zero at `0x41EA51`/`0x41EA57`, and initializes +0x488 to zero at `0x41EBC2`. Thus the retained +0x298 key is only meaningful after a manager has been published.
- Client-side handler path `0x4AF0FA` reads the retained rootScreen+0x298 key, searches a manager collection through `0x43AF97` for an object whose +0x74 equals that key, and republishes the result with `0x421775`. This is a real client-side manager re-resolution/rebind path; the earlier knowledge-register statement that no client rebind had been found is outdated.
- `0x43AF97` explicitly returns null if iteration ends without a matching manager. The `0x4AF0FA` path does not test EAX for null before passing it to `0x421775`, whose first operation dereferences manager+0x74. The static code therefore relies on an invariant that a matching manager exists at this transition, or contains a potential null-dereference path. Runtime reachability of the no-match case is not established.
- Clear/unbind callsites include rootScreen reset `0x42101B` (before clearing active slots and InventoryCard collection), the DAT-backed rebuild path around `0x420F0E`, embedded-subobject state/manager transition `0x46B564`, UI state paths `0x474D4A`/`0x474EAB`, and client-side handler transition `0x4B12AE`. `0x46B2E4` explicitly clears the currently published manager via `0x421792` before publishing its +0xA54 candidate through `0x421775`.
- The server/game-state publication at `0x4AE6DA`, client rebind at `0x4AF0FA`, UI/embedded publication at `0x46B2E4` and conditional UI path around `0x474E97` all converge on the same rootScreen+0x294 field. The manager's +0x74 value is copied to +0x298 and used as a lookup key by the client path.

**Transfer contract:** a compatible implementation must preserve the identity comparison on unbind, the distinction between current manager pointer (+0x294), retained lookup key (+0x298), and validity byte (+0x488), plus the ordering of clear → publish during replacement. Clearing +0x294 alone is not equivalent to resetting the binding record because the client path can use +0x298 to find a replacement manager.


#### Manager lookup key identity: generated object ID at +0x74

The retained rootScreen+0x298 key is not an arbitrary payload copied from a manager. The constructor chain shows it is the manager object's generated identity value:

- `0x58F3A3` allocates a 0x1CC-byte object and constructs it through `0x474834`; the returned object is inserted into the owning collection at owner+0x10 through `0x43C03A`.
- `0x474834` calls base constructor `0x4226D6` with type value 3, then sets the derived vtable to `0x005A71C4`. It initializes the object's nested +0x100 structure and related fields.
- `0x4226D6` calls `0x4242E3`. That base constructor stores the supplied type value at object+0x10, initializes other base fields, reads the DWORD at global `0x005C8158` into object+0x74, and increments `0x005C8158`.
- The same `0x4226D6` constructor initializes the five-slot subobject at object+0xC0 through `0x42F947`; the manager's selected-slot index is later read at +0xF4, and its pointer array is the internal array reached at +0xE0.
- Therefore, for objects created through this constructor chain, +0x74 is a generated per-object identity/serial, and rootScreen+0x298 stores that identity when the object is published. Client re-resolution through `0x43AF97` matches candidate objects by this generated identity.
- The only direct code references to global `0x005C8158` found in `.text` are its read and increment in `0x4242E3`. Its initial value and wraparound behavior are not established.
- `0x58F3A3` has callers in several workflows (`0x4A7CBB`, `0x4AE869`, `0x58F634`, `0x58F86E`); these callers create/obtain the same structurally typed object through the shared constructor. Their complete gameplay roles are not yet established.

**Interpretation:** rootScreen+0x298 is a stable lookup key for a generated object identity, not a raw pointer and not necessarily a network/player ID. The server and client can hold different object instances while resolving the same logical manager identity through this serial value; whether all these paths share the same lifetime domain remains to be validated.



#### Host manager subobject identity resolved; prior +0xA54 association corrected

The exact receiver of the Book host manager-binding methods is now established from the original EXE constructor and vtable:

- Root-screen host is constructed at `rootScreen+0x188` through `0x426835`, which calls `0x462F61` with rootScreen. Base constructor `0x4430FF` stores rootScreen at `host+0x0C`.
- `0x462F61` initializes the host state fields, including `host+0xB08 = 0` at `0x4630A1`. At the end of construction it installs host vtable `0x005A6E3C` at `host+0x00` and the embedded manager subobject vtable `0x005A6CF0` at `host+0xB4` (`0x463165–0x463172`).
- Therefore, for the embedded subobject pointer `sub = host+0xB4`, `sub-0xA8 == host+0x0C == rootScreen`, and `sub+0xA54 == host+0xB08`. This is the exact pointer arithmetic used by `0x46B2E4`.
- The pointer at vtable `0x005A6CF0 + 0x2C` is `0x0046B2E4`. That method reads candidate manager from `[sub+0xA54]`, conditionally unbinds the current manager with `0x421792(rootScreen, rootScreen+0x294)`, then publishes the candidate with `0x421775(rootScreen, candidate)`. The earlier description of this as a generic host embedded-subobject path is now tied to the actual host constructor and vtable.
- `0x463E44` is the host-side rebind/setup method. If `host+0xB08` is null, it copies `[rootScreen+0x294]` into `host+0xB08`, then uses the manager subobject at `+0x13C` and calls `0x49629F` as part of setup. If the pointer is already present, it takes the existing-binding path through `0x48EFFD`.
- The host state handler `0x4689B7` consumes `host+0xB08`; it reads selected index `manager+0xF4`, active-slot array through `manager+0xC0`, and active-slot Fairy record at `+0x284`. The pointer therefore has the same role across bind, state update and active-slot lookup.
- Host cleanup `0x463FFE` clears `host+0xB08` and `host+0xB5C`; it is called from several host lifecycle paths. State transition block `0x468D15–0x468D3A` also clears `host+0xB08` and sets `host+0xB0C = 4.

**Correction to the earlier +0xA54 interpretation:** `0x428617`, `0x429251`, `0x42928F` and `0x4292DF` belong to a different object family. `0x428617` installs vtable `0x005A5ED8` at its own object base; its known constructors place that object at another owner+0x1C. Its own `+0xA54` is initialized/assigned/released by the `0x4292xx` helpers. It is not the host subobject at `host+0xB4` (vtable `0x005A6CF0`) and must not be cited as the initializer/setter for `host+0xB08`. The two objects happen to use the same relative offset, but the receiver identities and vtables differ.

**Still unresolved:** where the host's initial manager candidate is first published into `rootScreen+0x294` for each single-player/UI path; existing server/client/UI publishers are known, but their complete lifecycle relation is not yet unified. The separate `0x005A5ED8` object family and its own `+0xA54` binding should remain a distinct investigation.

#### Fairy Book object lifecycle and details-child ownership

The Book's main object, its child manager, the local card list and the details panel have distinct ownership and cleanup paths.

**Main Book object (`0x46FC48`, size argument 8):**
- Constructor calls base `0x4430FF` with rootScreen, which stores the rootScreen pointer at `Book+0x0C` and constructs the generic child manager at `Book+0x1C`.
- It initializes the local card list at `Book+0x170` as empty, clears the details-child pointer `+0x164`, clears the resource pointer `+0x180`, initializes layout/scroll fields `+0x184/+0x188/+0x18C/+0x190`, and sets selected CardId `+0x194 = -1`.
- The Book constructor also creates/adds its ordinary child UI objects through the manager at `+0x1C`; this is separate from the direct details-child pointer at `+0x164`.

**Layout/initialization (`0x47065D`):**
- If `Book+0x164` is null, it allocates a `0xB90`-byte details child, calls `0x487A22` with rootScreen, stores the result at `+0x164`, and configures its geometry through `0x4886F6` (`+0x138/+0x13C` in the child). This is lazy creation during the Book layout/initialization path, not in the Book constructor itself.
- It builds the Book's local display list by calling `0x43870E(rootScreen+0x7C, &Book+0x170)`. This list is a separate snapshot/vector used by the Book UI; the rootScreen collection remains the authoritative InventoryCard collection.
- It resets `Book+0x194` to `-1` and queries rootScreen+0x7C for card keys `0x1D`, `0x3B`, and `0x3E` to update three Book UI flags.

**Selection, input and update:**
- `0x47037D` maps mouse coordinates to a grid CardId, searches the Book's local inventory-card list for an entry with that CardId, and calls `0x487EDC` on the details child when the CardId changes. It then reads the selected CardId back through `0x407781` and stores it at `Book+0x194`.
- `0x470460` delegates input to the details child through `0x487C1E`, updates the Book's `+0xB4` timer/widget through `0x477D23`, then processes the base/root input path.
- `0x470506` is the Book update method: updates the `+0xB4` widget, resource at `+0x180`, invokes Book-local update `0x470547`, updates the details child through `0x487C5F`, updates the generic child manager at `+0x1C` through `0x4786D5`, and updates another base-owned object at `+0x44`.

**Cleanup and destruction:**
- `0x47087B` is a distinct cleanup method. It releases the resource object at `+0x180`, calls the details child destructor body `0x487B3A` and frees the object at `+0x164`, then releases the auxiliary child/reference at `+0x198` through `0x47E7D5`. The exact framework event that invokes this cleanup method is not yet established.
- Book deleting-destructor wrapper `0x470323` calls destructor body `0x47033F`. The body resets the vtable, destroys the local list at `+0x170` through `0x489CF0`, then calls base destructor `0x443163`.
- Base destructor `0x443163` resets the base vtable and delegates to child-manager destructor `0x4785AF` on `Book+0x1C`. `0x4785F1` walks the manager's child pointer array and invokes each child's virtual destructor slot before freeing the manager's internal storage. Thus the six ordinary UI children are owned by `+0x1C`, not by the details-child pointer.

**Details child (`0x487A22`, allocation size `0xB90`):**
- Constructor stores the supplied rootScreen pointer at child `+0xD4`; it follows `rootScreen+0x08` to the context wrapper and derives resource pointers at child `+0x130/+0x134` from contextWrapper resource regions `+0x1340/+0x1280`.
- It initializes nested child/resource state at `+0x140`, `+0x144`, `+0x148`, plus per-section UI/string fields from `+0xDC` through `+0x11C`; it initializes the selected/detail CardId at `+0x12C = -1`.
- Destructor body `0x487B3A` first cleans nested pointers via `0x487BD3`, releases the `+0x148` subobject, destroys the per-section fields, and calls the base destructor `0x5658A8`.
- Layout setter `0x4886F6` stores child width/height at `+0x138/+0x13C` and forwards them to the layout subobject at `+0x3C`.

**Ownership summary:** Book owns the local display list, resource pointer, auxiliary reference and details child directly; the generic child manager at `+0x1C` owns the ordinary child widgets; the details child in turn owns its nested objects. These are separate lifetime domains and should not be collapsed into one generic child list when reconstructing Book behavior.

**Not yet established:** the precise parent event that calls `0x47087B`; whether all Book-close paths call it before deleting the main object; the detailed meaning of each nested details-child field and which one owns the Fairy model preview; and whether the low-HP crash/Health-rating patch-note claims touch this details-child path.

#### Fairy Book Hit Points rating: MHP lookup and lower-bound failure

The original EXE's first Fairy Book rating is generated by the selected-card details path:
- `0x470460` routes input to `0x47037D`; the latter computes the card under the cursor and, when the selected local item changes, calls `0x487EDC` on `Book+0x164`.
- `0x487EDC` stores the selected CardId at details-child `+0x12C`, then `0x487E1C` resolves the corresponding FBS01 row by matching CardId (property index 3).
- `0x470547` draws the inventory grid and active markers but does not read MHP. The rating is evaluated for the selected/hovered Fairy, not for every inventory entry merely because it is present.

`0x487EDC` calls `0x4929B7`, which reads FBS01 property `0x10` (fallback value 5 if absent). The same routine reads properties `0x13`, `0x14`, and `0x15` through `0x492AC8`, `0x492AE7`, and `0x492B06` for the other stat ratings.

**Original formula:** property `0x10` is clamped to 500 if greater, divided by 100 using signed integer division, then decremented by 1 to index a five-entry pointer table at `0x005CAE98`. The entries render one through five filled `{1017}` markers, with the remaining positions rendered as `{1018}`.

**Exact instruction-level location and static lower-bound patch candidate (2027-01-02):** The getter at `0x4929B7` only returns the property DWORD in EAX (or fallback 5); the rating transform is in its caller `0x487EDC`. The caller reads MHP at `0x487F43`, clamps it to 500 at `0x487F48–0x487F5E`, divides by 100 at `0x487F60–0x487F64`, copies the quotient to EBX at `0x487F6E`, then executes `DEC EBX` at `0x487F70`. EBX is the local table index subsequently consumed by `PUSH DWORD PTR [EBX*4+0x005CAE98]` at `0x487FA3`. Thus the fault-producing instruction is the one-byte decrement, not the MHP accessor.

A minimal static patch candidate was assembled against the vanilla executable (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`). It redirects `0x487F70` to the 14-byte NOP alignment gap at `0x4B4622–0x4B462F`. The stub performs `DEC EBX; JNS +1; INC EBX`, replaying the displaced call to `0x48CF42` and jumping back to `0x487F76`. For the valid nonnegative MHP domain, this changes only quotient-zero cases (MHP 0–99) from index -1 to index 0; indices for MHP 100 and above remain unchanged. The cave is between a RET at `0x4B4621` and the next function beginning at `0x4B4630`; a full disassembly search found no existing branch/call target to `0x4B4622`. The same original five entry bytes and 14-byte NOP gap are present in the supplied 1366x768, BookFix, clear, and itemfx prototype binaries.

**Patch status:** this is a statically assembled candidate, not a runtime-validated fix. It assumes FBS01 MHP is nonnegative; malformed negative values are not normalized by this compact stub. Runtime confirmation and testing at MHP 1, 99, 100, 199, 200, and 500 remain required.

| FBS01 MHP | Index | Rating |
|---:|---:|---:|
| 0–99 | -1 | Invalid table access |
| 100–199 | 0 | 1/5 |
| 200–299 | 1 | 2/5 |
| 300–399 | 2 | 3/5 |
| 400–499 | 3 | 4/5 |
| 500+ | 4 | 5/5 |

For MHP 0–99, the computed index is `-1`; the pointer read comes from `0x005CAE94`, immediately before the table. That DWORD is `0x00006425`. The following `0x535070` helper copies from its source C-string pointer, so this value is passed as a low-address string pointer and dereferenced. This is a statically demonstrated invalid-pointer path and a strong access-violation candidate. If property `0x10` is absent, getter fallback 5 also yields index `-1`.

**Important qualification:** the value is FBS01 MHP (maximum/base Hit Points), not current runtime HP. The identified path is reached when the card is selected/hovered; the generic grid-building loop does not evaluate it for all entries. Thus the precise static trigger is selecting a Fairy with MHP below 100 (or missing MHP), not simply having any Fairy with current HP below 100 in inventory.

**External corroboration only — zzio is not original source:**
- `zzio/db/FairyRow.cs`: `FairyRow.MHP` maps to `row.cells[16]`.
- `zzre/game/systems/ui/ScrBookMenu.cs`: UID `0x3D26ACB1` is labelled Hit Points; `CreateSidebar` computes `Math.Min(500, fairyRow.MHP) / 100`.
- `zzre/game/uibuilder/UIBuilder.cs`: `GetLightsIndicator` creates `value` filled markers and `5-value` empty markers. This formula has no `-1` offset and therefore does not reproduce the original EXE's negative index for MHP below 100.

**Still open:** actual MHP values in the user's FBS01 dataset; whether the separate patch-note bands 149/150–299/300–449/450–599/600+ belong to a later patch; and runtime confirmation of the access violation.

#### Other Fairy Book rating fields and exact FBS01 property map

The remaining stat lookups in `0x487EDC` are direct field-index reads rather than the MHP scaling calculation:
- `0x4929B7` → property `0x10` (16), fallback 5: MHP.
- `0x492AC8` → property `0x13` (19), fallback 0: movement speed.
- `0x492AE7` → property `0x14` (20), fallback 0: jump power.
- `0x492B06` → property `0x15` (21), fallback 0: critical-hit rating.
- `0x492A63` → property `0x0F` (15): Info text.
- `0x492A88` and `0x492AA8` → properties `0x11` (17) and `0x12` (18): evolution class/variant fields used for the evolution text path.

All four rating categories reuse the five-entry marker table at `0x005CAE98`. The three enum-style ratings are used directly as indices and their accessors default to zero when the field is absent. MHP is the exceptional one: it is converted by `min(MHP,500)/100 - 1`, and its accessor defaults to 5. This makes the MHP branch the specifically confirmed negative-index path; out-of-range enum data could still produce an invalid index, but that is a separate malformed-data case.

**UID discrepancy against zzio:** the original EXE uses label UID `0x82D2BCB1` for the fourth rating at `0x4880A1`; `zzre/game/systems/ui/ScrBookMenu.cs` currently lists `0xB6CA5A11` for its fourth `UIDStatNames` entry (`Special`). The first three stat UIDs align with the corresponding zzio comments, but the fourth does not. Do not silently substitute the zzio UID when documenting the original EXE.

**FBS01 schema cross-check:** `zzio/db/FairyRow.cs` maps indices 15–21 as `Info`, `MHP`, `EvolCId`, `EvolVar`, `MovSpeed`, `JumpPower`, and `CriticalHit`. The original EXE's accessors use the same numeric indices for these fields. This is a strong schema cross-check, while remaining an external reimplementation reference rather than proof of identical code.

#### Selected Fairy preview: asset path and nested-object lifecycle

The details child does more than format the stat labels: on every selected-card change it rebuilds a resource bundle and two associated preview instances from the selected FBS01 row.

**Selection replacement order (`0x487EDC`):**
- If the requested CardId equals child `+0x12C`, the method returns without rebuilding.
- Otherwise it first calls `0x487BD3`, which destroys Wings at `+0x144` first, then Body at `+0x140`, through their virtual destructor slots; it then resets `+0x12C` to `-1`, clears the row pointer `+0xD8`, and clears the child's primary preview references.
- It then stores the new CardId, resolves the FBS01 row via `0x487E1C`, and stores the selected row pointer at `+0xD8`.

**FBS01 mesh and asset path:**
- `0x492920` returns FBS01 property 0 (Mesh). The selected-card path uses this value to compose asset paths.
- The original EXE contains and uses these path components in this routine: `..\Resources\Models\ActorsEx\`, `..\Resources\Textures\ActorsEx\`, `.dff` and `.aed`; the format string at `0x005C69FC` is `%s%s%s`.
- The composed paths are passed through the file/resource wrapper constructor `0x41893C`; the wrapper's open/read helpers include `0x418B44` and its related `0x4189BC/0x418Cxx` routines. The wrapper maintains two path strings and file-handle state.
- The details child owns an ActorEx resource bundle at `+0x148`, constructed by `0x560856`. `0x560905` refreshes/parses a new ActorEx description into this bundle; `0x560B5C` is the bundle cleanup/destructor and releases the Body/Wings animation pools at `+0x524` and `+0xA40`.

**Preview instances:**
- After preparing the resource bundle, `0x487EDC` creates two associated objects and stores them at details-child `+0x140` and `+0x144`. Their creation path includes `0x560E6A`; they are attached to the bundle through `0x40717C/0x560F44`.
- `0x560D88` and `0x560DC5` expose the Body/Wings animation-pool objects; `0x560D8F` and `0x560DCC` expose the Body/Wings model-filename strings.
- `0x487C1E` forwards the input/update value to both preview instances through `0x560EE3`, then forwards the event to the details child base handler.
- `0x487C5F` is the details-child frame/render update. It checks that a selected CardId and preview objects exist, then uses the stored row/resource context and the `rootScreen+0x08` context wrapper to update the displayed detail panel.
- The details-child destructor `0x487B3A` calls `0x487BD3` to destroy Wings `+0x144` before Body `+0x140`, then releases the bundle at `+0x148` through `0x560B5C`.

**Ownership/lifecycle consequence:** `+0x148` is a reusable resource bundle owned by the details child; `+0x140/+0x144` are per-selection preview instances. Selection changes destroy the old instances before building new ones, with Wings destroyed before Body because Wings is attached to Body. Destroying the details child follows the same order before releasing the bundle. These are separate from the Book main object's generic child manager at `+0x1C`.

**Not yet established:** the exact final rendering call that submits the preview instances to the scene; consumers of `HeadBoneID` and `EffectBoneID`; whether all `.aed`/`.dff`/`.ska` assets are opened eagerly or lazily; and the final texture filename-resolution path.

#### ActorExDescriptionFile: Body/Wings models, animation pools and bone attachment

Further tracing of the resource bundle parser (`0x560905` → `0x560BFE`) resolves the previously unknown roles of the two preview instances.

**FBS01 Mesh → ActorEx description:**
- `0x487EDC` reads FBS01 property 0 (Mesh) through `0x492920` and composes the description path under `..\Resources\Models\ActorsEx\` with extension `.aed`.
- The description file is parsed as key/value data by resource bundle `BookDetails+0x148`. The parser recognizes these exact keys:

| ActorEx key | Bundle field / meaning |
|---|---|
| `ActorExDescriptionFile` | Entry that identifies the description-file section. |
| `ModelFilename_Body` | Body model filename string at bundle `+0x10`. |
| `ModelFilename_Wings` | Wings model filename string at bundle `+0x52C`. |
| `AnimationPoolID_Body` | Body animation-pool ID at `+0x528`. |
| `AnimationFilename_Body` | Body animation entries: count `+0x20`, records from `+0x24` (stride `0x10`), associated IDs from `+0x424` (stride 4). |
| `AnimationPoolID_Wings` | Wings animation-pool ID at `+0xA44`. |
| `AnimationFilename_Wings` | Wings animation entries: count `+0x53C`, records from `+0x540` (stride `0x10`), associated IDs from `+0x940` (stride 4). |
| `AttachWingsToBone` | Bone ID stored at bundle `+0x04`; consumed by the Body/Wings attachment call. |
| `HeadBoneID` | Bone ID stored at bundle `+0x08`; use not yet traced in this Book path. |
| `EffectBoneID` | Bone ID stored at bundle `+0x0C`; use not yet traced in this Book path. |
| `EOS` | Terminates the ActorEx description key scan. |

**Animation-pool construction (`0x560BFE`):**
- If Body `AnimationPoolID_Body` is not `-1` and Body animation count is positive, the routine allocates an animation-pool object at bundle `+0x524`. It loads each Body animation filename from the record array and its associated ID through `0x4165C9`, composing paths under `..\Resources\Models\ActorsEx\` with extension `.ska`.
- It performs the corresponding operation for Wings when `AnimationPoolID_Wings != -1` and the Wings animation count is positive, storing the pool at `+0xA40` and reading records from `+0x540` / IDs from `+0x940`.
- Bundle cleanup `0x560B5C` destroys both pool objects and clears the Body/Wings model strings and animation arrays. Thus `+0x524` and `+0xA40` are Body and Wings animation pools, not generic file handles.

**Model instance creation and attachment (`0x487EDC`):**
- The method reads `ModelFilename_Body` through `0x560D8F`, composes a `.dff` path under `..\Resources\Models\ActorsEx\`, and constructs the Body preview instance at details-child `+0x140` using the Body animation pool returned by `0x560D88` (`bundle+0x524`).
- It reads `ModelFilename_Wings` through `0x560DCC`, composes the corresponding `.dff` path, and constructs the Wings preview instance at details-child `+0x144` using the Wings animation pool returned by `0x560DC5` (`bundle+0xA40`).
- `0x40717C` returns bundle `+0x04` (`AttachWingsToBone`). `0x560F44` receives the Wings instance, Body instance and this bone ID, then calls `0x413A6B` on the underlying scene/model object. This confirms that the second preview instance is attached to the first at the configured Body bone.
- The code then applies initial transform/scale values to the Body instance and stores references to Body and Wings in the details child. `0x487BD3` destroys both when the selected Fairy changes; `0x487B3A` destroys them when the details child is destroyed.

**Path evidence and correction:**
- Confirmed Book path constants are `.aed` for the ActorEx description, `.dff` for Body/Wings models, `.ska` for animation files, and the directory roots `..\Resources\Models\ActorsEx\` and `..\Resources\Textures\ActorsEx\`.
- The Book routine constructs a temporary string from the Textures/ActorsEx root, but the current call trace does not show that string passed to the Body/Wings instance constructors. The `.bmp` constant at `0x005C8380` has no reference from this Book detail path (its observed use is elsewhere at `0x00432BB3`). Withdraw the earlier attribution of `.bmp` as a confirmed extension used by this Book routine; texture filename resolution remains open.

**What is now established:** the Fairy Book's selected-card preview is a composite ActorEx built from an `.aed` descriptor, one Body `.dff`, one Wings `.dff`, separate Body/Wings `.ska` animation pools, and an explicit Wings-to-Body bone attachment. The roles of `HeadBoneID` and `EffectBoneID`, and the final texture lookup/render submission, remain open.

#### ActorEx preview instances: global resource registry and model attachment

The Body/Wings instances are not passive UI data. `0x560E6A` wraps each in the engine's actor-object subsystem and creates an underlying model actor.

**Instance construction (`0x560E6A`):**
- Allocates a wrapper with vtable `0x005A99A8` and calls `0x55AA17` with actor type argument `5`, the model path, the relevant Body/Wings animation-pool pointer, and zeroed optional arguments.
- `0x55AA17` creates an actor wrapper (`vtable 0x005A9870`) and calls `0x405C6E` to obtain a lazily initialized global registry at `0x005EF430`. It then calls `0x405AA8` with the model path as key and stores the returned reference in wrapper `+0x18`. The generic helper can search/reuse an existing entry when its flag is nonzero; the Book's `0x560E6A` call passes zero, so the Book preview skips the lookup and creates a fresh entry for each Body/Wings instance.
- The global registry is created once by `0x405C6E` through `0x405A26`; its internal collection is initialized with capacity `0x258` (600). `0x405AA8` performs keyed lookup/reuse or creates and registers a new entry. `0x405CB1` is the global cleanup path that destroys the registry and clears `0x005EF430`.
- `0x4099C7` creates the underlying model actor object (`0x240` bytes) and calls `0x4136BC` with the model path and animation-pool data; `0x4139A2` then initializes its animation/selection state. The model actor pointer is stored in wrapper `+0x34`.

**Animation update and attachment:**
- Wrapper update `0x560EE3` forwards elapsed time to the underlying actor through `0x4137B3`, then advances/updates animation state through `0x413B80`.
- `0x560F44` attaches the Wings wrapper to the Body wrapper. It receives the bundle's `AttachWingsToBone` value from `0x40717C` and calls `0x413A6B` on the Body actor.
- `0x413A6B` appends an attachment record to the Body actor's linked attachment list at `+0x23C`; its helper resolves the supplied bone ID and links the child actor to that bone. Thus `AttachWingsToBone` is not merely parsed metadata: the Book preview consumes it to attach Wings to Body.
- Wrapper destructor `0x560ED3` delegates to `0x55AB0D`, which releases the underlying actor/resource references; the details-child teardown destroys both wrappers before releasing the ActorEx bundle.

**Porting dependency:** a DLL port cannot reproduce the Fairy Book preview by drawing a static icon or by parsing FBS01 alone. The original path depends on the existing global ActorEx registry (`0x005EF430`), actor wrapper (`0x55AA17`), model actor construction (`0x4099C7`/`0x4136BC`), animation setup/update (`0x4139A2`, `0x4137B3`, `0x413B80`) and bone attachment (`0x413A6B`). These engine subsystems must be reused or faithfully interfaced with; creating duplicate global caches or bypassing the scene/model object lifetime would risk broken resource reuse and dangling attachments.

**Still open:** the exact global render/update call that draws these actors; the precise identity/semantics of registry entries returned by `0x405AA8`; whether the texture-root temporary participates in a side effect; and the consumers of `HeadBoneID` and `EffectBoneID`.

#### Preview update versus Book text rendering

The remaining Book details methods separate animation updates from text drawing:
- Book input/event method `0x470460` forwards the event structure to details child `0x487C1E` before processing Book-level event IDs.
- `0x487C1E` reads the delta-time float from event `+0x0C`. If Body instance `+0x140` exists, it calls `0x560EE3`; if Wings instance `+0x144` exists, it calls `0x560EE3` for that instance too. It then forwards the event to base handler `0x565907`. Thus Body and Wings animation updates are driven by the Book/details event stream, not by the text-render method.
- `0x560EE3` forwards delta time to the underlying actor's `0x4137B3` and `0x413B80` animation/update functions.
- Book update method `0x470506` calls `0x487C5F` on the details child. `0x487C5F` draws the stat labels/values and text blocks through `0x55D5B1` and `0x55D656`, using text contexts under `rootScreen+0x08` at offsets `+0x1100` and `+0x1580`, plus the child layout fields `+0x138/+0x13C`.
- `0x55D5B1` draws a glyph from the text resource table at the supplied coordinates; `0x55D656` processes formatted text tokens (including `{t...}` tokens) and emits glyphs. These are 2D text helpers, not the Body/Wings model renderer.

**Consequence:** the Book's details child has two coordinated but separate outputs: a 3D ActorEx Body/Wings preview, updated with the event delta-time through `0x487C1E`, and a 2D stats/evolution text panel, drawn by `0x487C5F`. The actual global 3D draw submission is still outside the Book methods and remains to be located.

#### Book preview explicitly bypasses the ActorEx resource-cache lookup

Argument tracing through the Book callsite at `0x488517–0x488534` resolves the cache flag:
- The Book pushes four zero optional arguments, then the Body/Wings animation-pool pointer and model-path string before calling `0x560E6A`.
- `0x560E6A` forwards the model path to `0x55AA17` as its resource key and forwards its fourth argument as the `useCache` flag. In the Book callsite this argument is zero.
- `0x55AA17` passes that zero flag and the model-path key to `0x405AA8`. `0x405AA8` checks the flag; only a nonzero flag enters `0x405BDD` lookup and the existing-entry AddRef path (`0x50D050`). With the Book's zero flag it skips lookup, creates a new resource entry through `0x405B2D`/`0x405C1D`, and registers it in the global collection.
- Therefore each new Body/Wings preview instance creates its own resource entry even if another entry with the same model path already exists. The global registry still owns/records the entries and manages their lifetime; the Book simply opts out of keyed reuse.

**DLL-port implication:** do not assume the original Book preview shares/reuses an existing world ActorEx resource merely because the global registry supports caching. The Book's observed call passes `useCache=false`; a port should preserve this isolation unless deliberately changing behavior and handling independent resource/attachment lifetimes.

#### Book activation/deactivation: parent ownership and two-stage teardown

The parent UI container and the Book object have distinct lifetimes. The active-child cleanup call has been traced to `0x4278E9`; `0x428274` is a separate child-update path.

**Parent construction and Book ownership:**
- Parent constructor `0x426835` creates the Book main object with `0x46FC48` and stores its pointer at `parent+0x64`. The same parent also creates other screen children at `+0x60/+0x68/+0x6C/+0x70` and a root-screen host at `+0x74`.
- Parent action dispatcher `0x427100` uses a jump table indexed by incoming action ID. Action ID `7` dispatches to `0x4272E0`, which loads `parent+0x64` (Book), stores it as the current child at `parent+0x38`, and updates the parent child manager through `0x44DB8C`.

**Deactivation and selection changes:**
- `0x4278E9` is the active-child deactivation helper. It checks `parent+0x38`, performs associated root-screen state cleanup, then calls the active child's virtual slot `+0x10` and clears `parent+0x38/+0x3C`.
- For the Book vtable `0x005A6ED0`, slot `+0x10` is `0x47087B`. This method releases Book resource `+0x180`, destroys/frees details child `+0x164` through `0x487B3A`, and releases auxiliary reference `+0x198` through `0x47E7D5`.
- The main parent action dispatcher calls `0x4278E9` at `0x4270C7` before dispatching the next action. Additional state-transition branches call it at `0x427C2F`, `0x427CDE`, `0x427CE9`, `0x427DE7`, `0x427E35`, `0x427E7F` and `0x427EDC`. Root-screen destructor calls it at `0x41ED7F`; parent destructor also calls it at `0x426E1E`.
- The Book object remains allocated at `parent+0x64` after deactivation. On a later activation, layout method `0x47065D` can lazily recreate details child `+0x164` because it is null.

**Important vtable distinction:**
- Parent method `0x428274` calls `0x4431FA` on its current child. `0x4431FA` dispatches vtable slot `+0x04`, which for Book is update method `0x470506`, not cleanup. It must not be confused with `0x4278E9`, which dispatches slot `+0x10` and invokes `0x47087B`.

**Final destruction:**
- Parent deleting-destructor body `0x426DFF` invokes virtual destructor slot `+0x08` on `parent+0x64` at `0x426ED4`.
- Book vtable slot `+0x08` is deleting destructor `0x470323`, which frees local display list `+0x170` and calls base destructor `0x443163`; the latter destroys the Book generic child manager at `+0x1C` and its ordinary child widgets.

**Lifecycle conclusion:** Book is a persistent child object of the parent menu container. Action ID 7 selects it as current child; deactivation/selection transitions call `0x47087B` to tear down selection-specific details/resources; a later activation can recreate the details child; final parent destruction invokes `0x470323` and frees the Book object and its generic child widgets.

#### Book main object: COL000T sprite and persistent text-state child

The main Book object has two auxiliary UI objects with different lifetimes:

**`+0x180`: COL000T sprite resource**
- Layout/activation method `0x47065D` creates a sprite object with `0x5637DA`, passing resource name `COL000T` (string at `0x005CA78C`) and the global sprite/resource manager at `0x005EF440`.
- `0x5637DA` resolves the resource through the shared resource manager and stores the loaded resource handle plus position/state fields in the sprite object.
- `0x47065D` initializes its position using `0x5639C2` and layout coordinates derived from the root-screen context.
- Book update method `0x470506` calls `0x56399F` on `+0x180`; this converts the stored float coordinates to integer coordinates and updates the sprite resource through `0x4EA800`.
- Deactivation cleanup `0x47087B` calls `0x56397B` to release the underlying resource, then frees the sprite object and clears `+0x180`. The sprite is therefore activation-scoped, unlike the persistent Book object.

**`+0x198`: persistent text-state child**
- The Book constructor initializes this object through `0x47E70C`, using the Book child manager/context at `+0x1C` and the root-screen text context. The object has vtable `0x005A7300`.
- Vtable slot 0 (`0x47E7A9`) emits the current text glyph through `0x55D5B1`; slot 1 (`0x47E75C`) updates its timer/state. It stores text-context pointer at `+0x5C`, current glyph/resource index at `+0x24`, initial index at `+0x68`, active flag at `+0x60`, and timer at `+0x64`.
- Book deactivation method `0x47087B` calls `0x47E7D5` on `+0x198`. This is a state reset: it restores current index from `+0x68`, clears active flag `+0x60`, and resets timer `+0x64` to `-1.0`. It does not free the object.
- Final Book destruction reaches base destructor `0x443163`, which destroys the Book child manager and its registered UI children. The `+0x198` text-state object is therefore retained across deactivation and reset for later activation.

**Lifetime split:** `+0x180` is loaded and released on each Book activation/deactivation; `+0x198` persists with the Book main object and is reset on deactivation; details child `+0x164` is also activation-scoped and recreated lazily. These lifetimes must not be conflated in a DLL port.

#### Fairy Book grid geometry and CardId-based selection

The main Book grid and the selected-card details child use CardId, not a local list ordinal, as the selection key.

**Grid geometry:**
- Constructor `0x46FC48` initializes grid origin `Book+0x184/+0x188` from root-screen context dimensions `width=[rootScreen+0x08]+0x910`, `height=[rootScreen+0x08]+0x914`, using the original 640×480 reference constants:
  - `Book+0x184 = width/2 - 320 + 226` (equivalently `width/2 - 94`).
  - `Book+0x188 = height/2 - 240 + 66` (equivalently `height/2 - 174`).
- The separate details-frame sprite position is `Book+0x18C = width/2 - 320 + 21` and `Book+0x190 = 0`. Layout method `0x47065D` passes these to `0x4886F6`, which stores them in details child `+0x138/+0x13C` and forwards them to `0x5642ED` on the sprite at details-child `+0x3C`. These coordinates do not directly set the 3D Body/Wings actor transform.
- Grid uses 9 columns and 45-pixel cells. `0x470547` reads each card's FBS01 CardId (property 3), computes `column=CardId%9`, `row=CardId/9`, then draws at `x=originX+column*45`, `y=originY+row*45`.
- The mouse hit-test in `0x47037D` uses the same origin and cell size. Its viewport bounds are `originX..originX+405` (9×45) and `originY..originY+426` (the extra 21 pixels are present in the hit-test constant; their exact UI purpose is not yet identified). It converts the mouse position into `CardId=column+row*9`.

**CardId selection path:**
- The Book's local list object at `+0x170` has begin/end pointers `+0x174/+0x178`; it contains pointers to inventory-card entries, not a dense FBS01 row array.
- Each inventory-card entry exposes its CardId as a WORD at entry `+0x06`. After computing the grid CardId, `0x47037D` searches this list for an entry whose `+0x06` matches. A coordinate that does not map to an existing card does not select a details row.
- When a matching CardId differs from the current detail key, `0x47037D` calls `0x487EDC(detailsChild, CardId)`. `0x487EDC` stores that CardId in details-child `+0x12C`; `0x487E1C` then resolves the FBS01 row by matching FBS01 property 3 (CardId).
- The selected CardId is read back from details child by `0x407781` and cached in Book `+0x194`. The grid renderer compares each card's CardId against `+0x194` to draw the selected marker.

**Correction to earlier terminology:** Book `+0x194` and details-child `+0x12C` are selected CardId keys, not local list indices. The list position is used only to iterate inventory entries; selection and FBS01 row resolution are keyed by CardId.

**Layout consequence:** the original Book uses fixed 45-pixel cells and a 9-column grid whose origin is shifted from the screen center using 640×480 reference offsets. The `COL000T` sprite is centered independently using its own dimensions. The details preview has a separate screen-relative anchor. These are distinct layout systems and should not be collapsed into one global scaling formula.

#### Details-child preview frame is a separate 179×179 sprite

Constructor `0x487A22` creates a sprite object at details-child `+0x3C` through `0x5641F7`. It passes the resource/context pointer at `rootScreen+0x08+0x7D4` and dimensions `0xB3×0xB3` (179×179). `0x5641F7` initializes the sprite's resource handle, dimensions, UV/position state and rendering fields.

`0x4886F6` stores the Book-provided position at details-child `+0x138/+0x13C` and calls `0x5642ED` on `+0x3C`; `0x5642ED` updates that sprite's x/y position through `0x4EA800`. The 3D Body/Wings actor wrappers at details-child `+0x140/+0x144` are separate objects created later through `0x560E6A` and the ActorEx subsystem.

**Implication:** the details preview panel combines a 179×179 UI sprite/frame and separate 3D ActorEx Body/Wings objects. The frame's anchor (`+0x18C/+0x190`) must not be mistaken for the 3D actor's transform or global scene position. The exact asset identity behind `rootScreen+0x08+0x7D4` and the actor-to-frame viewport relationship remain open.

#### Reconciliation with the reported current-HP crash fix

The user-supplied patch note describes a crash when a Fairy has **current health** below 100 HP. The original Book path traced above reads FBS01 property 16 (MHP, maximum/base HP) for the Hit Points rating; it does not use the serialized InventoryFairy `currentMHP` field (`+0x5C`) in this rating calculation.

Therefore the original EXE establishes a separate potential failure: selected Fairy with FBS01 MHP 0–99 (or missing MHP) produces table index -1 and an invalid string-pointer read. It does **not** prove that the reported current-HP crash is the same bug. The patch note may use 'current health' loosely, or it may describe a distinct code path not yet found.

The reported threshold change to 149/150–299/300–449/450–599/600+ also remains unattributed to a specific binary. It should not be described as an implemented BookFix behavior until the patch-note executable and SHA are identified.

#### Original Book has no CardId pagination or scroll offset

Static review of the complete Book object layout and its event/draw methods finds no page-number or scroll-offset field:
- The parent allocates the Book object as `0x19C` bytes. Its final fields are selected CardId `+0x194` and persistent text-state pointer `+0x198`; there is no page index after them.
- Grid origin `+0x184/+0x188` is initialized in the Book constructor. Within the Book methods, these fields are read by `0x47037D` (hit test) and `0x470547` (draw); no later write updates them for scrolling or page changes.
- `0x470547` iterates the entire local inventory-card list and draws each entry at absolute `CardId/9` and `CardId%9` coordinates. There is no page offset or visible-page filter.
- `0x47037D` hit-tests only the fixed rectangle `originX..originX+405` and `originY..originY+426`, then converts the pointer directly to absolute CardId. There is no wheel/scroll/page adjustment in this path.
- Book event handler `0x470460` handles the child widget IDs `0x6100–0x6103` and one additional event branch, then calls `0x47037D`; it contains no pagination or scroll state update.

**Confirmed original limitation:** CardId `90` maps to row 10 (`90/9`) and begins 450 pixels from the grid origin, outside the 426-pixel hit-test height. It therefore cannot be selected through the original grid hit-test. CardIds `81–89` map to the final row beginning at 405 pixels, so only 21 pixels of that row fall within the hit-test rectangle; the exact visual clipping/intent of this partial row remains unclear.

The raw FBS01 sample documented in §4.3 contains Fairy EntityIds `0–76`, `140`, and `141`. Because the original Book uses CardId.EntityId directly as grid index, IDs 140 and 141 map to row 15 (`140/9`, `141/9`) and are far outside the original 426-pixel hit-test viewport. The original Book grid would place these records outside its hit-test viewport **if corresponding InventoryCard entries exist**. However, the normal host reconciliation path `0x46D282` filters CardType 2 and EntityId below `0x4D` before creating missing rootScreen InventoryCard entries, so it does not automatically add EntityIds 140/141 to ordinary inventory. Their off-screen mapping demonstrates the grid's absolute-ID limitation, but does not establish a user-facing omission for these placeholder records. Do not equate these EntityIds with the separately reported script ordinals 149/150: the current roster analysis explicitly leaves that mapping unresolved. The patch note's wording 'ordinal numbers above 90' may refer to script ordinal rather than CardId.EntityId; its exact ID space is not established.

#### Original mouse hit-test and exact BookFix patch boundary

Mouse hit-test routine `0x47037D` is called by Book event handler `0x470460`. It reads mouse coordinates from Book `+0x5C/+0x60`, checks them against the fixed grid viewport, and computes the absolute CardId:
- Horizontal bounds: `originX=Book+0x184` through `originX+405` (9×45).
- Vertical bounds: `originY=Book+0x188` through `originY+426`.
- It converts y distance with `-1/45`, multiplies the resulting row index by 9, converts x distance with `+1/45` for the column, and forms `CardId = column - rowTimes9` (equivalent to `column + row*9` in the grid's coordinate orientation).
- At `0x4703FF`, it loads the details-child pointer from Book `+0x164`; at `0x470405`, `EDI` receives the column. The original five-byte block at `0x470407–0x47040B` is `sub edi,ebx; test ecx,ecx; pop ebx` (`2B FB 85 C9 5B`). This finalizes CardId in `EDI`, sets flags for the null-details-child branch, and restores EBX.
- Continuation `0x47040C` uses the flags via `JE 0x47045D`. If details child exists and CardId differs from the current selection, the routine searches Book list `+0x174..+0x178` for inventory entry `WORD [entry+0x06] == EDI`, calls `0x487EDC(detailsChild, EDI)`, then caches the returned selected CardId at Book `+0x194`.

**BookFix boundary:** the known patch replaces exactly the five-byte block `2B FB 85 C9 5B` at `0x470407` with a JMP to `.zbook+0x57` (`0x682057`). The patch is therefore inserted at the point where the original absolute CardId is finalized and the details-child pointer condition is prepared. The original EXE alone does not reveal what the custom code adds; page offset/extended-ID handling is a candidate purpose, not yet a confirmed description of the patch.

**Implementation constraint derived from original code:** a working paginated grid must coordinate both sides: hit-test must map the visible cell to the intended global CardId, and draw path `0x470547` must map that same CardId to the current page's visible row/column. Changing only the hit-test would select an off-screen or differently drawn card. The original draw path uses absolute CardId with no page offset.

#### ActorEx model actor subscribes to a resource observer list

The underlying model actor created by `0x4099C7`/`0x4136BC` is not only a local data structure; it subscribes to the resource object's observer list:
- Constructor `0x4136BC` stores the resource pointer at actor `+0x08`, initializes transform/animation fields, and stores the observer-list head at `+0x23C`. It calls `0x50CD00` with the resource pointer, actor pointer, and callback `0x413894` to register a resource-ready/change observer.
- `0x50CD00` walks the intrusive observer list associated with the resource (head at resource `+0x08`) and invokes the supplied callback for each listener. It is a resource-observer dispatcher, not the Book's 3D draw function.
- Callback `0x413894` resolves the loaded resource through `0x52C200`, acquires references through `0x52C150`/`0x52C1C0`, and updates the actor's resource/animation handles. This is how the actor reacts when its model resource becomes available or changes.
- Actor destructor `0x413769` calls `0x50CD00` with callback `0x413940` to unregister/release the observer, then releases animation/resource references at `+0x1C/+0x18` through `0x52C110` and releases its base resource wrapper through `0x49F398`.

**Porting dependency:** destroying or replacing a Book Body/Wings actor must go through the original actor destructor/lifetime path so its resource observer is removed before the resource wrapper is released. Copying the model pointer or freeing the wrapper directly would leave a stale observer in the resource's intrusive list. This observer system is separate from the still-unlocated global 3D render submission.

#### Grid draw loop has an unchecked 200-byte CardId duplicate bitmap

Draw routine `0x470547` allocates `0xDC` bytes of stack space, then zeroes exactly `0x32` DWORDs (`50×4 = 200` bytes) with `rep stosd`. Those 200 bytes are used as a per-call duplicate-suppression bitmap indexed directly by CardId:
- For each inventory entry, the routine obtains the FBS01 CardId, extracts its high WORD into `EDI`, and reads `BYTE [EBP-0xDC+EDI]`.
- If the byte is zero, the card is drawn and the routine sets `BYTE [EBP-0xDC+EDI] = 1`; subsequent duplicate entries with the same CardId are skipped.
- There is no range check before either access. The zeroed bitmap covers CardId `0..199`.
- Although the function reserves `0xDC` (220) bytes total, the remaining 20 bytes are locals at `EBP-0x14..EBP-0x04`, not bitmap capacity. CardId `200..219` therefore aliases local variables; CardId `220+` reaches saved frame data and potentially the return address.

**Confirmed memory-safety boundary:** the original draw loop assumes CardId is below 200. This is independent of the visible-grid limit: CardId 90+ may be off-screen due fixed viewport, while CardId 200+ additionally causes an unchecked stack-buffer access. CardIds 140/141 from the raw FBS01 sample are within the 200-byte bitmap but outside the visible grid; they do not trigger this particular buffer overflow.

**Porting requirement:** a replacement grid must use a dynamically sized set/bitset or explicitly validate CardId before duplicate suppression. Do not copy the original fixed stack bitmap without preserving its bounds.

#### Grid cards are glyphs from UI icon atlases

The Book grid does not instantiate one sprite/model object per Fairy card. In `0x470547`, the card's CardId is passed as the glyph code to `0x55D5B1` with the text/icon context at `rootScreen+0x08+0x1100` and the computed grid coordinates. `0x55D5B1` draws a glyph from the context's resource table.

Two overlays are drawn through the same helper:
- If inventory-card entry `+0x10` is nonzero, glyph `0x10` is drawn using context `rootScreen+0x08+0x14C0` at the card position.
- If Book selected CardId `+0x194` equals this CardId, glyph `0` is drawn using context `rootScreen+0x08+0x1010`, offset by `(-2,-2)` pixels.

**Porting dependency:** reproduce the original UI icon-atlas contexts and glyph rendering (or provide a deliberate replacement atlas with the same CardId mapping). A per-Fairy 3D model thumbnail is not the original grid-card rendering path; the 3D ActorEx model is used only in the separate details preview.

#### High-ID InventoryCard creation: reconciliation filter is caller-specific

The Book builder only sees entries already present in rootScreen `+0x7C`; the `<0x4D` EntityId limit is not part of the Book grid itself.
- Inventory manager subobject has vtable `0x005A6CF0` at base `+0xB4`; its methods recover the containing object with `this-0xA8` and operate on the same collection at base `+0x7C`.
- Reconciliation method `0x46D282` enumerates FBS01 rows, checks whether their CardId already exists in `+0x7C`, and only for missing rows applies `EntityId < 0x4D` before calling vtable slot `+0x54` (`0x46C16C`) to create an InventoryCard entry. The `0x46C16C` method itself checks its first enable/count argument is positive but contains no visible upper-bound check on its EntityId argument; the `<0x4D` restriction is imposed by its reconciliation caller.
- The same inventory-manager vtable has another method at slot `+0xEC` (`0x46C560`). Its body also allocates an InventoryCard-sized object (`0x324` bytes) and inserts it into the `+0x7C` collection through `0x439960`; no `<0x4D` EntityId check is visible in this method.
- Generic virtual calls to slot `+0xEC` exist at `0x4076FB`, `0x4091BA`, and `0x490013`, but static receiver-vtable identity is not established for these sites. They cannot yet be cited as confirmed high-ID Fairy insertion paths.

**Conclusion:** the `<0x4D` restriction is confirmed for automatic FBS01 reconciliation, not as a universal invariant of the InventoryCard collection. A high-EntityId entry could still reach the Book through another producer or a loaded inventory state; the exact producer remains open. If present, the original Book grid still places it at its absolute CardId row with no pagination.