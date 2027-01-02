# Critical A 0x01–0x05 — временное увеличение получаемого урона

**Система:** Attack / Critical Hit Behaviour.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Метод:** статический анализ initializer, constructor, getter, hit-result path, status queue, dispatcher и restore path.  
**Статус:** статическая цепочка обработчика подтверждена; **исследование не закрыто**. Пользователь сообщил о баге Critical A, точный этап возникновения которого пока не установлен.

## 1. Записи и параметры

Getter: `0x004946C4`. Таблица: base `0x005FEA50`, stride `0x2C`, 43 записи.

Записи Critical A `0x01–0x05` создаются через initializer `0x00499C13` и constructor `0x00499B7E`. У всех:
- Type ID `[record+0x04] = 1`;
- duration-like field `[record+0x20] = 5000`;
- multiplier `[record+0x1C]` соответственно 1.2, 1.4, 1.6, 1.8, 2.0.

| Index | Multiplier | Текст записи |
|---:|---:|---|
| `0x01` | 1.2 | 20% more damage at the enemy |
| `0x02` | 1.4 | 40% more damage at the enemy |
| `0x03` | 1.6 | 60% more damage at the enemy |
| `0x04` | 1.8 | 80% more damage at the enemy |
| `0x05` | 2.0 | 100% more damage at the enemy |

Пользовательский целевой диапазон — `0x01–0x04`. Индекс `0x05` исследован как соседняя запись, но не включается в целевую группу автоматически.

## 2. Получение записи и регистрация

В исследованном прямом hit path:

1. `0x0043A4B6` выбирает receiver и передаёт его в `0x004497C5`, затем в `0x0042E384`.
2. При локальном условии `BL != 0` функция `0x004497C5` читает property ID `0x0D` у выбранного receiver через `0x004946A5` / `0x004946C4`.
3. Значение свойства используется как индекс Attack/Critical Hit Behaviour table; pointer на запись сохраняется в `result+0x08`.

Функция `0x004946C4` трактует property ID `0x0D` как индекс Attack/Critical Hit Behaviour table и проверяет диапазон `0..42` перед вычислением record pointer. Это не Support Behaviour index. Локальный `BL` — флаг успешного critical check: он сбрасывается в 0 в начале расчёта и устанавливается в 1 при успешной ветви random/threshold check; property ID `0x0D` читается только при `BL != 0`.

Регистрация в status list через `0x0042EE23` дополнительно зависит от условий в `0x0042E384`, в частности:
- `receiver+0x314 == 5`;
- reflect-related local gate, связанный с Support Type ID 12 и `result+0x10`.
- результата lookup Support Type ID 10, если Support component существует.

Это условия регистрации эффекта, а не универсальные gates HP update. Type ID 12 может подавить регистрацию при reflection; Type ID 10 может блокировать её при успешном counter-gated lookup. Подробности Support gates приведены в [critical-hit-modifiers.md](../passive/critical-hit-modifiers.md) и [общей модели Support](../passive/README.md).

## 3. Дополнительный producer и lifecycle gates

Помимо hit-result path существует второй статический producer: dispatcher `0x004BDF40` направляет discriminator `2` в `0x004BE7D0`; та получает Critical A record pointer по индексу `[event+0x24]` через `0x00494896` и добавляет его в status list через `0x0042EE23`. Однако этот dispatcher относится к объектному семейству с embedded strings `Client game created/destroyed` и `Player(...) assigned to this client`. Поэтому данный путь следует считать client-game/player-assignment path, пока не доказано, что он участвует в обычном одиночном бою.

