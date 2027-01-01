# Effects — открытые вопросы

Этот документ содержит незакрытые вопросы и исследовательские задачи по Active / Passive Effects, включая наблюдаемые игровые ошибки. Он не заменяет центральный [knowledge register](../knowledge-register.md): статусы формализованных исследовательских задач и запрет повторного анализа без нового основания ведутся там. Перечень ниже — навигация по открытым вопросам, а не самостоятельный реестр Task ID. Подробные промежуточные результаты и callsite analysis находятся в [журнале](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md).

## Наблюдаемые ошибки и непроверенные эффекты заклинаний

Приоритет отражает важность дальнейшего исследования, а не степень доказанности причины. Наблюдение, ожидаемое поведение и гипотеза о причине должны оставаться раздельными. Если проблема ещё не воспроизведена в контролируемом сценарии, это нужно явно отметить в результатах проверки.

### Высокий приоритет

- [ ] **Soul Thief — лишний урон заклинателю.** Наблюдение: при попадании заклинания дополнительный урон получает caster. Исследовать путь Spell Effect variable `0x27` до runtime Behavior index и Type ID; отдельно установить объект регистрации debuff и объект, получающий повторный damage delta. Проверить, не возникает ли self-damage по отдельной ветке обработки урона. Числовое совпадение `0x27` не считать доказательством mapping.
- [ ] **Critical Hit Attack Behaviour 01–04: остаётся runtime-проверка.** Статический pipeline восстановлен: после successful critical check property ID `0x0D` разрешает Critical A record; `0x0042E384` регистрирует его только при receiver state `+0x314==5`, отсутствии reflectFlag и ненулевом результате Type ID 10 gate; receiver HP update отдельно зависит от `+0x303`, а status queue/update — от `+0x304`. Запись становится eligible через 250 ms, expiry задаётся от hit-time как 5000 ms; при своевременном dispatch nominal active window около 4750 ms. Type ID 12 reflection подавляет Critical A registration. Повторное наложение заменяет прежний Type ID 1 multiplier, не складывает его; см. §§13, 14.22, 14.51 и 25.4 журнала. Открыто: runtime-достижимость индексов `0x01–0x04`, реальные состояния/gates в момент удара и точная причина наблюдаемого несоответствия.

### Средний приоритет

- [ ] **Critical A index `0x26` / Type ID 12 (Instant spell burst): runtime-причина аномалии остаётся открытой.** Наблюдение: при попытке выстрелить заклинанием во время действия эффекта игрок мгновенно погибает; вражеская фея перестаёт атаковать, а её анимация заклинания начинает сбоить. Статически handler устанавливает `combatant+0x300`, который читается action/spell-selection path `0x0041F780–0x0041F8B7`. Но record `+0x20=1` истекает раньше стандартной queue activation delay `+250`; queue dispatcher затем expiry pass выставляет и сразу очищает flag. См. журнал §14.56. Требуется установить, соответствует ли Spell Effect variable `0x26` этому Critical A index, есть ли другой producer path, какой объект получает fatal result и как связаны enemy AI/spell state и анимация.
- [ ] **«Блокированы защитные заклинания противника» — вероятный кандидат Critical A index `0x1D` / Type ID 8 (`no support spells`), но row mapping ещё не доказан.** Статически apply handler очищает receiver `+0x2FD`; этот flag gate-ит support-spell/loadup eligibility paths (`0x0042EA19`, `0x0049CBD7`, `0x0049CE21`, `0x00449B23`). Но record `+0x20=1` истекает раньше standard queue activation delay `+250`, поэтому после dispatch flag сразу восстанавливается в том же update. Код подтверждает gate для определённого support-spell path, но не доказывает, что блокируются исключительно defensive spells или уже заряженные casts. См. журнал §14.57. Нужны row-level FBS03 mapping и runtime tests.
- [ ] **Критические эффекты с FBS03 variables `0x22` и `0x24` (Curse и Silence): runtime mapping остаётся открытым.** Candidate Critical A index `0x22` / Type ID 19 статически устанавливает persistent condition code 3 и умножает target fields `+0xC8/+0xCC/+0xD0` на 0.7; cleanup использует reciprocal 1/0.7. Candidate index `0x24` / Type ID 21 устанавливает persistent condition code 5 и отключает spell/action flags `+0x2FC/+0x2FD`. При cleanup эти flags повторно очищаются вместо восстановления к 1 — возможен постоянный запрет атаки/support spells после снятия Silence. См. журнал §14.60. Нужны row-level FBS03 mapping и runtime tests; не считать числовое совпадение доказательством.

