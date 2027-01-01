# Attack Behaviour Type ID 13 — дополнительное применение damage к owner/source

**Система:** Attack / Critical Hit Behaviour.  
**Образец:** оригинальный \`zanthp.exe\`, SHA-256 \`1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc\`.  
**Статус:** статическая логика и identity source/target подтверждены; соответствие конкретному Spell Effect ID и runtime-достижимость отдельных заклинаний не установлены.

## 1. Запись

Attack/Critical Hit Behaviour index \`0x27\` (decimal 39):
- Type ID \`[record+0x04] = 13\`;
- embedded string: \`Enemy take own damage\`;
- параметры записи приведены в [табличном inventory](../../exe-analysis/spell-behaviour-tables.md), §4.

Index \`0x27\` — индекс записи. Type ID 13 — отдельное поле внутри неё.

## 2. Source/target identity и повторное применение

Constructor \`0x00439FAE\` создаёт action component:
- \`component+0x00 = parent combatant\`;
- \`component+0x04 = selector/index\`;
- \`component+0x0C = parent+0x98\`;
- \`component+0x10 = [parent+0x08]+0xCEC\` (target array pointer).

В \`0x0043A4B6\`:
- \`EBX = this/component\`;
- \`EDI = [EBX+0x00]\` — parent/source combatant;
- выбранный target \`ESI\` читается из target array по selector \`[EBX+0x04]\`.

Type ID 13 dispatcher \`0x0042F222\` устанавливает \`[target+0x301] = 1\`; restore branch \`0x0042E787\` очищает этот byte. После первого вызова \`0x0042E384\` для target caller \`0x0043A4B6\` проверяет именно \`[ESI+0x301]\`. Если flag установлен, он вызывает \`0x0042E384\` второй раз с тем же result structure и time argument, но с \`ECX=[EBX]\` — parent/source combatant.

Следовательно, Type ID 13, будучи активным на target, включает дополнительное применение того же исходного signed damage result к source combatant. Второй HP update может иметь собственные gates/multipliers source, поэтому равенство фактически применённого HP delta у target и source не доказано.

## 3. Не смешивать с Support Reflect

Support index 47 / Type ID 12 — отдельная запись другой таблицы:
- Support Type ID 12 масштабирует signed delta (parameter 0.5) и рекурсивно применяет его внутри \`0x0042E384\`;
- Attack Type ID 13 запускает отдельный второй вызов на source с исходным result structure через target flag \`+0x301\`.

Эти механизмы могут взаимодействовать: внутри source-side вызова, инициированного Attack Type ID 13, может снова сработать Support Type ID 12. Сам Type ID 13 не создаёт рекурсию Type ID 12 и не использует его multiplier/counter.

## 4. Связь с Soul Thief

Spell Effect variable \`0x27\` и Attack Behaviour index \`0x27\` — разные пространства идентификаторов. Совпадение числового значения не доказывает, что Soul Thief выбирает Attack index 39 / Type ID 13 или что этот путь является причиной наблюдаемого self-damage.

Для подтверждения связи необходимы конкретная FBS03 Spell row, значение Spell column 13 и runtime mapping до выбранного Attack/Support record. До этого соответствие Soul Thief и Type ID 13 остаётся гипотезой.

## 5. Источники

- [Общая архитектура effects](../README.md).
- [Таблицы Behaviour](../../exe-analysis/spell-behaviour-tables.md), §4.
- [Support hit response](../passive/hit-response.md).
- [Журнал Critical A / shared dispatcher](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.48, 14.51.