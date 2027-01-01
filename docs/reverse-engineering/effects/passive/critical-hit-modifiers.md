# Support Behaviour — critical-hit modifiers и запрет регистрации Critical A

**Образец:** оригинальный \`zanthp.exe\`, SHA-256 \`1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc\`.  
**Статус:** статические lookup contexts, параметры и арифметические роли подтверждены. Runtime activation/counter availability не проверены.

Общая модель Support table и counter-gated lookup описана в [Passive Effects README](README.md). Здесь приведены особенности critical-related Type IDs.

## 1. Type ID 6 — множитель порога critical check

Support P indices 25–29 имеют Type ID 6 и multipliers 1.2, 1.4, 1.6, 1.8, 2.0. В прямом hit path lookup выполняется на source-owned action component через \`0x0043A82B\`, fallback равен 1.0.

### Статически восстановленная critical decision

В \`0x004497C5\` charge object инициализируется/обновляется отдельными функциями:

- \`0x00439FAE\` устанавливает \`+0x1C = 0.0\`, \`+0x40 = 5.0\`, \`+0x18 = 1.0\), \`+0x3C = 0.5\).
- \`0x0043A254\` накапливает progress в \`+0x1C\` с использованием rate-like множителя \`+0x18\`.
- \`0x0042EA82\` вызывает update для component \`[combatant+0x280]\`.

Нормализованный charge:

\`q = min(1.0, progress / 5.0)\`.

Critical check использует \`P\` из source-side stat component \`+0xC8\`. Producer \`0x00439E30\` рассчитывает его из property ID \`0x15\`, level-like scaling \`component+0x3C / 60\` (с нижней границей 0.001) и дополнительного множителя 0.5 при \`component+0x68 == 3\`:

\`P = base(PropertyID 0x15) * max((component+0x3C)/60, 0.001) * (0.5 if component+0x68 == 3 else 1.0)\`.

Для property values 0–4 base coefficients равны 1.00, 1.15, 1.30, 1.45 и 1.60; для иных значений в producer-е не задаётся ненулевой base coefficient.

Затем:

- при \`q < 0.5\` random check пропускается;
- при \`0.5 <= q < 1.0\` одно значение \`R\` сравнивается с \`P * TypeID6\`;
- при \`q >= 1.0\` одно значение \`R\` сравнивается с \`2 * P * TypeID6\`;
- при успешном сравнении устанавливается локальный \`BL = 1\`, который позднее разрешает Critical A property lookup.

\`P\` и \`q\` — машинно-кодовые операнды; не следует автоматически переименовывать \`P\` в «процент шанса». Это статическая модель decision path, а не подтверждённая runtime frequency критических попаданий.

### Общий random pool и counter side effect

\`R\` берётся из общего 500-entry float pool по адресу \`0x005F33B0\`. Инициализатор \`0x0040C799\` заполняет его значениями с шагом 0.001 в диапазоне 0.000–0.999; global index \`0x005F4350\` используется несколькими подсистемами, а не только critical hit.

Type ID 6 lookup выполняется до ветвления по \`q\`. Поэтому успешный Support lookup может уменьшить associated counter на 1 даже при \`q < 0.5\`, когда random value вообще не читается и critical check пропускается. При property ID 7 == 5 decrement bypass действует согласно общей модели helper-а.

## 2. Type ID 7 — source-side critical damage multiplier

Support P indices 10–14 имеют Type ID 7 и значения 1.2–2.0. Lookup выполняется на source-owned action component и только после успешного critical check. Полученный factor входит в critical damage calculation.

Это Support Behaviour critical-only factor, а не Attack/Critical Hit Behaviour Critical A record. Type ID 7 повышает damage, наносимый source при успешном critical check; он не является временным receiver-side multiplier.

## 3. Type ID 8 — target-side reduction of critical damage received

Support P indices 15–19 имеют Type ID 8 и значения 0.8, 0.6, 0.4, 0.2, 0.0. Lookup выполняется из target-associated component \`[target+0x280]\`, после успешного critical check; значение умножается на critical damage result.

Таким образом, при успешном lookup эти записи снижают critical damage, получаемый target-ом, на 20/40/60/80/100%. Embedded strings в EXE повторяют формулировку про увеличение критического урона, но это противоречит target-side context и фактической арифметике; строка не является точным описанием направления эффекта.

## 4. Type ID 10 — gate регистрации Critical A, не отмена critical hit

Support index 45 / Type ID 10 имеет parameter 0.0. В \`0x0042E384\` lookup выполняется на \`[receiver+0x280]\` с fallback 1.0 только при совокупности условий:

- receiver находится в state \`+0x314 == 5\`;
- \`result+0x08\` содержит Critical A record;
- reflect-related local flag равен нулю.

Если Type ID 10 record успешно найден и counter gate пройден, helper возвращает 0.0. Handler пропускает вызов \`0x0042E701\` и добавление Critical A record в status list.

**Граница:** этот gate находится после того, как \`0x004497C5\` уже вычислил critical damage result. Он блокирует регистрацию дополнительного временного Critical A effect, но не отменяет уже рассчитанный критический урон в этом path. Наличие записи без доступного counter не гарантирует блокировку.

## 5. Не смешивать с Attack/Critical Hit Behaviour

- Attack/Critical Hit Behaviour indices 1–5 — отдельные временные эффекты Type ID 1, применяемые через status queue к \`receiver+0x31C\`.
- Support P indices 10–14 — Type ID 7, source-side critical damage multiplier.
- Support P indices 15–19 — Type ID 8, target-side critical damage reduction.
- Support P indices 25–29 — Type ID 6, multiplier critical-check threshold.
- Support P index 45 — Type ID 10, gate регистрации Critical A.

Похожие embedded strings не делают эти записи одной системой.

## 6. Границы вывода

Подтверждено статически: charge/critical control flow, источник P, Support Type ID 6 values, shared random pool, source/target contexts Type IDs 6–8, arithmetic direction Type ID 8 и регистрационный gate Type ID 10.

Не установлено: runtime значения charge/P/counters, replenishment counter, фактическое распределение critical outcomes, игровые имена property IDs и переносимость context map на другие callers Support helper.

## Источники

- [Общая формула урона](../../exe-analysis/spell-damage-formula.md), §§8, 17–18.
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая модель Support Behaviour](README.md).
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.43–14.46, 14.49–14.52.