### Низкий приоритет

- [ ] **Проверка эффектов защиты от статусных эффектов 49–53.** Проверить в отдельных воспроизводимых сценариях, предотвращают ли они наложение соответствующих статусов и работают ли при повторном наложении/активации. Есть подозрение, что часть защит не работает, но это пока не подтверждено.
  - `49` — Can't be poison.
  - `50` — Can't be frozen.
  - `51` — Can't be silent.
  - `52` — Can't be curse.
  - `53` — Can't be burn.

## Общая инфраструктура

- [ ] Проследить создание, инициализацию, владельца и lifecycle associated counter object, который проверяет `0x0043A82B`; установить, кто задаёт и пополняет `counter+0x1C`.
- [x] **Code-level смысл property ID 7 установлен как counter-capacity policy:** values `0–4` map to maximum counts `5/15/30/40/55`; value `5` maps to sentinel 1000 but bypasses decrement in both `0x0043A82B` and `0x0044AE68` (effectively unlimited on this path). Constructor `0x0044ADBA` initializes `counter+0x1C` from this capacity; `0x0044AE68` clamps changes; `0x00439F8B` is a generic setter. См. журнал §14.59.
- [x] **Все 21 callsites `0x0043A82B` статически классифицированы:** Type ID, fallback, context object и use/discard результата сведены в журнал §14.58. Helper может расходовать counter даже при отброшенном return; `property ID 7 == 5` обходит decrement. В status handlers Type IDs 14–18 вызываются, но их return discarded; фактический gate condition application — Type ID 19 (`No conditions`).
- [ ] Установить семантический источник property ID 7 values `0–5`, причину discard Type IDs 14–18 и runtime counter behavior; проверить, нет ли другого прямого пути чтения specific immunity records вне helper callsites.
- [ ] Проследить clock source и полный lifecycle time structure для остальных consumers. Для Critical A queue delay 250 ms и expiry 5000 ms уже подтверждены трассировкой §§34+; остаётся проверить runtime-сценарии с задержанным dispatch (`+0x304`) и поведение других таймеров, если они используют тот же clock.
- [ ] Проверить runtime-сочетания независимых gates `+0x303`, `+0x304`, `+0x314` и result-local gates в контролируемых сценариях.

## Active Effects

### Остальные dispatcher handlers

- [ ] Установить игровые значения Attack Type IDs 2–8, 10–12 и 14–16, где пока подтверждено только code-level действие.
- [x] **Статическая lifecycle classification Type IDs 4/5/6/15 выполнена:** все соответствующие Critical A records имеют `record+0x18=2` и идут по special one-shot branch; dedicated restore bodies в `0x0042E701` отсутствуют. Type ID 4 изменяет jump-power component field и сохраняет старое значение в `+0x2F8` (его дальнейший owner/lifetime ещё не ясен); Type ID 5 сразу масштабирует два counter `+0x1C`; Type ID 6 наносит fixed HP delta; Type ID 15 выполняет entity search/teleport action. См. журнал §14.62.
- [ ] Проверить runtime reachability и, отдельно, судьбу saved value `+0x2F8` у Type ID 4 и replenishment counter values после Type ID 5.
- [x] **Static field/resource map for Active Type IDs 2–5 and 11 established:** Type ID 2 scales `[combatant+0x58]+0x2C` (movement field); Type ID 3 scales `[combatant+0x280]+0x18` (spell-loadup field); Type ID 4 changes jump component current/max ratio via `0x0042F8C1/0x0042F8D6`; Type ID 5 scales two associated counter `+0x1C` values (mana rows); Type ID 11 scales `[combatant+0x284]+0xC8` to zero (No critical hits). Type IDs 2/3/11 have restore paths; Type IDs 4/5 are one-shot. Active and Support Type IDs with the same number are distinct table contexts. См. журнал §14.63.
- [ ] Установить semantic names of fields `+0x2C/+0x18` and the two Type ID 5 counters, trace Type ID 4 saved `+0x2F8` lifecycle, and perform runtime stat/counter measurements.
- [ ] **Runtime reachability Type IDs 15/16 remains open.** Static code is now mapped: Type ID 15 / Critical A index `0x29` (`Teleport enemy`) performs a candidate search through `0x0042284C` and a virtual action chain; `record+0x18=2` makes it a one-shot path. Type ID 16 / index `0x2A` snapshots and restores interface/resource state through `0x0042F52C` / `0x0042F60A`, gated by `+0x2B8==1`; its `+0x302` flag is separate from `+0x300/+0x301` action flags. Standard queue delay 250 exceeds its 1-unit expiry. See §14.61. Need runtime trace and explanation of the `No conditions` table label.

