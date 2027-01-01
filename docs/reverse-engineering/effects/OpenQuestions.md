# Effects — открытые вопросы

Этот документ содержит только незакрытые вопросы по Active / Passive Effects. Он не заменяет центральный [knowledge register](../knowledge-register.md): статусы формализованных исследовательских задач и запрет повторного анализа без нового основания ведутся там. Перечень ниже — навигация по открытым вопросам, а не самостоятельный реестр Task ID. Подробные промежуточные результаты и callsite analysis находятся в [журнале](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md).

## Общая инфраструктура

- [ ] Проследить создание, инициализацию, владельца и lifecycle associated counter object, который проверяет `0x0043A82B`; установить, кто задаёт и пополняет `counter+0x1C`.
- [ ] Установить источник и семантику property ID 7, включая назначение значений 0–5 и условие обхода decrement при ID 7 == 5.
- [ ] Разобрать все 21 callsite `0x0043A82B` по вызываемому Support Type ID, fallback и context object; отделить lookup-и, где counter реально влияет на результат.
- [ ] Установить clock source/frequency и единицы времени для queue due-time, active expiry и timer Type ID 10. Не считать значения 250/5000 миллисекундами без подтверждения clock producer.
- [ ] Проверить runtime-сочетания независимых gates `+0x303`, `+0x304`, `+0x314` и result-local gates в контролируемых сценариях.

## Active Effects

### Остальные dispatcher handlers

- [ ] Установить игровые значения Attack Type IDs 2–8, 10–12 и 14–16, где пока подтверждено только code-level действие.
- [ ] Для Type IDs 4, 5, 6 и 15 найти отдельные termination/cleanup paths, поскольку отдельной restore-ветви в `0x0042E701` не обнаружено.
- [ ] Установить, какие поля/ресурсы затрагивают Type IDs 2–5 и 11, и как их изменения связаны с игровыми характеристиками.
- [ ] Проследить runtime reachability Type ID 15 entity search и Type ID 16 resource/interface snapshot.

### Critical A 0x01–0x05

- [ ] Установить точную категорию property ID `0x0D` и условия установки local `BL` в `0x004497C5`.
- [ ] Проверить runtime-достижимость индексов `0x01–0x04` в целевых критических сценариях; отдельно не включать `0x05` в целевой диапазон без решения пользователя/доказательств.
- [ ] Установить, почему отдельные игровые сценарии могут не регистрировать временный multiplier: receiver state, Support Type ID 10/12 gates, `+0x303` и `+0x304`.
- [ ] Проверить stacking/replacement поведения Type ID 1 и влияние повторного наложения.
- [ ] Установить фактическую длительность эффекта и роль `record+0x24` для этих записей.

### Attack Type ID 13 / Soul Thief

- [ ] Проследить конкретную FBS03 Spell row и путь Spell Effect variable `0x27` до runtime Behavior index и Type ID. Числовое совпадение `0x27` не считать mapping.
- [ ] Установить, почему дополнительное применение damage затрагивает caster/source в наблюдаемом сценарии, и отделить его от обычного HP delta.
- [ ] Проверить, на каком объекте регистрируется debuff и какой receiver получает повторный damage delta.
- [ ] Не считать self-damage у caster доказательством того, что debuff ошибочно наложен на caster; эти вопросы требуют раздельной проверки.

## Passive Effects

### Damage и critical modifiers

- [ ] Получить raw `fb0x03.fbs` с SHA-256 для используемых ресурсных наборов и связать реальные Spell rows с Behavior indices.
- [ ] Провести runtime boundary tests для Type ID 5 и integer conversion `0x00535370`; статическая арифметика уже подтверждена.
- [ ] Уточнить семантику Support Type ID 6 в критическом chance calculation и проверить, как именно значение влияет на вероятность.
- [ ] Проверить пользовательскую интерпретацию Type ID 8 / Support P `0x0F–0x13` как снижения получаемого критического урона: embedded strings в EXE повторяют offensive wording и crosswalk расходится с документацией.
- [ ] Проверить фактическую активацию Support Type ID 10 с учётом counter gate и его влияние на Critical A registration.

### Hit response: Type IDs 11–12

- [ ] Установить, какой объект фактически получает HP update в Type ID 11 path и при каких условиях owner/source side получает лечение.
- [ ] Проверить counter depletion/replenishment и runtime-срабатывание Type ID 11/12.
- [ ] Проверить рекурсивное сочетание Support Reflect Type ID 12 с Attack Type ID 13 и возможность повторных/цепных вызовов без предположений о runtime-поведении.

### State transitions и Support gates

- [ ] Установить смысл Support component `+0x78` и helper `0x0042B11C` для Support Type ID 13; отделить фактическое действие от embedded string. Runtime lookup path уже описан в `passive/movement-jump-support.md`.
- [ ] Установить runtime reachability Active dispatcher Type IDs 17–21 и соответствие masks 1–5 игровым состояниям.
- [ ] Установить игровые названия и условия состояний 1–5, задаваемых Active dispatcher Type IDs 17–21.
- [ ] Проверить, какие Support Type IDs 14–19 действительно работают как immunity gates, учитывая fallback 1.0 и совпадающий parameter 1.0 у записей.
- [ ] Проследить корректность cleanup/restore при смене состояний и повторной активации.

## Данные и пользовательский crosswalk

- [ ] После получения raw FBS03 сверить номера, описания и параметры с пользовательской картой `spell_behavior_index_map.xlsx`.
- [ ] Сохранить известные расхождения Critical A `0x09`, Support P `0x0F–0x13` и Support P `0x1E–0x22`; не исправлять их по одному только embedded string.
- [ ] Для игровых заметок «не работает» оформить отдельные воспроизводимые сценарии с SHA EXE/FBS, составом сторон и измеряемым результатом.

## Правило завершения

Вопрос закрывается только в пределах фактически полученного доказательства. Статическая реконструкция handler-а не закрывает runtime reachability; наличие записи не закрывает вопрос counter activation; совпадение номера не закрывает mapping между Spell Effect, Behavior index и Type ID.
