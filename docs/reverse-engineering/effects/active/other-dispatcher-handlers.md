# Active Behaviour Type IDs 2–8, 10–12 и 14–16 — прочие dispatcher handlers

**Система:** Attack / Critical Hit Behaviour status dispatcher.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** code-level операции подтверждены статически; игровые названия, runtime reachability и полная связь с отдельными Spell rows требуют дополнительных доказательств.

## 1. Назначение документа

Этот документ дополняет индивидуальные описания:
- [Critical A Type ID 1](critical-a-damage-amplification.md);
- [Type ID 9 movement gate](movement-gate.md);
- [Type ID 13 secondary damage](secondary-damage-application.md);
- [Type IDs 17–21 state transitions](state-transitions.md).

Здесь собраны остальные ветви Active dispatcher, для которых уже установлено конкретное машинное действие. Type ID всегда означает поле `[Attack/Critical Hit Behaviour record+0x04]`, а не индекс записи или Support Type ID.

## 2. Сводка handlers

| Type ID | Branch | Подтверждённая операция | Restore |
|---:|---:|---|---|
| 2 | `0x0042EF06` | Сохраняет `[combatant+0x58]+0x2C` и умножает поле на `record+0x1C`. | Восстанавливает исходное `+0x2C`. |
| 3 | `0x0042EF28` | Сохраняет Support component `+0x18` и умножает его на `record+0x1C`. | Восстанавливает Support `+0x18`. |
| 4 | `0x0042EF4C` | Через `0x0042F8C1` читает normalized component value, сохраняет его, умножает на `record+0x1C` и записывает через `0x0042F8D6` в component `+0x78`. | Отдельной ветви restore в `0x0042E701` нет. |
| 5 | `0x0042EF93` | Через `0x0043A8DF` изменяет поле `+0x1C` двух связанных Support component objects с дополнительной property-7 gate. | Отдельной ветви restore в `0x0042E701` нет. |
| 6 | `0x0042EFB2` | При `combatant+0x303 != 0` преобразует отрицательный `record+0x1C` и применяет delta через `0x00439643`. | Отдельной ветви restore в `0x0042E701` нет. |
| 7 | `0x0042F1AE` | Очищает byte `combatant+0x2FC`. | Устанавливает `+0x2FC = 1`. |
| 8 | `0x0042F1BA` | Очищает byte `combatant+0x2FD`; flag gate-ит отдельные spell/loadup paths. | Устанавливает `+0x2FD = 1`. |
| 10 | `0x0042F205` | Устанавливает `+0x2FF = 1`; записывает `+0x310 = queue due-time + record+0x20`. | Очищает `+0x2FF`. |
| 11 | `0x0042F1D2` | Сохраняет Support component `+0xC8` и умножает его на `record+0x1C`. | Восстанавливает Support `+0xC8`. |
| 12 | `0x0042F1F9` | Устанавливает byte `combatant+0x300 = 1`; flag читается action/spell-selection path. | Очищает `+0x300`. |
| 14 | `0x0042F22E` | Сохраняет `[combatant+0x58]+0x2C` и умножает его на -1.0 (меняет знак). | Восстанавливает исходное `+0x2C`. |
| 15 | `0x0042F248` | Ищет подходящий entity в bounded collection и передаёт найденный объект во внешние interface methods. | Отдельной ветви restore нет. |
| 16 | `0x0042F2AE` | При `[combatant+0x2B8] == 1` сохраняет resource/interface state и устанавливает `+0x302 = 1`. | Очищает `+0x302` и восстанавливает resource/interface snapshot. |

Type ID 9 и 13 намеренно вынесены в отдельные документы; Type IDs 17–21 — в документ о component-state transitions.


## 2.1. Pending Critical A queue and group lifecycle

Critical A registration does not place the record directly into the active slot. `0x0042EE23` allocates a `0x18`-byte node and inserts it into the doubly linked list rooted at combatant `+0x29C/+0x2A0` via `0x0042F7D5`. The node stores the Behavior record pointer at `+0x08`, due/activation time at `+0x10`, and a producer-supplied auxiliary value at `+0x14`. On the ordinary hit-result producer (`0x0042E384`), these time arguments are `hitTime+250` and `hitTime`. The separate client-game/player-assignment producer (`0x004BE7D0`) passes `[event+0x00]` directly as due-time and `0` as `+0x14`; its due-time must not be assumed to be `hitTime+250`.

`0x0042EE65` consumes this list when combatant state is 5 and update flag `+0x304` is nonzero. It compares current time with node `+0x10`; nodes not yet due remain queued. Due nodes are promoted to the active record slot (`+0x2EC`) and dispatched.

