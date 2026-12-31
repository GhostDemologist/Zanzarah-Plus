# Оригинальная Fairy Book: модель данных, UI и взаимодействия

**Состояние сводки:** 2026-12-31  
**Тип материала:** профильная сводка результатов статического анализа оригинального EXE.  
**Не является:** описанием реализации BookFix/ZBook, полной спецификацией всех пользовательских действий или отчётом о runtime-тестировании.

## 1. Назначение и границы

Документ описывает оригинальную игровую Fairy Book: как родительский экран регистрирует Fairy UI entries, как Book строит собственный список, как идентифицирует фею в сетке и передаёт выбор панели подробностей, а также как связана отметка активной феи с отдельной системой пяти слотов.

Постраничное расширение, INI, восемь JMP-хуков, секция .zbook, изображения colNNNt.bmp и глобальное состояние BookFix описаны отдельно в [инвентаризации EXE, §5.3](../exe-analysis/current-executable-inventory.md#53-book-fix--zbook). Хронология трассировки, исправления прежних интерпретаций и дизассемблированные контексты сохранены в [журнале BookFix/ZBook](../../../logs/exe-analysis/bookfix-section-analysis.md).

## 2. Образцы и происхождение результатов

Основной проход по root screen registry и generic UI entries явно выполнен по zanthp.1366x768.exe, SHA-256 b80e017cda0ab750453dfc5471aebb3b755cf4187526fd0d1f44a7974cc21456. Отдельные результаты по BookFix и его активным hooks относятся к zanthp.1366x768_book_fix.exe, SHA-256 f5436fa87ec10c1b30a904730f5af0dfc35ae37772c81c568ddedd426503a23c. В журнале для каждого прохода сохранены образец и контекст; не переносить адреса конкретного кандидата на произвольные сборки без сравнения.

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

Конструкторы root-screen host и Fairy Book вызываются одним parent constructor (`0x42697F` и `0x4268D7`) с одинаковым первым stack argument EDI. Общий base constructor `0x4430FF` сохраняет этот аргумент в объекте `+0x0C` (`0x443126`), поэтому `[host+0x0C]` и `[Book+0x0C]` указывают на один parent context. Embedded host+0xB4 reconciliation method `0x46D282` и Book-visible registry `[Book+0x0C]+0x7C` тем самым связаны с одним и тем же registry owner. При этом host+0xB4 и Book+0xB4 — разные subobjects с разными constructors/vtables.

Все три объекта имеют отдельные поля, функции и lifecycle. Компонент parent+0x60 управляет взаимодействием с активными слотами и коллекцией root+0xC0; Book по parent+0x64 отображает состояние Fairy entries, но не владеет этой системой слотов.

### 3.2. Две коллекции root screen

У root screen различаются две коллекции:

- root+0x7C — owning registry UI entries разных типов. Это не Fairy-only массив.
- root+0xC0 — отдельная owning collection ёмкостью пять связанных объектов активных Fairy slots.

Book сохраняет root screen pointer в [Book+0x0C] и при активации читает registry [Book+0x0C]+0x7C.

### 3.3. Объект Book и его локальный список

Основные поля Book:

| Поле | Установленная роль |
|---|---|
| Book+0x0C | root screen context |
| Book+0x164 | details child |
| Book+0x170 | локальный список указателей на Fairy UI entries |
| Book+0x180 | per-Book page-image/resource state в BookFix |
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
- Crucially, caller `0x44ACB8–0x44AD57` invokes `0x58A67D` with first argument `WizForm` (string VA `0x005C98C8`) and second argument `*` (string VA `0x005C7464`). This establishes a static load request for the `WizForm` configuration namespace with wildcard selector. The loader's extension-handling code references the `.cfg` string/object at VA `0x005ED2B8` (the visible bytes `.cfg` begin at `0x005ED2BA`). This supports interpreting the request as a `WizForm.cfg` load. The user has supplied a matching `wizform.cfg` sample; the static trace still does not prove that this exact file was opened in the runtime session associated with the reported test. **User-confirmed scope:** this configuration is a test layout for the player's and opponent's Fairies, activated through a special console command; it is not evidence for the ordinary player-owned Fairy inventory or the normal Fairy Book population path. The user also reports that the game crashes after the battle in this test flow; this is a gameplay observation, not yet a traced cause.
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

#### Book-side lazy registration of the selected Fairy

The Book-specific path is now confirmed separately from the five-slot bootstrap:

- During Book initialization, `0x470730` allocates a `0xB90`-byte detail child, constructs it through `0x487A22` with the root-screen pointer from `[Book+0x0C]`, and stores it at `Book+0x164`.
- `0x47078B` then calls `0x43870E` with `ECX = [Book+0x0C] + 0x7C` and `Book+0x170` as the local-list output. This builds the Book local list from entries already present in the root registry; it is not itself a bulk producer of missing Fairy entries.
- The Book main-object update method `0x4689B7` is called from the Book state handler at `0x465391` (after `0x46891B`). In the branch at `0x468B7C` (dispatch case `[Book+0xB0C] == 4`), it uses the Book object's `+0xB08` state and its `+0xF4` index to resolve the selected object and obtains its FairyRow pointer from `selectedObject+0x284`.
- It reads property index 3 via `0x492980`, extracts `WORD [property3Value+0x02]` as EntityId, and calls `0x437EC1` with `ECX = [Book+0x0C] + 0x7C`, arguments `(-1, EntityId)`. It then initializes/updates the returned Fairy UI entry through `0x439124`, `0x439A3D` and `0x439589`.
- If the secondary value returned through `0x42F6EB` has `AH == 1`, the method calls `0x437F43` against the same root registry and attaches that secondary wrapper through `0x439960`. It then checks the root active-slot collection at `+0xC0`; if the relevant slot is absent, it allocates a `0x324`-byte active-slot object and constructs it through `0x42CF4A`.

This is a confirmed Book main-object lazy-registration path for the currently selected Fairy and its related UI/active-slot state. It is not evidence that the full owned roster is bulk-loaded into `root+0x7C`; the Book local list is initially derived from wrappers already registered. The pointer `[Book+0x0C]` is the shared context wrapper at parent+0x38 (constructed through `0x443F90`), not the separate root-screen UI instance at parent+0x7320 constructed through `0x41E99D`. The root-screen UI instance is separate: its method `0x421F02` accesses its own embedded collection at `[rootScreen+0x7C]`, constructed by `0x4226D6` through `0x437E32`. The Book-visible registry is `[Book+0x0C]+0x7C` on the shared context wrapper at parent+0x38. No direct pointer alias between these two collection objects has yet been demonstrated; treat the five-slot root-screen initialization path and the Book-visible registry as distinct until that link is proven.

#### Separate Book-local registry at `Book+0x7C`

A separate path must not be conflated with the parent root registry used by the Book grid:

- The Book subobject at `Book+0x150` is constructed by `0x463474`; its first field is set to the outer Book pointer. The Book state handler calls `0x4665AD` with `ECX = Book+0x150`.
- `0x4665AD` therefore uses `ECX = [Book+0x150] + 0x7C = Book+0x7C`, not `[Book+0x0C] + 0x7C`. It looks up/releases a previous entry by the subobject's UID/state, resolves the current record through `0x489FFF`/`0x428379`, and dispatches by CardType: type 2 → `0x437EC1`, type 1 → `0x437F43`, type 0 → `0x437FC2`.
- In the Fairy branch it reads property index 3 via `0x492980`, extracts EntityId from WORD `+0x02`, and calls `0x437EC1(Book+0x7C, -1, EntityId)`. It then updates the Book subcomponent through `0x463643`/`0x466704`.

This is a Book-local typed UI registry/update path. It is distinct from the parent screen registry `[Book+0x0C]+0x7C` that `0x43870E` enumerates to build the Book grid. Do not count `0x4665AD` as a producer for the Book-visible parent registry without separate evidence.

#### Root-screen embedded +0xB4 registry reconciliation

The global-map scan in `0x46D282` is **not a method of the Fairy Book main object**. Constructor and parent-layout evidence distinguish three objects:

- Parent component constructor `0x426835` constructs the root-screen host at `parent+0x1C` through `0x462F61`, the Fairy-slot/preview component at `parent+0x60` through `0x47093C`, and the Fairy Book at `parent+0x64` through `0x46FC48`.
- The root-screen host has its own vtable `0x005A6E3C`. Its embedded subobject at `host+0xB4` is initialized through `0x48EBD1` and receives vtable `0x005A6CF0` at `0x46316B`.
- The Fairy Book is a separate object with vtable `0x005A6ED0`. Its own `Book+0xB4` member is initialized through `0x477BD9`, which initializes a four-byte visual/color field and a nested object at `+0x10`; it is not the `0x005A6CF0`-vtable subobject. Therefore the earlier label “Book+0xB4 method” for `0x46D282` was incorrect.
- The host and Fairy Book constructors are called by the same parent constructor with the same first stack argument `EDI` (`0x42697F` for the host, `0x4268D7` for the Book). Their calls to shared base constructor `0x4430FF` store that argument at each object's `+0x0C` (`0x443126`). Thus `[host+0x0C]` and `[Book+0x0C]` are the same shared context-wrapper pointer.
- This context wrapper is the object at the parent component's `+0x38`, constructed through `0x443F90`. Its first DWORD is set to the parent object's `+0x0C` pointer. It is not the root-screen host and not the root-screen UI instance at `parent+0x7320`, which is constructed separately through `0x41E99D`. The Fairy Book and host both receive the same wrapper; the Book-visible registry is reached through `[Book+0x0C]+0x7C`.
- The root-screen UI instance is separate: its method `0x421F02` accesses its own embedded collection at `[rootScreen+0x7C]`, constructed by `0x4226D6` through `0x437E32`. The two collection objects are distinct inline members at different addresses: rootScreen+0x7C is constructed by `0x4226D6`/`0x437E32`, while the host/Book path passes the address of the context wrapper's +0x7C member (`add edi,0x7C` at `0x46D2C1`) to `0x4381D1`. No shared backing storage or synchronization between these two collections has been demonstrated; treat the five-slot root-screen initialization path and Book-visible registry as separate. The root-screen constructor also stores the same context-wrapper pointer at `rootScreen+0x08`: `0x4226D6` calls `0x4242E3`, which calls `0x44B71B` and writes the wrapper pointer at object+0x08. It then constructs the root-screen's own +0x7C collection via `0x437E32`. This proves the root screen and Book share a context wrapper, but the wrapper's +0x7C collection and rootScreen+0x7C collection are separate inline objects at different addresses. No shared backing storage has been demonstrated.
- In `0x46D282` and `0x46C16C`, `[this-0xA8]` resolves to `[host+0x0C]` because `this=host+0xB4`. The methods therefore access `[host+0x0C]+0x7C`, which is the same registry pointer expression as `[Book+0x0C]+0x7C`. This exact host-to-Book context identity is constructor-proven. It establishes that the Book-visible collection is a separate inline member from the root-screen UI instance's `[rootScreen+0x7C]` collection; no shared backing storage has been demonstrated.
- In the embedded-subobject vtable `0x005A6CF0`, slot `+0x54` at VA `0x005A6D44` points to `0x46C16C`; slot `+0x124` at `0x005A6E14` points to `0x46CD5B`; slot `+0x148` at `0x005A6E38` points to `0x46D282`. The virtual call at `0x46D30D` uses `[vtable+0x54]`, so its target for this host subobject is `0x46C16C`, not `0x46CD5B`.
- `0x46D282` initializes an iterator via `0x48CF06` with index/category `0`, then walks the collection at singleton `0x005FA218` using `0x48CF3B` and `0x42388B`. The singleton is lazily initialized by `0x489FFF`/`0x489F22`; its `+0x04` field supplies the collection being iterated. The exact semantic membership of this global collection is not established.
- For each object, `0x46D282` reads property index 3 via `0x492980`, checks whether a wrapper already exists in the registry `[host+0x0C]+0x7C` through `0x4381D1`, and, if absent and `WORD [property3Value+0x02] < 0x4D`, calls host-subobject vtable slot `+0x54` with `(1, BYTE [property3Value+0x01], WORD [property3Value+0x02])`.
- The actual target `0x46C16C` treats the first argument as a count, the second as CardType, and the third as EntityId. It builds a typed descriptor through `0x498F81` and creates the entry through `0x437E7C` in the shared parent registry. For CardType 2 it performs Fairy-specific setup, including secondary wrapper creation/attachment through `0x437F43`/`0x439960` and conditional active-slot object creation through `0x42CF4A`/`0x42FB9D`.
- The only direct code call found for virtual slot `+0x148` is `0x48F84B` inside generic event dispatcher `0x48F002`. All four direct callers of `0x48F002` (`0x4963B1`, `0x49687B`, `0x496965`, `0x497478`) construct temporary objects through `0x48EB3F`, which installs base vtable `0x005A75E4`; its slot `+0x148` resolves to `0x45D7B9`, not `0x46D282`. No observed caller passes the host's `+0xB4` subobject to `0x48F002`; runtime invocation/trigger of the `0x46D282` override remains unproven. A full static scan finds no direct `call`/`jmp` xref to `0x46D282`; its raw DWORD occurrence is the vtable entry at `0x005A6E38`.

**Interpretation (static only):** this host-subobject method implements a global-object reconciliation routine that can populate the exact parent registry consumed by the Fairy Book. The shared context-wrapper identity is proven, but normal runtime invocation is not. It enumerates objects exposed by a process-global singleton and requests missing entries only when EntityId is below `0x4D`. The threshold is a local precondition, not proof of a universal 77-Fairy limit. The singleton's membership and relation to the complete owned roster remain open.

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
- The method also reconciles related wrapper/state records through `0x43998C` and `0x43810D`, then updates the created Fairy UI entry through `0x439124`. This is a root-registry producer/update path driven by server/client game slot data; it is not the Book-local registry at `Book+0x7C`.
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
- This identifies the server slot-controller path as a producer/updater of the saved InventoryCard collection. It still does not establish synchronization with the separate Book-visible registry at contextWrapper+0x7C.


#### Client target resolves to the same root-screen instance

The client-side apparent difference at parent+0x160 is explained by a subobject-relative address, so the server/client initial target identity is now the same:

- Client parent constructor `0x4A2B29` calls `0x4B0F96` and passes `&[parent+0x7320]` as its second argument. `0x4B0F96` reads arg2 at `[EBP+0x0C]` and stores it in `[clientManager+0x3D0]` at `0x4B100D`. Thus clientManager+0x3D0 is the root-screen instance at parent+0x7320.
- The client controller creation path is reached from method `0x4B21F0`, where `EBX` is a subobject pointer and the function repeatedly accesses its parent through `[EBX-0x270]` (for example `0x4B220A`, `0x4B2255`, `0x4B2305`). At `0x4B2454`, it pushes `[EBX+0x160]` as the first argument to `0x4BDAD0`. Since `EBX = clientManager+0x270`, this field is exactly `clientManager+0x3D0`, not a distinct parent field.
- Client wrapper constructor `0x4CCC10` stores this first argument at wrapper+0x08 through `0x4BD4B0` → `0x4C99F0`. The wrapper is passed to `0x4CC4B0`, whose base `0x4CEBC0` stores it at controller+0x74.
- Therefore both initial controller paths resolve `[controller+0x74]+0x08` to parent+0x7320. Both server and client calls to `0x4CED10` operate on rootScreen+0x7C, the saved DAT InventoryCard collection, unless a later state transition changes controller+0x74. The server-side rebind method `0x4C7F00` is confirmed; a corresponding client rebind of +0x74 has not been identified.
- This is not the Book-visible registry at contextWrapper+0x7C. The slot-controller path synchronizes the saved root-screen InventoryCard collection; a separate bridge to the Book registry remains unproven.

#### Correction: client vtable slot +0x1C is not a +0x74 rebind

The earlier statement that both server `0x4C7F00` and client `0x4CCCE0` rebind controller+0x74 was incorrect.

- Server vtable `0x005A7BA8` slot +0x1C is `0x4C7F00`; its body contains writes to `[controller+0x74]` from the pointer stored at the argument address (`0x4C7F53`, `0x4C7F70`).
- Client vtable `0x005A7CF8` slot +0x1C is `0x4CCCE0`; its analyzed body does not contain a write to `[controller+0x74]`. It reads controller+0x08 and performs a different state/active-slot update path. Do not label it a rebind method based only on matching vtable slot number.
- A full `.text` scan for direct DWORD stores to object+0x74 finds the constructor store at `0x4CEBE5` and the server method stores at `0x4C7F53`/`0x4C7F70`; no client-controller method store was identified. This does not exclude an indirect write through a helper or external module, but no such client path is currently proven.

**Current conclusion:** both controllers initially target rootScreen parent+0x7320. Server controller+0x74 can be rebound by `0x4C7F00`; client controller+0x74 has no identified rebind path in the analyzed `.text`.

#### Separate root-like Fairy model instance

`0x58ED7E` constructs a distinct root-like model instance: it calls base initializer `0x4226D6`, which initializes typed registry `this+0x7C` through `0x437E32` and five active slots at `this+0xC0` through `0x42F947`, then installs derived vtable `0x5AAE04`. Vtable slot `+0x28` is `0x58EFCF`, a second Fairy-plus-spell/active-slot builder using those fields. `0x4CF6B0` allocates and constructs this model, then passes it to `0x4C99F0`, which stores it at wrapper `+0x08`; `0x4C83D0` and `0x4CD0D0` both use `0x4CF6B0`. This is a separate instance family from the large UI root-screen object (vtable `0x5A5DC0`). The exact pointer identity between this model wrapper and the object dereferenced by `[controller+0x74]+0x08` in `0x4CED10` remains open; matching offsets alone are insufficient to merge them.

## 5. Сетка, выбор и панель подробностей

### 5.1. Сетка и страницы

Оригинальная Book использует геометрию сетки 9×9 с шагом ячейки 45 пикселей. BookFix добавляет фильтрацию по страницам и отображает 81 EntityId на страницу:

- page = EntityId / 81;
- localCell = EntityId % 81.

Для raw FBS01 EntityId 0–76 попадают на страницу 0, а EntityId 140 и 141 — на страницу 1, в локальные ячейки 59 и 60. Подробный алгоритм и активные hooks BookFix описаны отдельно в §5.3 инвентаризации EXE.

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
5. Runtime-проверка sparse EntityIds, пустых ячеек, page boundaries, re-open/rebuild, duplicate registration и обновления active deck при открытом Book.
6. Точная внешняя семантика некоторых resource-manager callbacks и полная renderer-side интерпретация ActorEx resources.

### Граница доказательств

Отрицательные результаты ограничены реально прослеженными функциями и диапазонами. Отсутствие найденного producer или out-of-bounds write в рассмотренном Book path не доказывает, что такого поведения нет в других игровых подсистемах. Пользовательские наблюдения и zzio references остаются отдельно маркированными и не повышают автоматически уверенность EXE-выводов.

## 9. Основные первичные материалы

- [Хронологический журнал BookFix/ZBook и реконструкции оригинальной Fairy Book](../../../logs/exe-analysis/bookfix-section-analysis.md) — первичный источник последовательности анализа, дизассемблированных контекстов, отрицательных результатов и superseding corrections.
- [Инвентаризация EXE, §5.3](../exe-analysis/current-executable-inventory.md#53-book-fix--zbook) — профильная сводка именно модификации BookFix/ZBook.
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


#### DAT inventory collection versus Book-visible registry

The two inline collections have now been assigned distinct owners and roles:

- The DAT writer `0x420EAD) is called with `ECX=&[parent+0x7320]` at `0x4A20DC`. The object at parent+0x7320 is the root-screen UI instance constructed by `0x41E99D). Its `+0x7C) collection is the collection passed to `0x438306) by the save writer and rebuilt by `0x438360) on load. This is the serialized typed InventoryCard collection.
- `0x438360) receives `ECX=&[rootScreen+0x7C]` and the root-screen pointer as its second argument. It clears/rebuilds that collection and active slots at `rootScreen+0xC0). The root-screen constructor `0x4226D6) also constructs its own inline collection at `rootScreen+0x7C) through `0x437E32).
- The Book-visible registry is different: `[Book+0x0C]) is the shared context wrapper at parent+0x38, and the Book/host use the inline collection at `contextWrapper+0x7C). The root-screen instance stores this same wrapper pointer at `rootScreen+0x08), but its own inventory collection remains at `rootScreen+0x7C).
- Book local-list builder `0x43870E) initializes `Book+0x170), iterates the global database map, reads each record's property 3 (CardId), looks up that CardId in `contextWrapper+0x7C) through `0x4381D1), and appends the found entry pointer. This function does not directly inspect the serialized inventory collection `rootScreen+0x7C) or filter on the entry's `+0x10) byte.
- Both the DAT inventory path and Book registry path can create the same 0xD4 Fairy entry type through `0x437E7C)/`0x437EC1). This establishes shared entry structure, not shared collection identity or shared object pointers.
- `0x4387E9) is a separate collection-count routine. It iterates a supplied collection, filters CardType 2, and checks entry byte `+0x10 == 1) before counting by Fairy class. This is consistent with the serialized `isInUse/isUsed) byte, but its exact gameplay meaning should not be expanded to “owned” without further evidence.

