# Support Behaviour — critical-hit modifiers и запрет критического эффекта

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Статус:** lookup paths и параметры таблицы подтверждены статически; точная игровая семантика отдельных контекстов и runtime counter availability требуют дополнительных проверок.

## 1. Type ID 6 — critical probability path

В основном damage calculation `0x004497C5` Support Type ID 6 запрашивается с fallback 1.0 и участвует в проверке critical branch. Support P indices 25–29 имеют Type ID 6 и параметрический ряд 1.2–2.0. Детали самой проверки и контекстов описаны в [spell-damage-formula.md](../../exe-analysis/spell-damage-formula.md), §8.

Нельзя автоматически трактовать множитель как прибавку процентных пунктов к шансу: машинный код использует значение в critical check, но точная пользовательская формула вероятности должна описываться отдельно от самого lookup.

## 2. Type ID 7 — critical damage multiplier

Если critical branch срабатывает, основной damage formula получает Support Type ID 7 и перемножает его с отдельным Type ID 8 value для формирования CritF.

Support P indices 10–14 имеют Type ID 7 и float 1.2, 1.4, 1.6, 1.8, 2.0. Эти значения относятся к critical-hit damage path, а не к Attack/Critical Hit Behaviour table.

## 3. Type ID 8 — отдельный critical-related factor

Support P indices 15–19 имеют Type ID 8 и параметрический ряд 0.8, 0.6, 0.4, 0.2, 0.0. В пользовательском crosswalk эти записи описаны как снижение урона при получении критического удара. В оригинальном EXE подтверждены Type ID и значения таблицы, а также использование Type ID 8 в произведении CritF; точное сопоставление всех индексов конкретным игровым эффектам зависит от корректности crosswalk.

Важно: embedded strings у P indices 10–19 повторяют описание увеличения критического урона, но Type IDs и numeric parameters у двух рядов различаются. Пользовательская интерпретация ряда Type ID 8 как defensive critical modifier правдоподобна, но должна сохранять статус crosswalk/интерпретации, пока не подтверждена raw FBS03 и игровым тестом.

## 4. Type ID 10 — Critical hits have no effect

Support index 45 / Type ID 10 имеет `record+0x1C = 0` и embedded string `Critical hits have no effect`.

В `0x0042E384` Type ID 10 lookup использует fallback 1.0. Регистрационная ветвь блокируется, когда helper `0x0043A82B` возвращает parameter 0. Если record отсутствует или counter gate не пройден (property ID 7 не равен 5, counter равен 0), helper возвращает fallback 1.0 и ветвь продолжается.

Поэтому присутствие Support record само по себе не гарантирует запрет критического эффекта. Результат зависит от associated counter gate.

## 5. Не смешивать две таблицы

- Attack/Critical Hit Behaviour indices 1–5 — отдельные временные эффекты с Type ID 1, которые меняют multiplier `receiver+0x31C`.
- Support P indices 10–14 — Support Type ID 7, используемый в критическом damage formula.
- Support P indices 15–19 — Support Type ID 8, отдельный critical-related factor.
- Support P index 45 — Support Type ID 10, gate в post-hit registration path.

Одинаковые или похожие названия не делают их одним эффектом.

## 6. Источники

- [Общая формула и critical branch](../../exe-analysis/spell-damage-formula.md), §8.
- [Support table](../../exe-analysis/spell-behaviour-tables.md), §5.
- [Общая архитектура effects](../README.md).
- [Журнал](../../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.32, 14.34.