The genuine combatant-group manager `0x00422812` iterates verified combatant children and calls their vtable slot `+0x1C` (`0x0042E1DA`); controller wrapper `0x004217B1` exposes group disable, and state-machine update `0x004A7A98` reaches it in the state-10 / event-byte-zero branch. (Do not confuse this with generic scene-group helpers `0x0058F4A9/0x0058F4D0`, which operate on render objects.) Combatant teardown `0x0042E1DA` restores/clears the *currently active* record via `0x0042E701` (`+0x2EC`, `+0x2F0`, `+0x2F4`) and clears `+0x304`, but does **not** clear pending list `+0x29C/+0x2A0`. Pending nodes therefore survive deactivation and can be processed after reactivation. The explicit list clear/free helper `0x0042F7FD` is called by full destructor path `0x0042D742`, not by group teardown.

Consequently, an inactive interval can delay queue processing without deleting pending records. If a record's absolute expiry time has already passed when its delayed node is processed, the handler may be applied and then immediately restored by expiry processing; the exact overdue-node runtime behavior still needs a controlled trace.

### Queue replacement and expiry ordering

`0x0042EE65` processes due pending nodes one at a time. Before dispatching each due node it calls `0x0042E701` to restore the previous active record, then installs the new record pointer in `+0x2EC`. There is one active Critical A slot: pending records can queue, but active effects replace one another rather than stack.

Queue due time is stored at node `+0x10` as `hitTime+250`; ordinary active expiry is stored separately as `hitTime+record+0x20`. The consumer checks due time but does not reject a node whose expiry has already passed; expiry processing follows queue consumption. A delayed node may therefore apply and immediately expire. Pending nodes survive group teardown as described in §2.1.

`record+0x24` is not read by the inspected registration, queue, expiry, restore or apply handlers. Its role in other code paths remains unknown.
## 3. Детали специальных ветвей

### Type ID 5 — связанные Support component objects

Dispatcher вызывает `0x0043A8DF`, которая получает значения из двух связанных component objects, умножает их на входной float, преобразует результат в integer и вызывает `0x00439F8B`. Последняя вычисляет delta и передаёт его в bounded counter updater `0x0044AE68`.

Это связывает Type ID 5 с counter/property infrastructure, но само по себе не устанавливает игровое название или семантику изменяемого ресурса.

### Type ID 6 — прямое HP изменение

Attack indices 6–10 имеют Type ID 6 и parameters `+0x1C = 5/10/25/30/50` (embedded strings: `produce 5/10/25/30/50 hitpoint damage`). Ветка ограничена `combatant+0x303 != 0`; parameter из Behavior record преобразуется в signed HP delta и передаётся в `0x00439643`. Это подтверждает отдельный direct HP-damage handler, но не доказывает, что все пять записей runtime-достижимы. Для Attack index `0x09` сохраняется расхождение: constructor parameter и embedded string EXE указывают 30 HP, тогда как пользовательский crosswalk указывает 40 HP; правильное игровое значение пока не установлено. Не смешивать этот Attack Type ID 6 с Support Type ID 6, который участвует в critical probability path.

### Type ID 10 — отдельный state timer

Кроме byte flag `+0x2FF`, ветка записывает `combatant+0x310 = queue due-time + record+0x20`. Это отдельное поле state timer; оно не тождественно общему expiry field `combatant+0x2F4`.

### Type ID 15 — entity search

Ветка использует bounded entity-search helper `0x0042284C`. Для Type ID 15 передаётся distance argument 5.0; внутри helper начальный distance bound равен 100.0. Кандидаты фильтруются по type/state fields, exclusion list и validity byte; расстояние получается через virtual method `+0x48`. Результат — индекс лучшего кандидата или -1. Type ID 15 затем вызывает собственную последовательность virtual methods для найденного объекта.

Runtime table record — Critical A index `0x29`, Type ID 15, `record+0x18=2`, `record+0x20=0.1`, `record+0x24=4`. Значение `record+0x18=2` использует special one-shot lifecycle: expiry handler не сравнивает обычный timestamp; restore dispatcher для Type ID 15 — no-op. Поэтому search/action не является persistent status и не имеет отдельного restore body.

### Type ID 16 — resource/interface snapshot

При `[combatant+0x2B8] == 1` ветка сохраняет состояние внешнего resource/interface объекта и устанавливает flag `+0x302`. Restore branch очищает flag и восстанавливает snapshot. Полный игровой смысл интерфейса и условия достижения ветви не установлены.

Runtime table record — Critical A index `0x2A`, Type ID 16, `record+0x18=1`, `record+0x20=1`, `record+0x24=0.1`. Apply `0x0042F52C` сохраняет интерфейсные значения в active record `+0x78..+0x88`, изменяет owner/interface state и ставит `+0x302`; restore `0x0042F60A` возвращает сохранённые значения. Standard queue activation is delayed 250 ms, while expiry is `hitTime+1 ms`, so snapshot/restore occurs in the same update pass on the ordinary Critical A path. Flag `+0x302` is not consumed by the `0x0041F780` action-selection branch (that branch checks `+0x300/+0x301`). Embedded table label `No conditions` does not describe the observed interface snapshot operation; its intended game meaning remains unknown.

## 4. Type ID 12 — Critical A index `0x26` / Instant spell burst