**Interpretation:** the savegame InventoryCard collection and the Book-visible Fairy registry are separate containers that can hold the same entry type. The Book's current local-list construction is driven by the global database map plus presence in the context-wrapper registry; it does not directly filter the savegame inventory. The mechanism that synchronizes ownership/use state between these containers remains unresolved.

#### Book registry population and the +0x10 state byte

Further tracing separates the Book-visible registry from the saved inventory list and clarifies how the Book local list is assembled:

- `0x43870E` initializes the Book local list at `Book+0x170`, iterates the global database map with iterator `0x48CF06`, reads property 3/CardId for each map record, looks up that CardId in the context-wrapper collection at `[Book+0x0C]+0x7C` via `0x4381D1`, and appends the found entry pointer. This function does not consult the saved inventory collection at `rootScreen+0x7C` and does not test the entry +0x10 byte.
- The host-subobject method `0x46C6A4` also resolves `[this-0xA8]` to the shared context wrapper, adds `0x7C`, and calls `0x4387E9`. Thus the class-count routine `0x4387E9` is being applied to the Book-visible registry, not the DAT inventory collection, on this path.
- `0x4387E9` iterates the supplied collection, filters CardType 2, and counts only entries whose byte `+0x10 == 1`, using the Fairy EntityId to resolve class information. This proves the Book-visible registry entries carry and use the same common state byte that the DAT serializer writes. The external `zzio` name `isInUse/isUsed` remains a structural label; the exact original-game semantic (active, selected, discovered, or another state) is not yet proven.
- Host-subobject method `0x46C7B8` looks up a Fairy CardId in contextWrapper+0x7C, checks the found entry's +0x10 byte, and only then takes a secondary random/effect path. The Book drawing method `0x470601` also checks each local-list entry's +0x10 byte and draws an additional overlay when nonzero. This confirms the byte affects Book/host presentation, but not that it means “owned”.
- The local list is therefore database-driven and registry-gated: it includes global-map Fairy records for which a context-wrapper registry entry exists. The function itself does not filter to cards present in the saved rootScreen+0x7C inventory list. The host scan `0x46D282` can create missing CardType 2 entries for EntityIds below `0x4D`, so the Book may contain entries beyond the currently saved inventory; exact global-map membership and runtime state synchronization remain open.

