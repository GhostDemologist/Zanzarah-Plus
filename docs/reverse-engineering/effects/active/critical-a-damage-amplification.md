# Critical A 0x01–0x05 — временное увеличение получаемого урона

**Система:** Attack / Critical Hit Behaviour.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Метод:** статический анализ initializer, constructor, getter, hit-result path, status queue, dispatcher и restore path.  
**Статус:** обработчик и цепочка регистрации подтверждены статически; runtime-достижимость каждого индекса, точная шкала времени и причина отдельных игровых сбоев не установлены.

## 1. Записи и параметры

Getter: `0x004946C4`. Таблица: base `0x005FEA50`, stride `0x2C`, 43 записи.

Записи Critical A `0x01–0x05` создаются через initializer `0x00499C13` и constructor `0x00499B7E`. У всех:
- Type ID `[record+0x04] = 1`;
- duration-like field `[record+0x20] = 5000;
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
2. При локальном условии `BL != 0` функция `0x004497C5` читает property ID `0x0D) у выбранного receiver через `0x004946A5` / `0x004946C4`.
3. Значение свойства используется как **индекс Attack/Critical Hit Behaviour table**; pointer на запись сохраняется в `result+0x08`.

Функция `0x004946C4` трактует property ID `0x0D` как индекс Attack/Critical Hit Behaviour table и проверяет диапазон `0..42` перед вычислением record pointer. Это не Support Behaviour index. Локальный `BL` — флаг успешного critical check: он сбрасывается в 0 в начале расчёта и устанавливается в 1 при успешной ветви random/threshold check; property ID `0x0D` читается только при `BL != 0`.

Регистрация в status list через `0x0042EE23` дополнительно зависит от условий в `0x0042E384`, в частности:
- `receiver+0x314 == 5`;
- локального gate, связанного с Support Type ID 12 и `result+0x10`;
- результата lookup Support Type ID 10, если Support component существует.

Это условия регистрации эффекта, а не универсальные gates HP update.

### Critical check и Support modifiers

В `0x004497C5` критический результат определяется отдельно от Critical A record: BL — флаг успешного critical check. До проверки вызываются Support Type IDs 5, 1 и 6; Type ID 6 участвует в critical probability calculation. Только при успешном critical check дополнительно запрашиваются Support Type IDs 7 и 8, чьи значения входят в итоговый damage calculation. Затем property ID `0x0D` разрешается как Critical A index и соответствующий record pointer попадает в result structure. Это три разных уровня: critical decision, Support modifiers и Critical A record registration. Подробная трассировка — журнал §14.42.

## 3. Дополнительный producer и lifecycle gates

Помимо hit-result path существует второй статический producer: dispatcher `0x004BDF40` направляет discriminator `2` в `0x004BE7D0`; та получает Critical A record pointer по индексу `[event+0x24]` через `0x00494896` и добавляет его в status list через `0x0042EE23`. Однако этот dispatcher относится к объектному семейству с embedded strings `Client game created/destroyed` и `Player(...) assigned to this client`. Поэтому данный путь следует считать client-game/player-assignment path, пока не доказано, что он участвует в обычном одиночном бою. Детали и ограничения — в исследовательском журнале, §§14.36–14.39.

Для основного status-list path gates имеют разные lifecycle sources:
- `receiver+0x303`: устанавливается в 1 в трёх исследованных setup paths; очищается bulk routine `0x004CD000`; разрешает часть прямых HP updates.
- `receiver+0x304`: устанавливается в 1 методом `0x0042E110`, очищается в `0x0042E1DA`; разрешает status-list/update phase.
- `receiver+0x314`: status-list dispatch требует значение 5; `0x0042DC18` при нулевом HP-like field `[receiver+0x284]+0x5C` переводит state в 4.

Эти условия независимы: успешная регистрация, прямое применение HP delta и последующая обработка status list — разные стадии.

## 4. Применение и время жизни

После регистрации:
1. `0x0042EE23` добавляет entry в очередь `receiver+0x29C`.
2. `0x0042EE65` обрабатывает entry после наступления due-time и выбирает handler по Type ID.
3. Type ID 1 handler `0x0042EEE0–0x0042EF01` сохраняет прежнее значение `receiver+0x31C` в `receiver+0x2F8`, затем умножает `+0x31C` на `record+0x1C`.
4. В прямом hit HP path signed delta умножается на `receiver+0x31C` перед вызовом `0x00439643`.
5. `0x0042E62E` проверяет expiry; `0x0042E701` восстанавливает прежний множитель.

Queue entry due-time формируется как base time + 250; duration-like field записи равен 5000. Это две разные временные стадии. Интерпретация значений как 250 мс и 5 секунд правдоподобна, но шкала clock и частота источника времени ещё не прослежены полностью.

## 5. Ограничения

- Статическая цепочка handler-а подтверждена; это не подтверждение runtime-достижимости всех пяти индексов.
- `receiver+0x303 != 0` отдельно разрешает прямой HP update; при нуле пропускается весь этот update.
- `receiver+0x304 != 0` отдельно разрешает dispatch очереди в update path `0x0042DC18`.
- Не все HP paths используют `+0x31C`: некоторые periodic/status/generic callers передают значения в `0x00439643` напрямую.
- Не установлены stacking/replacement semantics и причина, по которой конкретный игровой сценарий может не регистрировать эффект.

## 6. Источники

- [Общая архитектура effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Подробный журнал Critical A](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), особенно §§12, 14, 21–22, 24–30 и 34.
- [Общая архитектура Effects](../README.md) и [журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md) содержат текущую сводку; ранние промежуточные выводы сохранены в журнале.
