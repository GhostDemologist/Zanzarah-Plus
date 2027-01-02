# Effects — общая архитектура исследования

**Область:** исследование Active / Passive Effects оригинальной Zanzarah и их связи с расчётом урона, hit-result processing и временными состояниями.

**Основной образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.

**Статус:** исследовательская документация. Наличие обработчика в оригинальном EXE не означает, что каждый эффект runtime-достижим или корректно работает в любом игровом контексте. Документы не описывают реализованные изменения Launcher/DLL.

## 1. Разделение систем

В EXE обнаружены две самостоятельные runtime-таблицы:

| Рабочая группа | Runtime-система | Getter | Записей | Индексы |
|---|---|---:|---:|---:|
| Active Effects | Attack / Critical Hit Behaviour | `0x004946C4` | 43 | `0x00–0x2A` |
| Passive Effects | Support Behaviour | `0x004946F7` | 55 | `0x00–0x36` |

Названия Active Effects и Passive Effects используются здесь как удобная проектная группировка Critical A и Support P. Они не заменяют реальные имена таблиц в EXE и не доказывают, что каждая запись активируется только критическим ударом или является постоянно действующей пассивной способностью.

**Критически важно различать три пространства идентификаторов:**

1. **Behavior index** — индекс записи, выбирающий запись из одной из runtime-таблиц.
2. **Behavior Type ID** — DWORD `[record+0x04]`, определяющий ветвь обработки выбранной записи.
3. **Номер/название эффекта в пользовательской таблице или FBS03** — внешний идентификатор, который нельзя автоматически приравнивать к index или Type ID.

Индекс выбирает запись; Type ID задаёт её обработчик; поля записи содержат параметры. Совпадение чисел или похожие embedded strings не доказывают тождество эффектов.

## 1.1. Роль FBS03 в исследовании ошибок механики

FBS03 описывает параметры заклинания и задаёт `Behaviour` index, по которому соответствующий EXE getter получает запись одной из runtime-таблиц. Это необходимо для установления входа в обработчик, но само по себе не объясняет, почему эффект не срабатывает или работает неверно. После подтверждения цепочки `Spell row → Type → column 13 → getter → Behaviour record` основное исследование причины бага должно идти по EXE: caller, dispatcher/handler, gates, counters, state/queue lifecycle и фактический consumer. Агрегированная статистика FBS03 не заменяет эту трассировку и не должна становиться отдельной целью, если не требуется восстановить конкретное назначение заклинания.

## 2. Общий layout и создание таблиц

Обе таблицы используют записи размером `0x2C`. В конструкторе непосредственно наблюдаются:

| Смещение | Наблюдаемое содержимое |
|---:|---|
| `+0x00` | vtable pointer |
| `+0x04` | Type ID |
| `+0x08` | строковый объект/описание |
| `+0x18` | DWORD constructor argument |
| `+0x1C` | float constructor argument |
| `+0x20` | DWORD/float constructor argument |
| `+0x24` | DWORD/float constructor argument |
| `+0x28` | DWORD constructor argument |

Семантика параметров зависит от конкретного Type ID; не следует назначать универсальные имена всем полям только по одному примеру.

Runtime table bases:
- Attack / Critical Hit: `0x005FEA50`, stride `0x2C`, 43 записи.
- Support: `0x005FF1B8`, stride `0x2C`, 55 записей.

Таблицы находятся в virtual tail секции `.data` за пределами file-backed RawSize и создаются при инициализации. Поэтому адрес runtime-записи не означает наличие соответствующего непрерывного массива байтов в EXE-файле.

Полная инвентаризация constructor arguments и embedded strings находится в [spell-behaviour-tables.md](../exe-analysis/spell-behaviour-tables.md). Здесь она намеренно не дублируется.

## 3. Общий hit-result / status-queue path

Для исследованного прямого попадания подтверждена следующая цепочка:

```text
0x0043A4B6 — выбор receiver
    ↓
0x004497C5 — расчёт hit result
    ↓
result structure
    ├─ +0x00: signed HP delta
    ├─ +0x08: Attack/Critical Hit Behaviour record pointer, если получен
    ├─ +0x0C: дополнительное значение
    ├─ +0x10: gate value
    └─ +0x11: byte flag
    ↓
0x0042E263 — промежуточная обработка результата
    ↓
0x0042E384 — применение результата к receiver
    ↓
0x0042EE23 — producer status-queue entry (при прохождении условий)
    ↓
object+0x29C — status queue
    ↓
0x0042EE65 — consumer / dispatch по Behavior Type ID
    ↓
0x0042E62E / 0x0042E701 — expiry / restore paths
```