#### Controller sync target: compatible model families, identity unresolved

The synchronizer `0x4CED10` repeatedly resolves its target as `[controller+0x74]+0x08`, then uses the inline collection at `target+0x7C` for `0x43823D`, `0x43998C`, `0x43810D`, and `0x437EC1`. This target must therefore expose the same generic collection/entry interface as the Fairy inventory/registry containers.

- The saved InventoryCard collection belongs to the root-screen instance at parent+0x7320, whose base constructor `0x4226D6` constructs `rootScreen+0x7C` through `0x437E32` and whose save/load path uses this collection.
- A separate model instance constructor `0x58ED7E` also calls the same base constructor `0x4226D6`; it therefore has a compatible inline +0x7C collection and +0xC0 active-slot layout. Wrapper constructor `0x4CF6B0` creates this model and stores it at wrapper+0x08. The wrappers created by `0x4C83D0`/`0x4CD0D0` use this model-wrapper path and are stored in manager+0x0C arrays.
- The context wrapper at parent+0x38 has its own Book-visible collection at contextWrapper+0x7C. It is not the root-screen instance and is not proven to be the `0x4CED10` target.
- The controller target could be the root-screen instance or a `0x58ED7E` model instance; both share the `0x4226D6` collection layout. The wrapper+0x08 pointer source and the actual runtime vtable of the target remain unresolved. Do not equate controller target+0x7C with either rootScreen+0x7C or contextWrapper+0x7C without a pointer-flow proof.