### Critical A 0x01–0x05

- [x] **Сверено поле длительности Critical A.** Таблица `spell-behaviour-tables.md` исправлена: для индексов `0x01–0x05` `record+0x20 = 5000`, а `record+0x24 = 0.2/0.4/0.6/0.8/0.9`. Основание — конструкторная трассировка `0x00499C13` → `0x00499B7E` и последующее чтение `record+0x20` при вычислении expiry в `0x0042E384`, зафиксированные в журнале `critical-a-01-05-missing-effect-handler-investigation.md`, §§12, 14 и 21–22. Единицы времени подтверждены отдельно позднейшей трассировкой update time structure (§§34+); это не просто предположение о миллисекундах.

- [x] **Установлена роль property ID `0x0D` и статическая формула critical check в прямом hit-result path.** `BL` — локальный флаг успешного critical check; при `BL != 0` property ID `0x0D` читается и разрешается через `0x004946C4` как индекс Attack/Critical Hit Behaviour table (0–42), а record pointer записывается в `result+0x08`. При `BL == 0` lookup пропускается. Статическая формула восстановлена: `q=min(1,chargeProgress/5)`; при `q<0.5` random check пропускается, при `0.5<=q<1` сравнивается `R<P*SupportType6`, при `q>=1` — `R<2*P*SupportType6`; источники P, общего random pool и Support multipliers разобраны в §§14.43–14.50. Runtime-достижимость отдельных Critical A indices остаётся открытой.
- [ ] Проверить runtime-достижимость индексов `0x01–0x04` в целевых критических сценариях; отдельно не включать `0x05` в целевой диапазон без решения пользователя/доказательств.
- [ ] Проследить producer входной записи для dispatcher `0x004BDF40`: discriminator `2` направляется в `0x004BE7D0`, где `[event+0x24]` адресует Critical A table через `0x00494896` и record передаётся в `0x0042EE23`. Установить, кто формирует эту запись, какие индексы реально передаются и является ли путь боевым или отдельным event/script mechanism.
- [ ] Статически проследить object identity: тот ли combatant object получает Critical A Type ID 1 multiplier в `+0x31C`, который позднее выступает receiver в `0x0042E384`.
- [ ] Проверить writers `+0x31C`: особенно setup/copy paths `0x0047F94E`, `0x0047FF87`, `0x00480864`; установить источник x87 `ST(1)` и могут ли эти пути перезаписывать множитель после наложения Critical A.
- [ ] Составить полный список damage callers: какие пути проходят через `0x0042E384` и множат delta на `receiver+0x31C` в `0x0042E4B1`, а какие вызывают `0x00439643` напрямую. Отдельно определить, какие пути соответствуют наблюдаемому эффекту «увеличение всего получаемого урона».
- [ ] Проверить статически все gates перед финальным применением: `receiver+0x303`, а также условия входа в Type ID 1 handler и restore path. Не трактовать `+0x304`/queue timing как причину, пока не установлена связь с отсутствием изменения `+0x31C`.
- [ ] Проверить, не существует ли writer `+0x31C` через альтернативные регистры, указатели или indirect stores, помимо найденных прямых `[esi+0x31C]` записей.
- [x] **Статическое replacement behavior Type ID 1 установлено:** новый Critical A trigger сначала восстанавливает предыдущий active multiplier через `0x0042E701`, затем ставит новую запись в очередь с задержкой 250 ms; после dispatch новый multiplier заменяет прежний, а не перемножается с ним. При повторном наложении возникает временной gap до активации новой записи. См. журнал §§13, 14.22 и 25.4. Runtime timing конкретных повторных попаданий остаётся проверить.
- [x] **Code-level роль `record+0x24` установлена.** В direct Type ID 1 timed effect path поле не читается (множитель берётся из `+0x1C`, expiry — из `+0x20`). Отдельный consumer `0x0049C83E` прибавляет `record+0x24` к float candidate score, который `0x0049C4E8` возвращает в selector `0x0049C3FE` для выбора candidate с максимальной оценкой. Игровое название score и роль выбранного объекта в двух caller contexts пока не установлены. См. журнал §14.47.

### Attack Type ID 13 / Soul Thief