Для основного status-list path gates имеют разные lifecycle sources:
- `receiver+0x303`: enable gate части прямых HP updates; устанавливается в 1 в трёх исследованных setup paths и очищается bulk routine `0x004CD000.
- `receiver+0x304`: enable gate status-list/update phase; устанавливается `0x0042E110`, очищается `0x0042E1DA`.
- `receiver+0x314`: status-list dispatch требует значение 5; `0x0042DC18` при нулевом HP-like field `[receiver+0x284]+0x5C` переводит state в 4.

Эти условия независимы: успешная регистрация, прямое применение HP delta и последующая обработка status list — разные стадии. Повторное наложение сначала снимает предыдущий Type ID 1 multiplier через `0x0042E701`, затем ставит новую запись с задержкой 250 ms; поэтому возникает временной gap без бонуса. Если `+0x304` блокирует dispatch до наступления expiry, запись может активироваться уже после своего expiry и сразу быть восстановлена. Это статически установленные сценарии, но ни один из них пока не установлен как причина конкретного наблюдаемого бага.

## 4. Применение и время жизни

После регистрации:
1. `0x0042EE23` добавляет entry в очередь `receiver+0x29C`.
2. `0x0042EE65` обрабатывает entry после наступления due-time и выбирает handler по Type ID.
3. Type ID 1 handler `0x0042EEE0–0x0042EF01` сохраняет прежнее значение `receiver+0x31C` в `receiver+0x2F8`, затем умножает `+0x31C` на `record+0x1C`.
4. После вычисления и коррекции result delta функция `0x0042E384` проверяет `receiver+0x303`; если gate ненулевой, участок `0x0042E4B1–0x0042E4C7` умножает delta на `receiver+0x31C`, конвертирует её через `0x00535370` и передаёт в `0x00439643` для обновления HP. Это downstream application stage, а не часть арифметики `0x004497C5`.
5. `0x0042E62E` проверяет expiry; `0x0042E701` восстанавливает прежний множитель.

Queue entry создаётся с due-time `hit-time + 250 ms`; expiry задаётся от hit-time как `hit-time + 5000 ms`. При своевременном dispatch nominal active window составляет около 4750 ms. Это подтверждено трассировкой time structure в журнале §§34+; queue delay и duration — разные стадии.

## 5. Открытая проблема: runtime bug

Известно, что Critical A не работает ожидаемым образом в целевом сценарии; точное место возникновения бага не локализовано. Наличие статически подтверждённых getter, registration path, Type ID 1 handler и restore path не закрывает этот вопрос.

Следующее исследование должно различить стадии, на которых может теряться ожидаемое поведение:

1. **Critical decision:** устанавливается ли `BL = 1` для тестового попадания.
2. **Property lookup:** какое значение property ID `0x0D` прочитано у receiver и какой Attack index возвращает `0x004946C4`.
3. **Record registration:** записан ли ожидаемый pointer в `result+0x08`, проходит ли ветвь `0x0042E384` и какой gate её пропускает.
4. **Queue:** появляется ли entry в `receiver+0x29C`, какое значение due-time передано и доходит ли consumer `0x0042EE65` до записи.
5. **Effect activation:** вызывается ли Type ID 1 handler и меняются ли `receiver+0x31C` / `receiver+0x2F8`.
6. **Damage application:** доходит ли конкретное попадание до `0x0042E384` → `0x0042E4B1`, открыт ли `+0x303`, и относится ли попадание к main hit path или к отдельному HP-update caller. Статическая object flow для основного пути уже подтверждает один и тот же combatant pointer на стадиях регистрации, Type ID 1 dispatch и последующего receiver-side damage application; runtime instance/timing остаются непроверенными.
7. **Expiry/restore:** не происходит ли преждевременное истечение или некорректное восстановление множителя.

Это план локализации, а не утверждение, что баг уже сводится к одной из перечисленных стадий. Требуется контролируемый runtime trace с известным Critical A index, одинаковыми участниками/условиями и записью состояния до и после попадания.

## 6. Ограничения

- Статическая цепочка handler-а подтверждена; runtime-достижимость всех индексов и корректное поведение в игре не доказаны.
- `receiver+0x303 != 0` отдельно разрешает прямой HP update; при нуле пропускается этот update.
- `receiver+0x304 != 0` отдельно разрешает status-list/update phase.
- `+0x31C` применяется в downstream path `0x0042E384` (`0x0042E4B1`) при `+0x303 != 0`; некоторые другие HP callers могут обращаться к `0x00439643` напрямую и обходить этот множитель.
- **Статическая object identity для основного hit path подтверждена:** `0x0042E384` регистрирует запись в очереди через `this` (`ESI`); `0x0042EE65` и Type ID 1 handler обрабатывают ту же очередь/тот же `this` и меняют его `+0x31C`; внешний hit caller `0x0043A4B6` позднее передаёт выбранный receiver как `ECX` в `0x0042E384`, где читается receiver `+0x31C`. Неизвестны runtime instance/timing и применимость к конкретному наблюдаемому попаданию. Не завершена классификация всех HP-update callers и проверка возможных indirect writers. Причина бага остаётся открытой.

## 7. Источники

- [Общая архитектура effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Подробный журнал Critical A](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§12, 14, 21–22, 24–30, 34–40, 14.43–14.53, 14.75.
- [Support critical modifiers and registration gates](../passive/critical-hit-modifiers.md).
- [Knowledge register](../../knowledge-register.md).

## 4.1. Status-update gate and combatant-group lifecycle

Combatant vtable `0x005A5FAC` maps slot `+0x18` to `0x0042E110` (sets `+0x304 = 1`) and slot `+0x1C` to `0x0042E1DA` (calls `0x0042E701` to restore the current active effect, then clears `+0x304`).

Per-combatant update method `0x0042DC18` processes the queue and timed effects only when `+0x314 == 5` and `+0x304 != 0`.

A confirmed group manager path exists: `0x00422A30` iterates combatant children and calls slot `+0x18`; `0x00422812` iterates the same children and calls slot `+0x1C`. Child identity is established by `0x004227C1`, which reads each child's HP-component pointer at `+0x284` and component HP at `+0x5C`. Wrapper methods `0x004217C2` / `0x004217B1` call group enable/disable; their vtable is `0x005A5DC0`.

The higher-level state-machine object with vtable `0x005A7870` stores a controller pointer at `+0x08` (constructor `0x004A5BA9`). Its update method `0x004A7A98` reads the controller state through `0x0042106C` and invokes controller virtual slots `+0x18` / `+0x1C`; those slots match the enable/disable wrappers above. The exact constructor-argument provenance and the gameplay meaning of the state branches remain to be closed, but this is a substantially stronger path than the unrelated scene group helpers.

The helpers `0x0058F4A9` / `0x0058F4D0` are excluded: their constructor `0x0058F3A3` creates and stores scene/render objects, not combatant objects.

The dispatcher `0x0042EE65` also calls `0x0042E701` before dispatching each newly due record. It therefore restores the current record before making the next record current. Critical A can be replaced by another due Behaviour on the same combatant before its nominal 5000-unit expiry.

## 4.2. Corrected `+0x31C) writer inventory