#### Global map source used by Book list/reconciliation

The singleton map iterated by `0x46D282` and `0x43870E` is database-backed, not an unexplained standalone array:

- Startup path `0x402F9F` calls `0x489FFF` to obtain/create the singleton object at `0x005FA218`, then immediately calls `0x48A05A` with that object as ECX. This ties the database loader to the same singleton later returned by `0x48A042` and iterated by the Fairy Book/host routines.
- `0x48A05A` constructs a database path containing the literal `_fb0x00.fbs` and parses the loaded records. Its internal record loop calls `0x48AE67` at `0x48AB28`, `0x48AB68`, `0x48ABAC`, and `0x48ABE7` to insert key/value records into the singleton's map.
- Both `0x46D282` and `0x43870E` obtain this singleton through `0x48CF06`/`0x48CF3B` and iterate its map. They read property 3/CardId from the returned records. The host reconciliation path further filters to CardType 2 and EntityId below `0x4D` before creating missing Book-registry entries.
- The literal `_fb0x00.fbs` is confirmed as a file-name component in the original EXE loader. Calling it definitively FBS01 or asserting every map record is a Fairy definition would exceed the evidence; the map's complete record membership still needs enumeration.


**Important resource cross-check:** the existing raw FBS audit identifies `_fb0x00.fbs` as the 51-entry column-name index, while `_fb0x01.fbs` is the Fairy table with 79 rows. Therefore the fact that `0x48A05A` constructs a path containing `_fb0x00.fbs` does **not** prove that the singleton map is simply a map of Fairy rows or that it is identical to FBS01. The loader may use the index to resolve/load further tables; the singleton's complete semantic contents remain unestablished. Keep the original-EXE call path and raw FBS table inventory as separate evidence until the loader's subsequent table-resolution path is reconstructed.
#### Additional Book-registry mutation methods in the host subobject