- [ ] Проследить конкретную FBS03 Spell row и путь Spell Effect variable `0x27` до runtime Behavior index и Type ID. Числовое совпадение `0x27` не считать mapping.
- [x] **Условный source-side secondary call path для Attack Type ID 13 установлен.** Type ID 13 устанавливает `target+0x301`; если flag уже установлен в момент hit processing, caller `0x0043A4B6` повторно вызывает `0x0042E384` на parent/source combatant с тем же result structure. См. §14.48.
- [x] **Объекты разделены:** flag находится на selected target, условный повторный receiver — parent/source combatant. Однако стандартный Critical A index `0x27` / Type ID 13 имеет `record+0x20=1`, а queue activation задержана на 250 ms; expiry `hitTime + 1 ms` уже прошёл, поэтому expiry pass сразу после queue dispatch очищает `+0x301`. Поэтому этот record пока не объясняет persistent caster damage. См. §14.55.
- [ ] Установить, соответствует ли Spell Effect variable `0x27` этому Attack Behaviour index `0x27` / Type ID 13 либо Support index `0x2F` / Type ID 12 (reflect) или Support index `0x2E` / Type ID 11 (lifesteal): требуется конкретная FBS03 Spell row и A/P table selection. Не использовать числовое совпадение как доказательство; проверить runtime symptom.

## Passive Effects

### Damage и critical modifiers

- [ ] Связать конкретные Spell rows с Behavior indices по сохранённой расшифровке FBS03 и пользовательской карте. Структурный аудит уже подтверждает 120 строк, 14 ячеек, позицию Behavior=13 и диапазон значений 0–54 (`references/fbs-original-resource-audit.md`, §4; `references/fbs-schema.md`, §4). Raw FBS03 не является обязательным условием для дальнейшей реконструкции EXE; он нужен для независимой побайтовой проверки и восстановления тех построчных значений, которых нет в сохранённых таблицах.
- [ ] Провести runtime boundary tests для Type ID 5 и integer conversion `0x00535370`. Статически установлено, что conversion временно задаёт x87 rounding-control `11b` и усекает signed float к integer в направлении нуля; direct damage и каждый reflected fraction конвертируются отдельно. См. журнал §14.52. Runtime границы и фактические значения в бою не проверены.
- [ ] Проверить runtime-значения charge progress, rate multiplier `+0x18`, source-side P и counter Support Type ID 6 в critical calculation `0x004497C5`. Статическая формула и источники уже восстановлены: `q = min(1.0, progress/5.0)`; source-side `P` берётся из component `+0xC8`, рассчитываемого по property ID `0x15`, `component+0x3C/60` и gate `component+0x68==3`; Type ID 6 records дают multiplier 1.2–2.0, fallback 1.0. Type IDs 5/7 также читаются на source-side action component; Type IDs 1/8 — на target-associated component. Важное следствие: Type ID 6 lookup с counter decrement выполняется до проверки `q`, поэтому counter может расходоваться даже при `q<0.5`, когда random check пропускается. См. журнал §§14.43–14.50. Не установлены игровые имена property/fields, runtime distributions и intended/observed counter depletion.
- [x] **Статическая интерпретация Support Type ID 8 подтверждена:** indices `0x0F–0x13` имеют multipliers `0.8/0.6/0.4/0.2/0.0`; `0x004497C5` читает Type ID 8 из target-associated component `[target+0x280]` и перемножает значение с critical damage result. Это снижает получаемый target-ом critical damage на 20–100%. Embedded EXE strings противоречат реальной арифметике и не являются точным описанием направления. См. журнал §14.49. Runtime activation/counter availability остаются отдельными вопросами.
- [x] **Статический gate Support Type ID 10 установлен.** Lookup выполняется на `[receiver+0x280]` только при state `+0x314==5`, наличии Critical A record и отсутствии reflectFlag. Support index 45 / Type ID 10 возвращает `0.0`; при успешном lookup блокирует только регистрацию Critical A timed effect, но не уже рассчитанный critical damage. Counter gate действует внутри lookup. См. журнал §14.51.
- [ ] Проверить runtime activation/counter availability Type ID 10 и подтвердить в игре, что он блокирует только дополнительный Critical A effect, а не сам критический урон.

### Hit response: Type IDs 11–12