Attack/Critical Hit Behaviour index `0x26` (decimal 38) имеет:
- Type ID `[record+0x04] = 12`;
- `record+0x18 = 1`;
- `record+0x20 = 1`;
- `record+0x24 = 0.3`;
- embedded string `Instant spell burst`.

Apply dispatcher `0x0042F1F9` устанавливает `combatant+0x300 = 1`; restore dispatcher `0x0042E77F` очищает этот byte.

### Reader и action-selection path

В combatant update path `0x0041F780–0x0041F8B7` flags `+0x300`, `+0x301`, `+0x302` участвуют в action-selection branch. При `+0x300 != 0` routine:

1. вызывает `0x0042A601` и `0x004203AC`;
2. потребляет следующее значение общего random pool;
3. выбирает один из двух stored candidates `[object+0x17F0]` / `[object+0x17F4]` по random thresholds;
4. вызывает `0x0041566A`, затем vtable method at `+0x14` с selector `0x1E`;
5. вызывает `0x0042B246` и очищает flags `+0x300..+0x302`.

Это подтверждает, что `+0x300` является входом в action/spell-selection path. Точное игровое имя выбранного действия и условия вызова routine относительно других update phases пока не установлены.

### Queue/expiry mismatch

`0x0042E384` задаёт expiry как `hitTime + record+0x20` и ставит запись в очередь с due-time `hitTime + 250 ms`. Для index `0x26` expiry равен `hitTime + 1 ms`, то есть наступает задолго до queue activation. Combatant update path сначала обрабатывает queue через `0x0042EE65`, затем expiry через `0x0042E62E`; поэтому на стандартном queue path Type ID 12 flag `+0x300` выставляется уже после записанного expiry и очищается следующим expiry pass в том же update routine.

Это указывает на несогласованность duration и activation delay, но не объясняет само по себе наблюдавшиеся мгновенную смерть игрока, остановку вражеской феи и сбой анимации. Не установлено, соответствует ли Spell Effect variable `0x26` этому Critical A index, существует ли другой producer path, обходящий queue delay, и какой object/action получает fatal result.

## 5. Type ID 8 — Critical A index `0x1D` / no support spells

Attack/Critical Hit Behaviour index `0x1D` (decimal 29) имеет Type ID 8, embedded string `no support spells`, `record+0x18=1`, `record+0x20=1`, `record+0x24=0.5`.

Apply dispatcher `0x0042F1BA` очищает receiver byte `+0x2FD` to 0; restore dispatcher `0x0042E751` устанавливает `+0x2FD` to 1.

### Readers и ограниченный смысл gate

`+0x2FD` читается в нескольких spell/update paths:
- `0x0042EA19`: при `+0x2FD == 0` пропускается вызов `0x0043A735` для spell-loadup component update;
- `0x0049CBD7` / `0x0049CE21`: `+0x2FD == 0` прерывает аналогичный spell-loadup/update branch;
- `0x00449B23`: после проверки spell-slot object и его `[object+0x1C] != 0` функция возвращает true только если `[context+0x08]+0x2FD != 0`; это явный gate одного из spell-slot paths.

Следовательно, Active Type ID 8 управляет разрешением определённого support-spell/loadup path. Это согласуется с embedded string `no support spells`, но имеющиеся callsites не доказывают, что он блокирует только defensive spells, все support spells или само исполнение уже заряженного заклинания. Подтверждён именно gate описанных update/eligibility paths.

### Queue/expiry mismatch

Для index `0x1D` expiry задаётся как `hitTime+1 ms`, а queue activation — как `hitTime+250 ms`. На стандартном queue path `0x0042EE65` сначала очищает `+0x2FD`, затем expiry pass `0x0042E62E` в том же combatant update вызывает restore и возвращает `+0x2FD=1`. Поэтому запрет не сохраняется до следующего обычного spell/update pass при этом стандартном scheduling.

Не установлено, существует ли другой producer path без 250 ms delay и влияет ли этот gate на уже заряженные/исполняемые заклинания.

**Не путать:** Active Attack/Critical Hit Behaviour Type ID 8 / index `0x1D` — это `+0x2FD` spell/loadup gate. Support Behaviour Type ID 8 / P indices `0x0F–0x13` — отдельный target-side critical damage reduction, описанный в [Support critical modifiers](../passive/critical-hit-modifiers.md).

## 6. Ограничения общего restore switch

Restore switch `0x0042E701` содержит entries для Type IDs 1–16, но не для всех ветвей одинаково:
- Type IDs 2, 3, 7, 8, 9, 10, 11, 12, 13, 14 и 16 имеют описанные restore operations;
- для Type IDs 4, 5, 6 и 15 отдельной ветви restore в этом switch не обнаружено;
- отсутствие ветви в switch не доказывает отсутствие другого механизма завершения или очистки.

Type IDs 17–21 используют отдельный component-state cleanup path.

## 7. Источники

- [Общая архитектура Effects](../README.md).
- [Attack/Critical Hit Behaviour table](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Журнал общей инфраструктуры и dispatcher](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.9–14.12, 14.18–14.25, 14.56–14.57.