Further direct-call enumeration of `0x437EC1` found another host-subobject producer path, distinct from reconciliation method `0x46D282`:

- `0x46C560` is present in the host embedded-subobject vtable `0x005A6CF0` at slot +0xEC (vtable entry VA `0x005A6DDC`). It receives one argument used as a Fairy EntityId. Its receiver-relative `this-0xA8` resolves to the shared context wrapper.
- The method reads current active-slot state from contextWrapper+0xC0, checks/updates the registry at contextWrapper+0x7C, and calls `0x437EC1(contextWrapper+0x7C, -1, EntityId)` to create or obtain the Fairy entry. It then allocates a 0x324 active-slot object through `0x42CF4A`, inserts it into contextWrapper+0xC0 through `0x42FB9D`, calls `0x42E0EA`, creates a secondary wrapper through `0x437F43`, and attaches it to the Fairy entry via `0x439960`.
- This is a Book-visible registry mutation path: unlike the server/client `0x4CED10` path, it explicitly operates on contextWrapper+0x7C and its active-slot collection at +0xC0. Its exact caller/action semantics are not yet established.
- `0x46C663` is another host-vtable method (slot +0x68 at VA `0x005A6D58`). It builds a typed descriptor via `0x498F81` and inserts it into contextWrapper+0x7C via `0x4380B4`. The exact CardType/descriptor argument semantics are not yet named.
- `0x46C690` is host-vtable slot +0x60 (VA `0x005A6D50`) and exposes several registry/active-slot queries: it calls `0x4387E9` for a state-filtered Fairy count, `0x438B37` for a typed count/query, and `0x42FA54` against contextWrapper+0xC0 for active-slot state. This complements the previously traced +0x10 state-byte usage.
- A full `.text` direct-call scan finds no direct `call 0x46C560`; the method is reached through its vtable entry. Generic virtual call sites using slot +0xEC exist at `0x4076FB`, `0x4091BA`, and `0x490013`, but the receiver vtable at those sites has not been proven to be `0x005A6CF0`. Therefore this establishes a callable virtual path, not a confirmed runtime trigger.

