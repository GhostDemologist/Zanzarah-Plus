# Support Behaviour — damage modifiers в расчёте заклинания

**Образец:** оригинальный \`zanthp.exe\`, SHA-256 \`1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc\`.  
**Статус:** lookup contexts, значения таблицы и арифметическое применение подтверждены статически. Runtime activation и counter availability не проверены.

Общие правила таблицы и helper-а вынесены в [Passive Effects README](README.md); здесь описаны только особенности damage-modifier группы.

## 1. Два независимых множителя основного damage formula

Функция \`0x004497C5\` вызывает Support lookup helper \`0x0043A82B\` для Type IDs 5 и 1 с fallback 1.0. Возвращённые значения перемножаются и входят в основной SpellF multiplier до integer conversion.

Это два разных lookup context:

- Type ID 5 запрашивается из source-owned action component, связанного с текущим spell-processing slot.
- Type ID 1 запрашивается из target-associated component \`[target+0x280]\`.

Caller \`0x0043A4B6\` использует source-owned action component как arg2, а выбранный target — как arg3. Внутри \`0x004497C5\` регистры переиспользуются; к моменту Type ID 5 lookup context указывает на source action component, тогда как Type ID 1 получает сохранённый target-associated component. Это установлено для данного прямого hit path.

## 2. Type ID 5 — усиление урона текущего заклинания

Support P indices 5–9 имеют Type ID 5 и float \`record+0x1C\`:

| Support index | Multiplier | Изменение |
|---:|---:|---:|
| 5 | 1.2 | +20% |
| 6 | 1.4 | +40% |
| 7 | 1.6 | +60% |
| 8 | 1.8 | +80% |
| 9 | 2.0 | +100% |

Type ID 5 lookup привязан к тому же index/context, который caller использует для текущего spell-processing slot. Его результат перемножается с Type ID 1 factor в \`0x00449891\` и входит в основной SpellF. Это не post-damage HP side effect и не Attack/Critical Hit Behaviour Type ID 1.

## 3. Type ID 1 — снижение урона на стороне target

Support P indices 1–4 имеют Type ID 1 и значения:

| Support index | Multiplier | Снижение получаемого урона |
|---:|---:|---:|
| 1 | 0.8 | 20% |
| 2 | 0.5 | 50% |
| 3 | 0.2 | 80% |
| 4 | 0.0 | 100% |

В \`0x004497C5\` Type ID 1 читается из target-associated component \`[target+0x280]\` и перемножается с Type ID 5 factor. На этом call path значения уменьшают основной damage result, получаемый target-ом. Для отсутствующей записи или неуспешного counter gate caller использует fallback 1.0, то есть дополнительного снижения от этого lookup нет.

Не следует путать этот Support Type ID 1 с Attack/Critical Hit Behaviour Type ID 1, который временно изменяет \`receiver+0x31C\` после регистрации Critical A record.

## 4. Общий lookup gate

Оба lookup выполняются через \`0x0043A82B\`. При property ID 7 == 5 helper возвращает record parameter без decrement. В противном случае параметр возвращается только при ненулевом associated counter, который уменьшается на 1; при нуле возвращается fallback 1.0.

Таким образом, табличные коэффициенты описывают результат успешного lookup, а не гарантированное постоянное действие эффекта. См. общую модель в [Passive Effects README](README.md).

## 5. Integer conversion

Основной damage float проходит через \`0x00535370\` до записи integer result. Helper временно устанавливает x87 rounding-control bits 10–11 в \`11b\`, выполняет \`FISTP\` и восстанавливает исходное control word. Это signed conversion с округлением к нулю, а не round-to-nearest.

Type ID 5 и Type ID 1 применяются до этой конверсии. Дробная часть отбрасывается на финальной границе; runtime boundary tests на конкретных игровых значениях не проводились. Та же conversion routine используется в reflected-damage path и Type ID 11 HP amount.

## 6. Границы вывода

Подтверждено статически для прямого hit path:

- Support P 5–9 → Type ID 5 → source-side active-spell multiplier 1.2–2.0.
- Support P 1–4 → Type ID 1 → target-side damage multiplier 0.8/0.5/0.2/0.0.
- Оба множителя входят в основной damage formula до integer conversion.
- Lookup может вернуть fallback и расходовать counter согласно общему helper logic.

Не установлено:

- runtime availability и фактические counter values/replenishment;
- все игровые сценарии, в которых каждый multiplier доступен;
- row-to-index mapping конкретных Spell records без соответствующей версии raw FBS03;
- переносимость source/target context map на другие callers общего Support helper.

## Источники

- [Общая формула урона](../../exe-analysis/spell-damage-formula.md), §§7–9, 17–18.
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая модель Support Behaviour](README.md).
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.49–14.52.