The explicit combatant-field writes found in the original EXE are:
- constructor/setup initialization to 1.0 at `0x0042D0A5`, `0x0042D243`, `0x0042D3B9` and shared initializer `0x0042D402`;
- Type ID 1 multiplication through the pointer created at `0x0042EEEC` and stored at `0x0042EEFF`;
- restore from saved `+0x2F8` at `0x0042E72F`.

The earlier candidates `0x0047F94E`, `0x0047FF87` and `0x00480864` are unrelated-class fields: their object vtables are `0x005A7368` / `0x005A73D4`, not combatant vtable `0x005A5FAC`. They are not evidence of an in-combat overwrite of the Critical A multiplier.

## 4.3. Main-hit coverage versus direct HP-update callers

The generic HP updater `0x00439643` does not read `+0x31C`. The main spell hit path applies the multiplier in its caller at `0x0042E4B1` before invoking the updater.

The other direct callers are not one homogeneous class. Static caller-context review separates:
- periodic/timed condition damage (`0x0042ECFF`, `0x0042ED43`, `0x0042EDF9`, `0x0042EE12`), which bypasses `+0x31C`;
- Attack Behaviour Type ID 6 direct damage (`0x0042EFDA`), which is a different Behaviour action, not Critical A Type ID 1;
- HP refill/setup and state-transition paths (`0x00439593`, `0x00473652`, `0x004CCEA4`, `0x004CD309`), which must not be treated as incoming spell damage;
- helper/group/interaction callers (`0x00423856`, `0x0042F6E3`, `0x004CF1E2`) whose full gameplay scope is not yet established.

Thus the confirmed ordinary spell-hit path does use the Critical A multiplier, while some periodic/timed HP damage paths do not. Whether those ticks are intended to count as “damage received” under Critical A remains a gameplay-semantics question. Do not infer a Critical A bug merely from the existence of direct calls to the generic HP updater; see journal §§14.91–14.92.


## 7. Critical decision and independent application gates