Это реконструкция конкретного прямого hit path, а не доказательство, что все эффекты заклинаний или все Behavior records используют его.

### Независимые условия

В исследованном пути необходимо различать:

- `receiver+0x314 == 5` — условие, связанное с регистрацией/обработкой состояния;
- `receiver+0x303 != 0` — gate прямого HP update в `0x0042E384`;
- `receiver+0x304 != 0` — gate dispatch status queue в update path `0x0042DC18`;
- Support Type ID 10 и 12 могут влиять на регистрацию через отдельные локальные условия.

Нельзя сводить их к одному «эффект включён/выключен» флагу. Отсутствие временного эффекта не обязательно означает отсутствие HP damage.

### Queue lifecycle

`0x0042EE23` — общий producer status-list entry, а не уникальный регистратор Critical A. Установлены как минимум два прямых producer paths: из hit-result consumer `0x0042E384` и из отдельного Behavior-record path (call site `0x004BE84F`).

Entry имеет размер `0x18`; record pointer хранится в `entry+0x08`, due-time — в `entry+0x10`. `0x0042EE65` ожидает наступления due-time, затем dispatch-ит record по Type ID. Общий выход удаляет обработанную запись из списка. Queue due-time и expiry активного эффекта — разные стадии и поля времени.

## 4. HP update: важная граница

В прямом hit handler signed HP delta умножается на `receiver+0x31C`, после чего передаётся в `0x00439643`. Некоторые эффекты временно меняют `+0x31C`, но другие пути изменения HP вызывают `0x00439643` напрямую.

Поэтому `+0x31C` нельзя считать универсальным множителем всех HP changes. Для каждого конкретного эффекта нужно установить фактический caller и путь изменения HP.

## 5. Навигация по группам

### [Active Effects](active/README.md)

- [Critical A 0x01–0x05 — временное увеличение получаемого урона](active/critical-a-damage-amplification.md).
- [Прочие dispatcher handlers, Type IDs 2–8, 10–12 и 14–16](active/other-dispatcher-handlers.md).
- [Attack Type ID 9 — gate в movement/jump update path](active/movement-gate.md).
- [Attack Type ID 13 — дополнительное применение damage к owner/source](active/secondary-damage-application.md).
- [State transitions, Active Type IDs 17–21](active/state-transitions.md).

### [Passive Effects](passive/README.md)

- [Damage modifiers в расчёте заклинания](passive/spell-damage-modifiers.md).
- [Critical-hit modifiers и запрет критического эффекта](passive/critical-hit-modifiers.md).
- [Hit response: transfer-to-heal и Reflect](passive/hit-response.md).
- [Support Type ID 13 — movement/jump resource branch](passive/movement-jump-support.md).
- [Support lookups для Active state transitions, Type IDs 14–19 (Type ID 19 — effective gate)](passive/state-transition-gates.md).

Каталог намеренно не перечисляет все 43/55 записей по отдельности. Документы создаются только для групп, по которым уже есть конкретные сведения о структуре, lookup или обработке.

## 6. Открытые вопросы

- [OpenQuestions.md](OpenQuestions.md) — незакрытые вопросы по общей инфраструктуре, Active Effects, Passive Effects и пользовательскому crosswalk. Статусы задач при этом остаются в центральном knowledge register.

## 7. Источники и границы доказательств

- [Attack/Critical Hit и Support tables: layout, constructors, значения и строки](../exe-analysis/spell-behaviour-tables.md).
- [Формула расчёта урона заклинания](../exe-analysis/spell-damage-formula.md) — арифметика SpellF и её входные параметры.
- [Журнал Critical A и общей status-queue инфраструктуры](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md) — подробная хронология дизассемблирования, исправления интерпретаций, callsite counts и открытые вопросы.
- [Реестр знаний](../knowledge-register.md) — актуальные статусы выводов и задач.
- [effects-reference.md](../game-mechanics/effects-reference.md) — происхождение пользовательского crosswalk и зафиксированные расхождения.

Данные `zzio` и `zzdocs` являются внешними референсами, а не доказательством идентичного поведения оригинального EXE. Любое утверждение из них должно иметь отдельную маркировку источника.
