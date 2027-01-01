# Support Behaviour — hit response: transfer-to-heal и Reflect

**Образец:** оригинальный \`zanthp.exe\`, SHA-256 \`1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc\`.  
**Статус:** статические lookup, source/target identity и HP/damage paths подтверждены; runtime activation/counter availability и глубина reflection chain не проверены.

Общая модель Support lookup описана в [Passive Effects README](README.md).

## 1. Support Type ID 11 — transfer damagepoints to own puppet hitpoints

Support index 46 / Type ID 11:
- parameter \`record+0x1C = 1.0\`;
- embedded string: \`transform damagepoints at the enemy to hitpoints at the own puppet\`.

В \`0x004497C5\` после записи signed damage delta в result structure выполняется Type ID 11 lookup на source-owned action component (arg2; \`EDI\` после \`0x0044986C\`) с fallback 0.0. При ненулевом lookup:

1. Берётся \`result+0x00\` (signed damage delta), инвертируется и умножается на Type ID 11 parameter.
2. Amount конвертируется через \`0x00535370\` (truncate toward zero).
3. \`0x0042F6CA\` получает именно source/owner combatant из \`[sourceContext+0x08]\`.
4. Helper проверяет \`[source+0x284]\ != null\` и \`[source+0x303] != 0\`; только затем вызывает \`0x00439643\`.
5. \`0x00439643\` меняет source HP field \`[component+0x5C]\`, ограничивает его диапазоном \`0..[component+0x60]\`, обновляет связанные counters/percentage fields и update flag.

Для обычного отрицательного damage delta и multiplier 1.0 это восстанавливает source HP на величину, равную абсолютному рассчитанному damage delta, с ограничением max HP. Lookup находится вне ветви успешного critical check: Type ID 11 path сам по себе не требует critical hit.

Это отдельный source-side HP restoration path, не множитель основного SpellF и не Attack Type ID 13 secondary damage. Фактический HP update всё ещё зависит от Support counter gate и source-side \`+0x303\`.

## 2. Support Type ID 12 — Reflect damage

Support index 47 / Type ID 12:
- parameter \`record+0x1C = 0.5\`;
- embedded string: \`Reflect damage\`.

В \`0x0042E384\` lookup Type ID 12 выполняется на target-associated component \`[receiver+0x280]\` с fallback 0.0. При ненулевом lookup и \`result+0x10 != 0\` handler:

1. Вычисляет reflected signed delta как исходный delta × Type ID 12 multiplier.
2. Конвертирует его через \`0x00535370\` (truncate toward zero).
3. Рекурсивно вызывает \`0x0042E384\` для другого combatant.
4. После возврата вычитает reflected delta из исходного delta; остаток проходит обычный receiver HP update path с gate \`+0x303\`.

При Support index 47 и multiplier 0.5 отражается половина signed delta, если lookup активен и reflectability flag установлен.

Reflect path также устанавливает local reflect flag, который пропускает обычную регистрацию текущего Behavior record в status queue. Поэтому Type ID 12 влияет не только на распределение damage, но и на последующую регистрацию временного эффекта на текущем receiver.

### Рекурсия и counter

Поскольку reflected call повторно входит в \`0x0042E384\`, наличие Type ID 12 у обеих сторон может создавать цепочку между combatants. В обычном counter mode каждый успешный lookup уменьшает associated counter, что может ограничить длину цепочки. При property ID 7 == 5 helper \`0x0043A82B\` обходит decrement; отдельный recursion-depth guard в \`0x0042E384\` статически не обнаружен. Если bypass доступен одновременно на обеих сторонах, бесконечная/неограниченная цепочка остаётся потенциальным риском, но её runtime reachability не проверена.

После каждого reflected fraction integer conversion выполняется отдельно. Нулевой converted delta сам по себе не гарантирует остановку: перед recursive call отдельная проверка \`reflectedDelta != 0\` не обнаружена.

## 3. Разграничение с Attack Type ID 13

Attack Type ID 13 использует target flag \`+0x301\` и запускает отдельный второй вызов \`0x0042E384\` из caller \`0x0043A4B6\` на parent/source combatant с тем же исходным result structure. Это не Support Type ID 12:

- **Support Type ID 12:** рекурсивное применение scaled signed delta внутри \`0x0042E384\`, с lookup/counter gate и reflect-related suppression of Critical A registration.
- **Attack Type ID 13:** отдельное повторное применение исходного delta на source после основного receiver call, по flag \`+0x301\`.

Эти механизмы могут взаимодействовать: внутри второго Type ID 13 вызова на source снова может сработать Support Type ID 12. Не объединять их под общим названием «Reflect».

## 4. Границы вывода

Подтверждено статически:
- Type ID 11 lookup на source-owned action component и HP update source combatant;
- amount \`-resultDelta * multiplier\`, conversion и HP clamp;
- Type ID 12 scaled reflected delta, recursive call, остаточный damage path и suppression обычной Critical A registration;
- отдельный source-side call path Attack Type ID 13.

Не установлено:
- runtime activation/counter values и replenishment для Type IDs 11/12;
- вызывает ли Type ID 11 HP restoration, когда основной receiver HP update позднее блокируется собственным gate;
- фактическая глубина и завершение reflection chain при реальных counter states;
- достижимость property ID 7 == 5 одновременно на обеих сторонах.

## Источники

- [Общая архитектура effects](../README.md).
- [Общая модель Support Behaviour](README.md).
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Attack Type ID 13 — secondary damage](../active/secondary-damage-application.md).
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.48, 14.51–14.53.