The main attack calculation 0x004497C5 uses Support Behaviour Type ID 6 in its critical threshold calculation. Its local BL starts at zero and becomes one only on the successful random/threshold branch. Only then does the function read the property 0x0D index through 0x004946A5. If that index is nonzero, 0x004946C4 returns the Critical A record pointer and stores it in result+0x08; the numeric index itself is stored separately in result+0x0C. The function then sets [result+0x11] = 1. The marker is therefore not proof that a Critical A record pointer was selected: index zero leaves result+0x08 without a selected record.

The fields in this result structure must not be conflated:
- [result+0x08] is the Critical A Behaviour record pointer subsequently consumed by the status-registration path (when a nonzero index produced one);
- [result+0x0C] is the numeric property 0x0D index, not a second pointer;
- [result+0x11] is the byte marker set by the successful critical branch;
- [result+0x10] is a separate byte read by the Reflect branch in 0x0042E384.

After calculation, 0x0043A4B6 passes the same selected receiver (ESI) and the result structure to 0x0042E384. Its registration path has separate gates: status state +0x314, Reflect Support Type ID 12 together with [result+0x10], and Support Type ID 10. The Reflect branch can redirect damage through a recursive 0x0042E384 call; it is not the critical-success test. The Support Type ID 10 check is a registration gate and does not by itself prove cancellation of already-calculated ordinary critical damage.

The later HP application gate is independent: [receiver+0x303] == 0 skips the HP updater, while a nonzero value allows the code to multiply the delta by [receiver+0x31C]. The field is initialized to 1 in three setup paths (0x0042D079, 0x0042D217, 0x0042D38D) and cleared for child objects by bulk routine 0x004CD000 at 0x004CD03C. The runtime state and timing represented by that group-level clear remain unresolved.

Thus the static pipeline now separates critical decision, result-record selection, status registration, effect activation, and HP application. This narrows future investigation but does not yet identify which stage causes the reported in-game bug. See journal §14.93.

## 8. Queue order relative to HP application

The main hit-result path calls `0x0042E384`. When the registration gates pass, that function first restores any currently active Behaviour through `0x0042E701`, computes the timing fields, and appends the new record through `0x0042EE23`. Only after the registration/Reflect branches does it reach the HP application block at `0x0042E4A7–0x0042E4C7). If `receiver+0x303 != 0`, the current signed damage delta is multiplied by the current `receiver+0x31C` and passed to `0x00439643), which adds the signed delta to HP and clamps it to the valid range.

The new entry's activation threshold is base time +250. It is not dispatched inside `0x0042E384): the separate per-combatant update method `0x0042DC18` calls `0x0042EE65` when `+0x314 == 5` and `+0x304 != 0). Therefore the newly queued Critical A multiplier cannot affect the HP delta of the same hit that registered it. It can affect later qualifying damage after its queue threshold has been reached and the Type ID 1 handler has updated `+0x31C`.

The list is a doubly linked list appended at the tail by `0x0042F7D5`. The consumer scans from head to tail, skips entries whose `entry+0x10` threshold is still in the future, dispatches due entries, and unlinks each dispatched node through `0x0055B34C`. It is not a timestamp-sorted priority queue and does not stop at the first pending entry. If several entries are due in one scan, each dispatch first restores the previously active Behaviour; the last processed due entry remains current rather than stacking multiplicatively with all earlier entries.

For the main hit producer, `entry+0x10 = base time +250`, while the active Behaviour expiry is stored separately as `receiver+0x2F4 = base time + record+0x20` (5000 units for Critical A). Thus the nominal post-activation window is about 4750 time units, assuming the same monotonic clock. The exact clock unit and update cadence are not yet proven.

**Reapplication detail:** a new registration calls `0x0042E701` before appending the replacement entry. An already active multiplier is therefore restored immediately; the replacement waits for its +250 threshold. The hit that triggers reapplication then reaches HP application with the restored current multiplier, not with the old or not-yet-active new multiplier.

This is a static control-flow result, not proof of the runtime root cause. See the detailed investigation log §14.94.

## 9. Cancellation by a later Behaviour registration