**Interpretation:** the Book-visible registry has at least two statically identified population mechanisms: the global-map reconciliation routine `0x46D282`/`0x46C16C` and the explicit Fairy insertion/active-slot routine `0x46C560`. The first has no proven runtime trigger; the second has no proven receiver-specific caller. Both are separate from the DAT InventoryCard collection updated by `0x4CED10`.

#### Directly called context-wrapper registry mutation from the parent UI component (`0x4665AD`)

A separate, directly called producer path into the Book-visible registry was reconstructed from the parent UI component:

- Parent UI constructor `0x426835` receives the context-wrapper pointer as its second argument (`EDI=[EBP+0x0C]`). It constructs the component at parent+0x1C through `0x462F61`, passing that context wrapper and `&[parent+0x1C]`.
- `0x462F61` constructs its embedded subcomponent at `component+0x150` through `0x463474`. The latter stores its first argument (the context wrapper) at subcomponent+0x00 and the component pointer at subcomponent+0x08. Therefore `[this]` inside `0x4665AD` is constructor-proven to be the shared context wrapper.
- Direct caller `0x4652F1` sets `ECX=component+0x150` and calls `0x4665AD`. The call is reached when the component's +0x160 counter is positive and the result of `0x42CEED(component, 0)` equals 3. The caller stores this helper's return value at `[EBP-0x08]`; the helper returns a field at `this+0x14` after updating a selected-object state flag. The meaning of result 3 is not yet known.
- `0x4665AD` computes a per-entry index from `this+0x28`, reads a type/selector value from a 0x14-byte-stride table beginning at this+0x130, and reads the associated key from this+0x24. It first queries/updates contextWrapper+0x7C through `0x4381FF`/`0x4380B4`.
- It then resolves a database record through singleton `0x489FFF` and `0x428379`, reads property 3 via `0x492980`, and branches on the selector value. Selector 2 calls `0x437EC1(contextWrapper+0x7C, -1, EntityId)`; selector 1 calls `0x437F43`; selector 0 calls `0x437FC2`. The exact meaning of these three selector values and the sentinel -1 is not yet established.
- After insertion/lookup, the method updates the component's local state through `0x463643`, `0x466704`, `0x4666CD`, and `0x422453`. The sequence is consistent with a UI component processing a selected database-backed card, but it is not sufficient to name the action as acquisition, purchase, or equipping.