- [x] **Объект HP update в Type ID 11 path установлен:** lookup выполняется на source-owned action component; `-resultDelta * TypeID11Multiplier` передаётся через `0x0042F6CA` в `[source+0x284]`, где `0x00439643` изменяет source HP `[component+0x5C]` с clamp `0..maxHP`. Support index 46 / Type ID 11 multiplier равен 1.0. Путь не зависит от `BL` critical success. См. журнал §14.53.
- [ ] Проверить runtime activation/counter availability Type ID 11 и случаи, когда source heal вычисляется, но receiver-side HP update может быть заблокирован собственным gate `+0x303`.
- [ ] Проверить counter depletion/replenishment и runtime-срабатывание Type ID 11/12.
- [x] **Статическая цепочка Type ID 12 / Type ID 13 восстановлена.** Type ID 12 в `0x0042E384` рекурсивно передаёт отражённую часть damage на другой combatant; при наличии Reflect у обеих сторон возможна цепочка, обычно ограниченная counter decrement. Bypass decrement при property ID 7 == 5 не имеет отдельного recursion-depth guard в этом handler-е. Attack Type ID 13 запускает отдельный однократный source-side вызов из caller `0x0043A4B6`, внутри которого снова может начаться Type ID 12 reflection chain; `0x0042E384` сам не проверяет Type ID 13 flag. См. журнал §14.51.
- [ ] Проверить runtime counter values/replenishment, достижимость bypass `property ID 7 == 5` одновременно на обеих сторонах и фактическую глубину/завершение reflection chain.

### State transitions и Support gates

- [ ] Установить смысл Support component `+0x78` и helper `0x0042B11C` для Support Type ID 13; отделить фактическое действие от embedded string. Runtime lookup path уже описан в `passive/movement-jump-support.md`.
- [ ] Проверить runtime reachability Active dispatcher Type IDs 17–21 и подтвердить в игре соответствие condition codes 1–5. Статическая карта уже установлена: Type ID 17 → Poison/code 1; 18 → Burn/code 2; 19 → Curse/code 3; 20 → Freeze/code 4; 21 → Silence/code 5. Перед установкой нового состояния `0x0042F4C0` очищает предыдущее значение `component+0x68`.
- [x] **Игровые condition codes 1–5 статически сопоставлены:** `component+0x68` хранит одно из состояний Poison=1, Burn=2, Curse=3, Freeze=4, Silence=5. Handlers Type IDs 17–21 устанавливают эти значения через `0x00439563`; перед новым состоянием `0x0042F4C0` очищает предыдущее. Детали полей/cleanup см. §14.60.
- [x] **Статические immunity gates определены:** Type ID 19 (`No conditions`, fallback `0.0`) — реальный общий gate: ненулевой return пропускает condition application. Type IDs 14–18 (`Can't be poison/burn/frozen/silent/curse`) в соответствующих handlers вызываются с fallback `0.0`, но return сразу discarded; helper side effects (counter consumption) остаются, однако эти значения не блокируют применение соответствующего статуса в inspected path. См. полный audit §14.58. Это code-level mismatch с embedded labels; runtime и возможные внешние/non-helper paths не проверены.
- [ ] Проверить runtime cleanup/restore при смене состояний и повторной активации. Статически: Poison/Burn очищают condition code; Curse восстанавливает три поля reciprocal `1/0.7`; Freeze восстанавливает `+0xD0` множителем `2.0`, но оставляет сброшенным charge-like field; Silence cleanup повторно очищает `+0x2FC/+0x2FD` вместо возврата к `1`, что может оставлять spell/action paths отключёнными. См. §14.60.

## Данные и пользовательский crosswalk

- [ ] Сверить номера, описания и параметры с пользовательской картой `spell_behavior_index_map.xlsx`, используя уже сохранённый структурный аудит FBS03. Не объявлять конкретное row-to-index соответствие подтверждённым, если соответствующее значение строки отсутствует в доступной расшифровке.
- [ ] Сохранить известные расхождения Critical A `0x09`, Support P `0x0F–0x13` и Support P `0x1E–0x22`; не исправлять их по одному только embedded string.
- [ ] Для игровых заметок «не работает» оформить отдельные воспроизводимые сценарии с SHA EXE/FBS, составом сторон и измеряемым результатом.

## Правило завершения

Вопрос закрывается только в пределах фактически полученного доказательства. Статическая реконструкция handler-а не закрывает runtime reachability; наличие записи не закрывает вопрос counter activation; совпадение номера не закрывает mapping между Spell Effect, Behavior index и Type ID. Для наблюдаемых ошибок отдельно фиксировать факт воспроизведения, ожидаемое поведение и установленную причину; закрытие одной из этих частей не означает автоматического закрытия остальных.