There is an earlier cancellation path than queue dispatch. In the main hit-result function `0x0042E384`, a new Behaviour registration calls `0x0042E701` before appending the new pending record through `0x0042EE23`. The restore helper reads the currently active record from `combatant+0x2EC); for Critical A (Type ID 1), it restores the saved multiplier from `+0x2F8` to `+0x31C).

Therefore, if Critical A is active and a later hit-result passes the registration gates with another non-null Behaviour record in `result+0x08`, Critical A is removed immediately at registration time. The new record has not yet activated; it still waits for its own +250 threshold. The current hit's HP delta is then processed with the restored multiplier.

Independently, the queue consumer `0x0042EE65` also restores the current active Behaviour before dispatching every newly due record. Group-wide status disable through `0x00422812` → combatant `0x0042E1DA` is a third restore path.

This makes a later Behaviour registration a concrete candidate for premature Critical A cancellation, not merely an expiry issue. It remains unproven which later record, if any, is produced in the user's failing gameplay sequence. See investigation log §14.95.

**Important queue distinction:** this restore path clears the current active Behaviour state; it does not, in the examined registration path, delete earlier pending entries from the separate linked list at `combatant+0x29C`. New entries are allocated and appended independently. Repeated Critical A can therefore create repeated gaps between restoration and reactivation, but the static code does not show that it erases queued entries or permanently prevents the Type ID 1 multiplier handler from running. Persistent non-activation would need an additional condition, such as repeated registrations before dispatch or a blocked update gate. See investigation log §14.96.


## 10. Почему restore сбрасывает +0x31C

Наличие restore ветки для +0x31C не означает, что в игре существует второй Attack Behaviour, который записывает альтернативный damage multiplier. В исследованных Attack/Critical Behaviour handlers другой писатель этого поля не найден: Type ID 1 (Critical A) устанавливает множитель, а 0x0042E701 восстанавливает сохранённое значение при завершении или замене активного эффекта.

Это часть общего cleanup-протокола Active Behaviour. Общий dispatcher обслуживает и эффекты, изменяющие другие поля combatant: Type ID 2 — movement, Type ID 3 — spell loadup, Type ID 4 — jump ratio, Type ID 5 — associated counters, Type ID 11 — No critical hits; Type IDs 17–21 управляют condition state и связанными полями. Эти эффекты не являются альтернативными способами увеличения урона. См. журнал §§14.60, 14.62–14.63 и knowledge-register EXE-F-034/035.

Support Behaviour — отдельная стадия pipeline. Его modifiers участвуют в формировании/коррекции damage result; Critical A +0x31C применяется позже, в receiver-side HP application внутри 0x0042E384, после формирования signed delta и до вызова 0x00439643. Поэтому Support Behaviour не является конкурирующим writer +0x31C.

Следовательно, restore необходим, чтобы временный множитель предыдущего Critical A не остался в combatant после expiry или замены active Behaviour. Сам факт восстановления не свидетельствует о наличии другого damage multiplier. Открытый вопрос — корректна ли политика замены: повторная регистрация Critical A снимает уже действующий множитель и откладывает повторную активацию на 250 ms вместо простого продления текущего эффекта. Статический код подтверждает эту политику, но её ошибочность требует сопоставления с ожидаемым игровым поведением.


## 11. Повторное наложение Critical A: сброс до применения урона того же удара

Рассмотрим два попадания по одной фее, каждое из которых успешно проходит critical check и регистрирует Type ID 1 (Critical A).

Важен порядок внутри main hit-result path `0x0042E384`:

1. Signed damage delta текущего попадания уже рассчитан в `0x004497C5`; receiver-side multiplier `+0x31C` применяется позже.
2. Если `result+0x08` содержит Critical A record, регистрация вызывает `0x0042E701` для restore текущего active Behaviour.
3. Если предыдущий Critical A уже активен, helper возвращает сохранённое значение из `+0x2F8` в `+0x31C`.
4. Новая Critical A запись добавляется в pending queue и ждёт порога +250.
5. После регистрации тот же `0x0042E384` выполняет HP application и читает уже восстановленный `+0x31C`. Следовательно, повторно накладывающий Critical A удар не получает множитель предыдущего Critical A.

Иными словами, при таком сценарии второй удар сначала снимает активный Critical A, а затем рассчитывает изменение HP без его бонуса. Новый Critical A не может усилить тот же удар, поскольку он ещё не активирован; он может начать действовать после последующего queue update.