**Interpretation:** unlike `0x46D282` and `0x46C560`, this path has a direct static caller and a constructor-proven owner pointer. It definitely mutates contextWrapper+0x7C, which is the Book-visible registry. It is the strongest currently traced non-reconciliation producer path; runtime frequency and exact user action remain unknown.
**Additional behavior established from the called collection helpers:**

- `0x4381FF` is a CardId lookup in the supplied collection: it iterates entries and compares the full DWORD at entry+0x04 with the supplied CardId, returning the matching entry pointer or null.
- `0x4380B4` is not a plain insertion. It iterates the collection, matches the full CardId at entry+0x04 and the state byte at entry+0x10, subtracts the supplied amount from entry+0x0C, and calls `0x438879` to remove the entry when the amount is exhausted. In `0x4665AD`, the call uses the found entry's CardId field address, the per-entry amount from the +0x134+index*0x14 table, and state value 0.
- Therefore `0x4665AD` performs a source-entry decrement/removal in contextWrapper+0x7C before resolving and creating the selected destination record. This is a transaction-like consume-and-create sequence, but its gameplay label (trade, reward, crafting, purchase, or another action) remains unproven.

**Caller condition refined:** `0x4652F1` is reached in a state-machine branch after `0x4070F1` returns true. That branch calls `0x42CEED(component, 0)` and stores its return value in `[EBP-0x08]`; the `0x4665AD` branch is selected when this return value is exactly 3. `0x42CEED` accesses a pointer at component+0x18, updates its +0x58 state byte and a global pointer at `0x005F956C`, then returns the DWORD at component+0x14. Other callers compare this return value against object/type-like constants (for example `0x5001`, `0x9209`, and `0x0107`), so it is a type/selector code rather than a slot index. The meaning of code 3 in this component path and the global state flag remains unresolved.

**CardType dispatch is now confirmed:** generic constructor `0x437E7C` reads BYTE CardType at arg+0x01 and WORD EntityId at arg+0x02, then dispatches type 0 → `0x437FC2`, type 1 → `0x437F43`, type 2 → `0x437EC1`. Their allocation sizes are 0x18, 0x20 and 0xD4 respectively; type 2 calls Fairy-specific initializer `0x438B66`. Thus the per-entry selector read by `0x4665AD` is CardType, not an unexplained selector. Its CardType-2 branch creates the Fairy entry; CardType 1 and 0 use their corresponding typed constructors.

`0x437EC1` receives EntityId as its first stack argument and slot/atIdx as its second. Passing -1 takes the append path through `0x43C03A`, rather than selecting a fixed collection index. The same -1 append convention is used by the typed creation branches in `0x4665AD`.
#### Active-slot to Book-registry reconciliation in host state handler (`0x4689B7`)

A further host-component state handler contains a second direct operation that ensures the currently active Fairy has an entry in the Book-visible registry:

- `0x4689B7` is a state-handler-shaped routine whose `this` layout is compatible with the host component constructed by `0x462F61` (`ESI=ECX`). That constructor passes the shared context wrapper to base `0x4430FF`, which stores it at host+0x0C, and initializes host+0xB08/+0xB0C at `0x4630A1`/`0x4630A6`. `0x4689B7` reads those same offsets. However, no direct call xref or absolute function-pointer reference to `0x4689B7` has been found, so its receiver identity is not fully proven. If it is the `0x462F61` host component, `[ESI+0x0C]` is the context wrapper and the +0x7C target is the Book-visible registry.
- The method switches on DWORD `[host+0xB0C]` with cases 0–4. Case 3 enters the branch beginning at `0x468B28`; when its timer/threshold condition is met, it reaches the active-Fairy path at `0x468B7C`.
- That path reads an active-slot index from `[this+0xB08]+0xF4`, then obtains the active-slot object from the collection rooted at `[this+0xB08]+0xC0` (through the internal array at +0x20). It reads the Fairy record pointer at activeSlot+0x284.
- It resolves property 3/CardId through `0x492980`, extracts the high WORD as EntityId, then calls `0x437EC1([this+0x0C]+0x7C, -1, EntityId)` at `0x468BB9`. If the receiver is the `0x462F61` host component, this collection is contextWrapper+0x7C. The returned entry pointer is retained for subsequent UI/state work.
- This is a separate active-slot-driven registry ensure/create path. It reads the active slot from a manager at this+0xB08, then inserts/obtains the corresponding Fairy entry in the collection at [this+0x0C]+0x7C. The exact receiver and collection-owner identity remain conditional as described above; it is not shown to target the saved rootScreen+0x7C collection.
- No direct call xref to `0x4689B7` was found in `.text`; its caller/virtual dispatch route remains unresolved. The state value 3 and timer condition also lack a gameplay label.
**Lifecycle boundary:** the handler clears this+0xB08 at `0x468D28` when it advances to state 4. The code path that sets this+0xB08 to a non-null active-slot manager before state 3 has not yet been identified. No direct call xref or absolute function-pointer reference to `0x4689B7` was found; its invocation route and receiver identity remain open.

**Interpretation:** a state handler with host-compatible layout ensures that a Fairy currently present in an active slot is represented in the collection at [this+0x0C]+0x7C. If the receiver is the host component, this is a synchronization route into the Book registry. Receiver identity and normal runtime invocation are not yet proven, so this remains a candidate path rather than a confirmed Book synchronization mechanism.

#### Book-registry consumer in the host component (`0x4676B6`)

The host component also contains a direct consumer of contextWrapper+0x7C, distinct from the insertion paths:

- Parent state handler calls `0x4676B6` at `0x464FBB` with `ECX=component+0x300`. Constructor `0x46366C` initializes this subcomponent and stores the context wrapper at subcomponent+0xCC; it stores the wrapper's +0x08 target at subcomponent+0xD4.
- `0x4676B6` queries `contextWrapper+0x7C` through `0x43808D`, passing constant key `0x0A` (10). `0x43808D` constructs a descriptor through `0x498F81` and calls `0x438199`; the latter returns a matching entry only when CardId at entry+0x04 and state byte at entry+0x10 match the descriptor.
- The result controls whether the component allocates/builds a local UI object and continues the associated branch. The method is therefore a Book-registry presence check for a descriptor keyed by 10, not a direct check of the saved rootScreen+0x7C inventory collection.
- This establishes another use of the Book-visible registry by the parent UI state machine. The semantic identity of the key-10 descriptor and the gameplay purpose of this branch remain unresolved.


#### DAT load-time active-slot pointer fix-up (`0x439ED1` / `0x4399CA`)

The end of DAT inventory rebuild performs a pointer fix-up for active Fairy slot objects; this is separate from Book registry population:

- After `0x438360` rebuilds rootScreen+0x7C and active slots at rootScreen+0xC0, it iterates active-slot objects through rootScreen+0xD0 (`0x438451–0x438473`). For each active-slot object it reads the Fairy record pointer at activeSlot+0x284 and calls `0x439ED1`, passing the rebuilt rootScreen collection.
- `0x439ED1` loops four positions. For each position whose stored index at activeSlot+0x18+index is not `0xFFFFFFFF`, it calls `0x4399CA` with the collection and that index, then stores the returned pointer at activeSlot+0x28+index.
- `0x4399CA` calls `0x43823D` when the cached pointer is null. `0x43823D` indexes the collection's internal pointer array at collection+0x10 by the supplied index and returns the entry pointer. This is an atIdx/index-based relink, not a CardId lookup.
- Thus active-slot objects contain four serialized/indexed references at +0x18..+0x24 and four runtime pointer caches at +0x28..+0x34. After load, the pointer caches are reconstructed from the rebuilt rootScreen+0x7C collection using the stored indices.
- This fix-up is confined to the saved root-screen InventoryCard collection. It does not populate or synchronize the separate contextWrapper+0x7C Book registry.