**Условие:** первый Critical A должен уже быть активен к моменту регистрации второго удара. Если второй удар происходит до +250 и до активации первой записи, restore не снимает ещё не установленный множитель.

Это объясняет отсутствие усиления именно на повторно накладывающем ударе. Само по себе это не доказывает, что множитель не появится на последующих ударах после активации новой записи. Подробный разбор — журнал исследования §14.98.

## 12. Полный список путей восстановления и зависимость от update lifecycle

Последующая проверка полного дизассемблирования оригинального EXE установила шесть прямых callsites общего restore handler `0x0042E701`. Этот список важен для диагностики: отсутствие нового Critical Hit Behaviour на текущем попадании само по себе не гарантирует, что множитель `+0x31C` всё ещё активен — его могли восстановить ранее по другому пути.

| Callsite | Контекст | Статическое следствие |
|---|---|---|
| `0x0042E408` | Условная регистрация входящего Critical Hit Behaviour внутри `0x0042E384` | При выполнении registration gates текущий active Behaviour восстанавливается до чтения `+0x31C` для урона этого попадания; новый descriptor ставится в очередь. |
| `0x0042EEBE` | Consumer очереди `0x0042EE65` | Перед активацией каждой созревшей записи восстанавливается предыдущий active Behaviour. |
| `0x0042E69A` | Timed update `0x0042E62E` | Восстановление при достижении deadline активного Behaviour. |
| `0x0042DD6E` | State transition в `0x0042DC18` | Restore при переходе состояния в 3 после проверки таймера `+0x310`; соответствующее игровое событие не установлено. |
| `0x0042DF84` | Другой state-transition path той же routine | Устанавливается `+0x314=2`, затем выполняется restore и вызывается `0x0042F60A`; игровая семантика перехода открыта. |
| `0x0042E1EF` | Cleanup routine `0x0042E1DA` | Restore выполняется перед сбросом `+0x304` и других lifecycle flags; это не следует отождествлять с обычным истечением пяти секунд. |

### Общие update gates и таймер Critical A

- Per-combatant update `0x0042DC18` вызывает и queue consumer `0x0042EE65`, и timed Behaviour update `0x0042E62E` только при `+0x314 == 5` и `+0x304 != 0`.
- Поэтому закрытие `+0x304` или выход из фазы 5 задерживает как повторную активацию из очереди, так и обработку expiry. Значение 250 ms у pending entry — порог готовности, а не гарантия фактической активации через ровно 250 ms.
- Для Critical A descriptor `+0x18=1`, `+0x20=5000`. При обычной timed-регистрации сохраняются start time в `+0x2F0` и deadline `+0x2F4 = start + 5000`; timed update вызывает restore, когда наблюдает наступивший deadline.
- Два state-transition callsites `0x0042DD6E` и `0x0042DF84` могут восстанавливать Behaviour независимо от обычного пятитысячного deadline. Точное соответствие фаз 2/3 игровым событиям пока не установлено.

### Диагностическое следствие

Чтобы проверить отсутствие усиления на обычном (некритическом) попадании, недостаточно проверить только critical-roll outcome этого попадания. До него Critical A мог быть снят переходом состояния, cleanup или обработкой expiry. Для конкретного runtime-сценария нужны значения/история:

- active descriptor pointer `receiver+0x2EC` и его Type ID;
- multiplier `receiver+0x31C` и saved value `receiver+0x2F8`;
- timer start/deadline `receiver+0x2F0/+0x2F4`;
- phase `receiver+0x314` и update gate `receiver+0x304`;
- очередь `receiver+0x29C` и момент фактической обработки due entries.

**Статус:** шесть прямых callsites `0x0042E701` подтверждены статическим поиском по оригинальному образцу. Это полный список прямых вызовов restore helper, но не доказательство отсутствия иных прямых/косвенных записей в `+0x31C`. Полная классификация всех writers и runtime-причина отсутствия эффекта остаются открытыми.

Подробная трассировка и адресные условия: [журнал Critical A, §§14.104–14.105](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md). Общая схема hit-result и Behaviour queue: [spell-damage-formula.md, §§22.14–22.15](../../exe-analysis/spell-damage-formula.md).
