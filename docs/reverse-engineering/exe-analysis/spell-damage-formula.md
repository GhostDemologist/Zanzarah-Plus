# Original EXE: восстановление формулы урона заклинаний

> **Тип результата:** статический анализ оригинального боевого кода.  
> **Образец:** zanthp.exe  
> **SHA-256:** 1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc  
> **Дата:** 2026-12-29.  
> **Связанные отчёты:** [Spell.Mana / Spell.Damage mapping](spell-data-mapping.md), [внешняя формула zzdocs](../../../references/spell-damage.md).

## 1. Вывод

В оригинальном EXE найдена функция боевого расчёта по VA 0x004497C5. Она вызывается из боевого кода по VA 0x0043A505; результат проходит в последующую обработку урона.

Арифметическая структура функции совпадает с формулой zzdocs:

```
LevelF = Level / 60

SpellF = CritF
       * SupportAttackF
       * SupportDefenseF
       * ClassF
       * ChargeF
       * -1

FinalF = SpellF * LevelF * 0.95 + SpellF * 0.05

Damage = FinalF * BaseDmg
```

**Статус:** структура формулы и её коэффициенты подтверждены машинным кодом оригинала. Также подтверждено anti-piracy ветвление с множителями ×10/×0.1. По уточнению пользователя, ×10 относится к урону врагов, ×0.1 — к урону фей игрока; это пользовательское сопоставление ветвей, а не самостоятельный вывод из значения поля. Открыты источник global flag, структурная семантика `[object+0x2DC]` и точные назначения внутренних modifier IDs.

## 2. Функция и путь вызова

### Основная функция

- VA: 0x004497C5
- RVA / File Offset: 0x000497C5
- Назначение: вычисляет значение урона на основе Spell/Fairy data и боевых модификаторов.

### Вызов из боевого обработчика

В функции, начинающейся по VA 0x0043A4B6, после получения боевого контекста и участников выполняется вызов:
- VA инструкции: 0x0043A505;
- target: 0x004497C5.

После него следует вызов VA 0x0042E263 с участником и выходным объектом/структурой, связанной с результатом. Это помещает 0x4497C5 в боевой путь, а не только в UI-представление или отладочный код.

## 3. BaseDmg

Функция 0x4497C5 получает BaseDmg вызовом 0x0044B4D6. Это преобразование FBS Spell.Damage index 0–4 в значения 50, 65, 70, 95, 110, подробно разобрано в [spell-data-mapping.md](spell-data-mapping.md).

BaseDmg сохраняется в локальном float [EBP-0x14]. После вычисления FinalF код умножает результат на этот локальный BaseDmg (участок VA 0x004499E5–0x004499EB).

## 4. LevelF

Функция VA 0x00439A33 выполняет:

- читает DWORD [ECX+0x3C];
- преобразует его в float через FILD;
- умножает на float по VA 0x005A6408;
- возвращает float.

Константа:
- VA 0x005A6408;
- RVA / FO 0x001A6408;
- float = 0.0166666675 (приблизительно 1/60).

В основной функции результат 0x439A33 сохраняется в [EBP-0x10] и используется в формуле FinalF.

Это подтверждает множитель Level/60 из zzdocs. Поле +0x3C в контексте вызова выступает уровневым значением; точное описание общей структуры объекта должно оставаться привязанным к соответствующему типу объекта, а не переноситься на все структуры с таким же смещением.

## 5. ChargeF

Функция VA 0x0043A199 вычисляет отношение:

```
ratio = object[+0x1C] * 100.0 / object[+0x40]
```

В 0x4497C5 результат:
1. сравнивается с 100.0;
2. если он не меньше 100, вместо него используется 100;
3. затем значение умножается на 0.01;
4. результат сохраняется в [EBP-0x4].

Следовательно, фактор в формуле имеет вид нормализованного отношения, ограниченного сверху 1.0:

```
ChargeF = min(object[+0x1C] * 100 / object[+0x40], 100) / 100
```

Это соответствует ChargeF 0–1 в zzdocs. Точные семантические имена полей +0x1C/+0x40 и нижняя граница отношения требуют отдельного анализа; код явно показывает верхнее ограничение 100 и нормализацию через 0.01.

## 6. ClassF и матрица эффективности

### Lookup function

Функция VA 0x00449B0E вычисляет индекс:

```
index = arg1 * 14 + arg2
return floatTable[index]
```

Таблица находится по VA 0x005A654C:
- RVA / FO: 0x001A654C;
- размер: 14 × 14 float;
- значения: 1.0, 3.0 и приблизительно 0.3333.

В месте вызова:
- arg1 поступает из Spell column 3 (PriceA);
- arg2 поступает из Fairy column 2 (Class0).

Следовательно:

```
ClassF = ClassMatrix[Spell.PriceA][Fairy.Class0]
```

Это соответствует внешнему описанию классовой эффективности: нейтрально 1, эффективно 3, неэффективно 1/3.

### Матрица оригинального EXE

Порядок строк/столбцов — numeric class ID 0–13. Значения 0.3333 отображены округлённо; в бинарнике это float 0.33329999446868896 (0x3EAAA64C).

| Spell.PriceA \ Fairy.Class0 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 | 1 | 1 | 1 | 3 | 1 | 0.3333 | 0.3333 | 0.3333 | 3 | 0.3333 | 1 |
| 2 | 1 | 1 | 1 | 3 | 1 | 0.3333 | 3 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | 3 | 3 | 1 |
| 3 | 1 | 1 | 0.3333 | 1 | 1 | 0.3333 | 1 | 1 | 0.3333 | 3 | 3 | 0.3333 | 3 | 1 |
| 4 | 1 | 1 | 1 | 1 | 1 | 1 | 0.3333 | 3 | 1 | 3 | 3 | 3 | 0.3333 | 1 |
| 5 | 1 | 1 | 1 | 3 | 1 | 1 | 3 | 0.3333 | 0.3333 | 1 | 1 | 1 | 3 | 1 |
| 6 | 1 | 0.3333 | 0.3333 | 1 | 3 | 0.3333 | 1 | 3 | 3 | 1 | 0.3333 | 0.3333 | 0.3333 | 1 |
| 7 | 1 | 1 | 3 | 1 | 0.3333 | 3 | 0.3333 | 1 | 1 | 1 | 0.3333 | 1 | 1 | 1 |
| 8 | 1 | 3 | 3 | 3 | 1 | 3 | 0.3333 | 0.3333 | 1 | 0.3333 | 1 | 1 | 3 | 1 |
| 9 | 1 | 3 | 3 | 0.3333 | 0.3333 | 1 | 1 | 1 | 3 | 1 | 0.3333 | 3 | 0.3333 | 1 |
| 10 | 1 | 1 | 3 | 0.3333 | 0.3333 | 1 | 3 | 3 | 1 | 3 | 1 | 1 | 1 | 1 |
| 11 | 1 | 0.3333 | 0.3333 | 3 | 0.3333 | 1 | 3 | 1 | 1 | 0.3333 | 1 | 1 | 1 | 1 |
| 12 | 1 | 3 | 0.3333 | 0.3333 | 3 | 0.3333 | 3 | 1 | 0.3333 | 3 | 1 | 1 | 1 | 1 |
| 13 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

Сопоставление ID с названиями классов см. в [fbs-schema.md](../../../references/fbs-schema.md). Строки/столбцы 0 и 13 дают нейтральный множитель 1 во всех сочетаниях.

## 7. SupportAttackF и SupportDefenseF: два Behavior Type lookup

В основной функции дважды вызывается helper VA 0x0043A82B. Его путь важен для интерпретации поля FBS Spell.Behavior:
- helper вызывает 0x004946F7;
- 0x4946F7 читает column 13 (Behavior), проверяет индекс на диапазон 0–54 и получает запись из runtime table base 0x005FF1B8;
- запись содержит type ID по смещению +0x04 и float value по смещению +0x1C;
- helper сравнивает type ID с переданным аргументом и возвращает value при совпадении, иначе default float.

Это показывает, что аргументы 5, 1, 6, 7 и 8 в вызовах 0x43A82B — **Behavior Type IDs**, а не индексы ячеек или индексы строк таблицы. Column 13 задаёт индекс записи Support Behavior, а Type внутри записи — отдельное поле.

В формуле два значения перемножаются:
- lookup с Behavior Type ID 5 и default 1.0;
- lookup с Behavior Type ID 1 и default 1.0.

Их произведение сохраняется в [EBP+0x0C] и используется как общий support multiplier.

**Интерпретация:** два отдельных Behavior Type lookup и их произведение соответствуют SupportAttackF × SupportDefenseF из zzdocs. По контексту вызова один lookup относится к источнику атаки, второй — к другой стороне взаимодействия. Однако окончательное назначение Type ID 5 как SupportAttackF и Type ID 1 как SupportDefenseF (или наоборот) ещё требует проследить контексты обоих участников.

## 8. CritF и critical branch

В основной функции локальный множитель [EBP-0x0C] инициализируется значением 1.0.

Далее:
- вызывается Support Behavior lookup с Type ID 6 и default 1.0;
- результат участвует в проверке критического срабатывания вместе с полем по смещению +0xC8 и циклической таблицей значений;
- если critical branch не срабатывает, CritF остаётся 1.0;
- если branch срабатывает, выполняются дополнительные Support Behavior lookup с Type ID 7 и Type ID 8, оба с default 1.0; результат ID 8 умножается на ID 7 и записывается в CritF.

Таким образом, машинный код подтверждает отдельный critical chance path и отдельный множитель, применяемый только при критическом срабатывании. Это согласуется с переменной CritF в zzdocs. Точные семантические названия Support Behavior Type IDs 6/7/8 и смысл поля +0xC8 требуют дополнительного сопоставления с таблицей Support Behavior и состояниями боевой системы.

## 9. Сборка SpellF и FinalF

В функции VA 0x004497C5 значения собраны в следующих локальных переменных:

| Локальная переменная | Фактор |
|---|---|
| [EBP-0x0C] | CritF; default 1.0, при critical branch — product Type ID7 × Type ID8 |
| [EBP+0x0C] | support multiplier: Behavior Type ID5 × Type ID1 |
| [EBP+0x08] | ClassF из 14×14 matrix |
| [EBP-0x04] | ChargeF, нормализованный ratio |
| [EBP-0x10] | LevelF, level-like field × 1/60 |
| [EBP-0x14] | BaseDmg, полученный из Spell.Damage |

В VA 0x00449986–0x004499A9 код выполняет последовательность FPU-операций, эквивалентную:

```
SpellF = -CritF * SupportAttackF * SupportDefenseF * ClassF * ChargeF
FinalF = SpellF * 0.95 * LevelF + SpellF * 0.05
```

Ключевые константы:
- VA 0x005A5768 = -1.0;
- VA 0x005A60F4 = 0.05;
- complement 0.95 получается вычитанием 0.05 от исходного множителя;
- VA 0x005A6408 = 1/60;
- VA 0x005A58E8 = 0.01;
- VA 0x005A5954 = 100.0.

Затем FinalF умножается на BaseDmg из [EBP-0x14] (VA 0x004499E5–0x004499EB). Значение преобразуется в целое через helper VA 0x00535370 и передаётся в дальнейшую процедуру применения HP/damage.

## 10. Anti-pirate scaling

После вычисления и преобразования базового результата функция содержит дополнительную условную коррекцию (VA 0x00449A65–0x00449AA2):

```asm
00449A65: cmp dword ptr [0x005EF41C], 1
00449A6C: jne skip_scaling
00449A6E: mov eax, [esi+0x08]
00449A71: cmp dword ptr [eax+0x2DC], 2
00449A78: jne scale_by_0_1
00449A7A: fild dword ptr [ebx]
00449A7C: fmul dword ptr [0x005A5514] ; 10.0
00449A82: call 0x00535370
00449A87: mov [ebx], eax
00449A89: ...
00449A95: fild dword ptr [ebx]
00449A97: fmul dword ptr [0x005A5968] ; 0.1
00449A9D: call 0x00535370
00449AA2: mov [ebx], eax
```

Константы:
- VA 0x005A5514, RVA/FO 0x001A5514 = float 10.0;
- VA 0x005A5968, RVA/FO 0x001A5968 = float 0.1.

Наблюдаемая логика:
1. Если глобальное значение по VA 0x005EF41C не равно 1, дополнительное масштабирование пропускается.
2. Если оно равно 1 и поле [object+0x2DC] равно 2, целочисленный результат умножается на 10.
3. Если оно равно 1 и поле [object+0x2DC] не равно 2, результат умножается на 0.1.
4. После умножения значение снова проходит через helper 0x00535370 и записывается обратно.

Это подтверждает наличие условной пары множителей ×10 и ×0.1, описанной zzdocs как anti-pirate mechanism. По уточнению пользователя, ветвь ×10 относится к урону врагов, а ветвь ×0.1 — к урону фей игрока. Сам машинный код подтверждает только условие `[object+0x2DC] == 2` и выбор множителя; семантика поля и источник global flag 0x005EF41C ещё не восстановлены. VA 0x005EF41C находится вне file-backed PE sections в образе; File Offset для него не назначается.

Важно: масштабирование применяется после основного расчёта и первичного float→integer conversion. Это может влиять на округление по сравнению с простым умножением итогового float до конвертации.

## 11. Что подтверждено и что остаётся открытым

### Подтверждено машинным кодом оригинала

- FBS Spell.Behavior column 13 используется для получения Behavior record.
- Support Behavior имеет 55 записей (индексы 0–54), Critical hit Behavior — 43 записи (индексы 0–42); код проверяет соответствующие границы 55 и 43.
- Helper 0x0043A82B извлекает Support Behavior record и сравнивает его Type ID с запрошенным значением.
- BaseDmg mapping 0–4 → 50/65/70/95/110.
- Level-like field умножается на 1/60.
- Charge-like ratio нормализуется через 100 и 0.01, с верхним ограничением 100%.
- ClassF выбирается из 14×14 float matrix по Spell.PriceA и Fairy.Class0.
- В формуле перемножаются два Support Behavior values (Type IDs 5 и 1), default 1.0.
- Есть отдельный critical chance branch; при его срабатывании два Support Behavior values (Type IDs 7 и 8) перемножаются как CritF, а Type ID 6 участвует в critical chance path.
- При global flag 0x005EF41C == 1 результат масштабируется на ×10 или ×0.1 в зависимости от [object+0x2DC] == 2.
- SpellF умножается на -1.
- FinalF использует коэффициенты 0.95 и 0.05.
- FinalF умножается на BaseDmg и поступает в боевой путь.

### Требует дальнейшего исследования

1. Какой из Support Behavior Type IDs 5 и 1 соответствует SupportAttackF, а какой SupportDefenseF.
2. Точная семантика Support Behavior Type IDs 6, 7 и 8 и поля +0xC8.
3. Как именно создаются и изменяются Behavior records для поддержки и критических эффектов.
4. Нижнее ограничение charge ratio и точная семантика полей +0x1C/+0x40.
5. Источник и условия установки global flag 0x005EF41C, а также структурная семантика поля [object+0x2DC]. Сопоставление ×10 с уроном врагов и ×0.1 с уроном фей игрока зафиксировано по уточнению пользователя; требуется независимо выяснить, как поле кодирует это различие.
6. Support Behaviour Type ID 11 — отдельный conditional damage-to-HP transfer path, а не бонус основного урона; его статическая роль уточнена в §17.4 и [Passive Effects — hit response](../effects/passive/hit-response.md). Runtime counter availability и точная идентичность получателя HP update остаются открытыми.
7. Режим конверсии `0x00535370` статически установлен в §18 (truncate toward zero). Открыты runtime boundary tests для конкретных комбинаций damage factors и измерение результата в игре.

## 12. Сопоставление с zzdocs

Формула zzdocs по структуре совпадает с машинным кодом оригинального EXE. Следовательно, её можно перевести из статуса внешней гипотезы в **подтверждённую формулу оригинала** с оговорками по именам отдельных modifier IDs и anti-pirate механизму.

Источник zzdocs: https://helco.github.io/zzdocs/internal/Spell%20Damage/  
Связанный код zzio: zzio/db/SpellRow.cs, zzio/db/FairyRow.cs.  
zzio предоставляет данные и выбор заклинаний, но в просмотренном срезе не содержит этого боевого расчёта; формула подтверждена именно оригинальным EXE.


## 13. Историческая гипотеза Type ID 11 — superseded

Раздел сохранён как отметка исследовательской хронологии, но его первоначальная интерпретация больше не является актуальной.

Первоначально Type ID 11 рассматривался как возможный дополнительный damage modifier, поскольку его parameter умножал уже рассчитанный integer damage result. Последующая проверка caller, target context и Support counter gate уточнила механизм:

- Support index 46 / Type ID 11 имеет parameter 1.0;
- отрицание signed damage delta умножается на этот parameter;
- результат передаётся в `0x0042F6CA` для owner/source object;
- при прохождении object gate HP-like component обновляется через `0x00439643`;
- успешный lookup зависит от `0x0043A82B` counter/property gate.

Для обычного отрицательного damage delta это соответствует conditional damage-to-HP transfer (healing owner/source side), а не увеличению основного урона активного заклинания.

**Актуальное описание:** [Passive Effects — hit response](../effects/passive/hit-response.md).  
**Подробная коррекция и подтверждения:** §17.4 ниже и [журнал](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md), §§14.31–14.34.

## 14. Разделение двух Support Behaviour lookup и связь с активным заклинанием

> **Статус раздела:** первоначальные mapping-гипотезы из этого этапа частично разрешены последующим анализом §17.2 и §17.4. Текущие подтверждённые значения и mapping следует брать из §17; здесь сохранена трассировка caller contexts.

**Этап исследования:** 2027-01-01. **Образец:** оригинальный `zanthp.exe` и SHA-256 из заголовка.

В основном расчёте `0x004497C5` два Support Behavior lookup выполняются из разных контекстов:
- Type ID 5: вызов `0x0043A82B` по VA `0x00449875–0x00449879`; перед вызовом в ECX загружается аргумент функции `[EBP+0x0C]`.
- Type ID 1: вызов `0x0043A82B` по VA `0x0044988A–0x0044988C`; перед вызовом в ECX загружается `[EBP-0x08]`, ранее полученный как `[arg3+0x280]` по VA `0x004497DB`.

Caller `0x0043A4B6` передаёт в `0x004497C5`: arg1 = `[caller+0x04]`; arg2 = caller context pointer; arg3 = объект из массива `[manager+0x10][arg1]`; arg4 = адрес результата `[caller+0x44]`; ECX = `[caller+0x0C]`.

Таким образом, Type ID 5 и Type ID 1 извлекаются не из одного и того же указателя: Type 5 lookup использует caller context, а Type 1 lookup — объект, полученный через arg3+0x280. Это сужает задачу: для определения активного/поддерживающего источника нужно восстановить семантику caller context и объекта arg3, а не только названия множителей из внешней формулы.

### Сопоставление с пользовательской картой Support P

В доступной пользовательской книге `spell_behavior_index_map.xlsx` записи Support P `0x05–0x09` описаны как 20/40/60/80/100% дополнительного урона на каждый удар. Записи `0x0A–0x0E` отдельно описаны как 20/40/60/80/100% дополнительного урона при критическом ударе. Это полезный crosswalk, но не raw FBS03 и не доказывает, какой Type ID записан в каждой строке. Индексы `0x05–0x09` — Behavior indices; Type IDs 1 и 5 — поле внутри runtime Behavior record. Нельзя отождествлять index 5 с Type ID 5 только по совпадению числа.

**Рабочая гипотеза:** постоянный бонус урона на каждом ударе может проходить через один из двух Support Behavior lookup основного расчёта, вероятнее всего через ветвь Type ID 5, которую отчёт формулы предварительно связывает с SupportAttackF. Это не доказано: соответствие FBS03 indices `0x05–0x09` Type ID 5 и их float values требует raw resource или другого прямого evidence.

### Статус проверок после последующего анализа

Последующий разбор §17 разрешил часть вопросов, открытых на этом этапе:
- Support P indices `0x05–0x09` имеют Type ID 5 и значения 1.2–2.0; factor встроен в основной SpellF до integer conversion (§17.2).
- Support P indices `0x0A–0x0E` имеют Type ID 7 и образуют отдельную critical-hit-only группу (§17.3).
- Support P index 46 / Type ID 11 — conditional damage-to-HP transfer, а не кандидат на основной per-hit damage bonus (§17.4).
- Type ID 8 и пользовательская интерпретация Support P `0x0F–0x13` как defensive critical modifier остаются отдельным вопросом; см. [critical-hit-modifiers.md](../effects/passive/critical-hit-modifiers.md).

Остаются следующие проверки:
1. Установить полную семантику двух входных контекстов Type ID 5/1 через constructors, writers и call chain; особенно назначение Type ID 1 как второго множителя.
2. Получить raw FBS03 конкретной сборки, чтобы связать отдельные Spell rows с Behavior indices (не для восстановления самой runtime Support table).
3. Проверить runtime counter availability и точную идентичность объекта, получающего HP update в Type ID 11 path.
## 15. Уточнение источника Type ID 5: индекс активного заклинания

Повторно разобран caller `0x0043A4B6`, helper `0x00449766` и адресная арифметика внутри `0x0043A82B`.

### Подтверждённая цепочка

1. В caller `0x0043A4B6` поле `[caller+0x04]` передаётся как индекс в helper `0x00449766`, а `[caller+0x0C]` — как ECX/context manager.
2. `0x00449766` вычисляет адрес элемента `manager + index*0x18 + 0x10`, получает связанный объект и проверяет его состояние. Это подтверждает, что пара context+index в caller относится к выбранному элементу индексируемого manager.
3. При Type ID 5 helper `0x0043A82B` повторно использует тот же context: передаёт `[context+0x0C]` как manager и `[context+0x04]` как index в `0x00449AB9`.
4. `0x00449AB9` вычисляет адрес `manager + index*0x18 + 0x40`. Далее helper получает Behavior record и сравнивает его внутренний Type ID с 5.
5. Type ID 1, напротив, запрашивается из `[arg3+0x280]`, то есть из отдельного контекста объекта, переданного третьим аргументом.

**Подтверждённое уточнение:** Type ID 5 lookup привязан к тому же индексируемому context+index, который caller использует для текущего выбранного spell slot. Поэтому Type ID 5 — более сильный кандидат на модификатор активного заклинания, чем Type ID 11. Type ID 1 поступает из отдельного объекта/контекста.

### Граница вывода

Эта цепочка подтверждает источник lookup Type ID 5, но ещё не доказывает, что Support P indices `0x05–0x09` имеют Type ID 5. Чтобы закрыть соответствие, необходимо прочитать raw FBS03 для выбранного spell slot и проверить Behavior index → runtime record Type ID/value. Не выводить mapping из равенства чисел 5.

### Следующий шаг

Проследить manager, переданный через caller context+0x0C: его конструктор/заполнение, семантику 24-байтовых записей и различие полей +0x10/+0x40. Затем проследить объект arg3 и его +0x280 отдельно. Это позволит доказать роль активного spell slot и контекст второго множителя.
## 16. Caller context: индекс Type ID 5 совпадает с индексом spell-processing call

Дополнительно проверены прямые callers `0x0043A4B6`: `0x0043A107`, `0x0043ACBD` и `0x004BC9D0`-ветви.

В `0x0043A107` один и тот же аргумент `[EBP+0x08]` сначала передаётся в `0x00449671`, затем (если `[EBP+0x10] != 0`) в `0x0043A4B6`. В `0x0043ACBD` аналогично: `[EBP+0x08]` передаётся в `0x00449671` и затем в `0x0043A4B6`, если `[EBP+0x1C] != 0`. В обоих случаях ECX — один и тот же объект действия (`ESI`/`EBX`), у которого `+0x04` и `+0x0C` используются как index и manager/context.

`0x00449671` использует переданный index для адресации `manager + index*0x18 + 0x10`, получает объект и вызывает его virtual method slot `+0x20` с параметрами, включающими параметры spell processing. Затем `0x0043A4B6` использует тот же index/context; внутри `0x004497C5` Type ID 5 lookup адресует `manager + index*0x18 + 0x40`.

**Подтверждённое уточнение:** Type ID 5 запрашивается по тому же index, который непосредственно перед этим передан в spell-processing function `0x00449671`. Это связывает Type ID 5 с текущим spell-processing slot значительно сильнее, чем просто с произвольным объектом caller. При этом семантика записей manager + index*0x18 + 0x10/+0x40 и точный FBS03 Behavior index всё ещё требуют проверки.

Type ID 1 lookup остаётся отдельным: он получает контекст из `[arg3+0x280]`. Нельзя объединять его с Type ID 5 только потому, что оба участвуют в произведении `SupportF`.

### Следующий шаг

Проверить `0x00449671` и manager-slot object lifecycle: кто создаёт и заполняет entries, что представляют vtable objects, и где поле Behavior index берётся из FBS Spell column 13. Если raw FBS03 не появится, статическая реконструкция caller/manager всё равно может быть продолжена, но mapping index→Type/value останется открытым.
## 17. Runtime Support Behavior table: exact index → Type ID → value

### 17.1. Table layout and constructor

Getter `0x004946F7` reads Spell column 13, validates the returned index against the runtime maximum, then computes `0x005FF1B8 + index*0x2C`. It returns the address of the corresponding Support Behavior record.

Initialization/destruction code confirms the table layout: destructor path `0x0049C2D1` passes base `0x005FF1B8`, count `0x37` (55), and record size `0x2C` to the deallocator. Constructor `0x0049ACE2` writes Type ID from arg1 to `[record+0x04]` and float from arg5 to `[record+0x1C]`.

Therefore the record index returned from Spell column 13 is the Support Behavior table index, while the record's `[+0x04]` is its internal Type ID. They are different levels of numbering.

### 17.2. Confirmed active-spell damage modifiers

The table initializer constructs these records:

| Support P index | Record VA | Type ID `[+0x04]` | Float `[+0x1C]` | Effect in main formula |
|---:|---:|---:|---:|---|
| 5 | `0x005FF294` | 5 | 1.2 | ×1.2 (+20%) |
| 6 | `0x005FF2C0` | 5 | 1.4 | ×1.4 (+40%) |
| 7 | `0x005FF2EC` | 5 | 1.6 | ×1.6 (+60%) |
| 8 | `0x005FF318` | 5 | 1.8 | ×1.8 (+80%) |
| 9 | `0x005FF344` | 5 | 2.0 | ×2.0 (+100%) |

Main damage function `0x004497C5` queries Type ID 5 from the current spell-processing context (`0x00449875–0x00449879`). The returned float is saved at `[EBP+0x0C]`; after Type ID 1 is queried from the separate context `[arg3+0x280]`, `0x00449891` multiplies the two factors. This product is then used in the existing `SpellF` calculation before final level/base-damage scaling.

Combined evidence confirms that Support P indices 5–9 are the +20/+40/+60/+80/+100% per-hit active-spell damage multipliers. This is not a post-damage HP side effect: the factor is integrated into the main damage formula.

### 17.3. Critical-hit-only group is separate

Indices 10–14 are initialized as Type ID 7, with float values 1.2, 1.4, 1.6, 1.8 and 2.0 respectively. The main damage function separately queries Type ID 7 from the current spell context. This is the separate Support Behaviour critical-hit-only group (+20–100% on a critical hit). It is not the Attack/Critical Hit Behaviour group `Critical A 0x01–0x05`, which is routed through getter `0x004946C4` and the status-list Type ID 1 handler. Do not mix these tables or their indices.

### 17.4. Resolution of the earlier Type ID 11 candidate

Support P index 46 is initialized at `0x005FF9A0` with Type ID 11 and float value 1.0. In `0x004497C5`, Type ID 11 is queried after the main integer damage result is available. The code negates that result, multiplies it by the Type ID 11 factor, converts it to integer, then calls `0x0042F6CA` for the source/owner combatant. The helper reads `[source+0x284]`, checks that the component exists and that `[source+0x303] != 0`, then passes the amount to HP update routine `0x00439643`. That updater changes source HP `[component+0x5C]` and clamps it to `0..[component+0x60]` (max HP).

This matches the user crosswalk description for Support P index 46: restoring HP corresponding to damage dealt. The source-side receiver identity and HP clamp were confirmed in the later call-chain analysis, log §14.53. The earlier §13 label «percentage-like additional damage path» is superseded: Type ID 11 is the conditional source-side HP restoration path, not the +damage-per-hit modifier. Its actual runtime activation still depends on Support counter and source-side `+0x303` gates.

Support P index 47 is initialized as Type ID 12 with float 0.5, consistent with the separate reflect-damage entry in the user crosswalk. This further confirms that the Type ID number must not be confused with the Support P index number.

### 17.5. Address conflict requiring correction elsewhere

In the current original sample and all four supplied modified samples, the 91-byte function body at VA `0x0049ACE2` is identical. Its disassembly is a constructor for a 0x2C-byte Support Behavior record: it copies the Type ID and float fields and initializes the record object. This conflicts with an earlier project note that identified VA `0x0049ACE2` as the original regeneration handler. Do not use that address as a regeneration handler without revalidating the earlier trace; the current evidence identifies it as the Support Behavior record constructor in all five checked samples.

### 17.6. Evidence boundary

- **Confirmed statically:** table base/count/stride; getter's Spell column 13 index path; Type IDs and float values for Support P 5–9, 10–14, 46 and 47; Type ID 5 integration into the main formula; Type ID 11 conditional HP update path.
- **Not yet confirmed dynamically:** in-game damage values for each index, rounding at every level/base-damage combination, runtime counter availability/replenishment, and whether source-side Type ID 11 HP restoration is reached in a given spell scenario. Static object identity for Type ID 11 is resolved: it is the source/owner combatant component.
- **Not required for the table mapping:** raw FBS03, because the EXE itself statically initializes the complete runtime Support Behavior table. Raw FBS03 would still be needed to map individual spell rows to their Behavior indices for a specific game resource build.
## 18. Итоговая конверсия damage result и округление

В основном damage path `0x004497C5` после построения float результата по адресу `0x004499E5–0x004499EB` загружает итоговый float, умножает его на сохранённый damage/base factor и вызывает `0x00535370`. Только после этой конверсии integer result записывается в `[result+0x00]` по адресу `0x004499F9`.

`0x00535370` временно меняет x87 control word: `OR AH,0x0C` выставляет RC bits (10–11) в `11b`, затем выполняет `FISTP QWORD PTR [EBP-0x0C]` и восстанавливает исходный control word. Это режим округления к нулю (truncate toward zero), а не округление к ближайшему целому.

Следовательно, множитель Type ID 5 применяется в float-цепочке до финальной конверсии, а итоговый integer damage усекается к нулю. При положительной величине damage это эквивалентно отбрасыванию дробной части вниз; на точных границах значения важно учитывать накопление float-погрешности до FISTP.

Тот же helper `0x00535370` используется и для дополнительного HP amount в Type ID 11 life-steal path (`0x00449A4F–0x00449A56`), поэтому там также применяется truncation toward zero.

**Не проверено runtime:** реальные числовые значения на экране/в HP для набора граничных комбинаций BaseDmg, level, charge и множителей. Статический вывод о режиме FISTP подтверждён; фактические граничные тесты в игре не выполнялись.
## 19. Требования к возможному переносу механизма в DLL (без реализации)

Статически восстановленная цепочка для per-hit active-spell bonus:

`Spell processing caller (0x0043A107 / 0x0043ACBD)` → `0x0043A4B6` → `0x004497C5` → current spell context index/manager → `0x0043A82B` Type ID 5 lookup → record `[+0x1C]` → multiplication with separate Type ID 1 factor → remaining SpellF factors → `0x00535370` truncate-to-zero conversion → integer damage result.

Для будущего DLL-переноса необходимо сохранить:

1. **Источник индекса:** брать Behavior index текущего spell-processing slot, а не из контекста другого объекта (`[arg3+0x280]`), откуда приходит Type ID 1.
2. **Разделение уровней индексации:** Spell column 13 даёт Support Behavior table index; `[record+0x04]` — внутренний Type ID; `[record+0x1C]` — float factor. Не подменять одно другим.
3. **Точные значения:** indices 5–9 → 1.2/1.4/1.6/1.8/2.0. Не применять повторно +20–100% после того, как factor уже вошёл в основной SpellF.
4. **Позицию в формуле:** множитель должен участвовать до `0x00535370`; перенос умножения на уже округлённый integer damage может давать другие результаты на дробных границах.
5. **Независимые факторы:** сохранить отдельный Type ID 1 lookup, ClassF, ChargeF, CritF и level scaling; не объединять их в один неразличимый «bonus».
6. **Соседние механики:** Type ID 7 / indices 10–14 — critical-hit-only; Type ID 11 / index46 — conditional HP restoration; Type ID 12 / index47 — reflect path. Их нельзя подменять или повторно применять как per-hit bonus.
7. **Жизненный цикл таблицы:** runtime Support Behavior table имеет 55 записей по 0x2C; её constructor/destructor и getter описаны выше. При переносе нужно решить, использовать ли native getter/table или собственную неизменяемую карту, но не создавать вторую несовместимую копию значений без необходимости.

Это описание требований к совместимости, не предложение менять EXE или Launcher/DLL. Реализация не начиналась.

## 20. Документация Active / Passive Effects

Подробное описание таблиц Attack/Critical Hit Behaviour и Support Behaviour, общей status-queue инфраструктуры и исследованных групп эффектов вынесено в отдельный раздел [Effects](../effects/README.md).

Разделение источников:
- [spell-behaviour-tables.md](spell-behaviour-tables.md) — полный инвентарь runtime-записей, Type IDs, constructor arguments и embedded strings;
- [effects/README.md](../effects/README.md) — общая архитектура двух систем, hit-result path, status queue, независимые gates и навигация;
- [effects/active/](../effects/active/README.md) — исследованные группы Attack / Critical Hit Behaviour;
- [effects/passive/](../effects/passive/README.md) — исследованные группы Support Behaviour;
- [журнал Critical A](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md) — хронология анализа, промежуточные результаты, callsite counts и исправления интерпретаций.

Этот документ сохраняет фокус на арифметике основного spell damage formula. Не использовать его как единственный источник описания lifecycle или dispatcher-логики эффектов.


## 21. Critical A: отдельный множитель на стадии применения рассчитанного урона

Основная формула `0x004497C5` вычисляет базовый spell damage и записывает целочисленную signed delta в result structure. Множитель Critical A `receiver+0x31C` не входит непосредственно в арифметическую последовательность `SpellF / FinalF` этой функции. Он применяется позднее, в downstream damage/HP path.

В функции `0x0042E384` после обработки/коррекции result delta код проверяет `receiver+0x303`. Если gate ненулевой, участок `0x0042E4B1–0x0042E4C7`:
1. загружает float `[receiver+0x31C]`;
2. умножает на него вычисленную разницу между исходным и скорректированным damage result;
3. преобразует результат через `0x00535370` (truncate toward zero);
4. передаёт integer delta в `0x00439643`, который изменяет HP и ограничивает его диапазоном `0..maxHP`.

Следовательно, для Critical A существуют две связанные, но разнесённые по времени/функциям операции:
- Active Type ID 1 handler `0x0042EEE0–0x0042EF01` сохраняет прежний `receiver+0x31C` в `receiver+0x2F8` и умножает `receiver+0x31C` на `record+0x1C` (1.2–2.0 для Critical A `0x01–0x05`);
- последующий damage application path `0x0042E4B1` использует `receiver+0x31C` при пересчёте фактической HP delta.

Это уточняет роль основной формулы: отсутствие `receiver+0x31C` в арифметике `0x004497C5` само по себе не является ошибкой — множитель предусмотрен на следующей стадии применения урона. Проверять нужно, совпадает ли combatant object, чей `+0x31C` изменяет Critical A, с receiver object в `0x0042E384`, проходит ли `+0x303` gate и не обходит ли конкретный damage caller этот downstream path.

`receiver+0x31C` инициализируется значением `1.0` в combatant setup paths `0x0042D0A5`, `0x0042D243`, `0x0042D3B9` и `0x0042D402`. Кроме того, три setup/copy paths (`0x0047F94E`, `0x0047FF87`, `0x00480864`) записывают в это поле значение из x87 `ST(1)`. Семантика этих трёх входных значений и условия вызова setup/copy paths относительно активного боя пока не установлены; это кандидаты для проверки возможной перезаписи, но не доказанная причина бага.

**Граница вывода:** статический код подтверждает наличие downstream применения множителя. Он не доказывает, что конкретный игровой сценарий достигает `0x0042EEE0` с нужной записью, что затем сохраняет значение больше 1.0 до следующего попадания, или что каждый вид урона проходит через `0x0042E4B1`. Для этого требуется дальнейший статический аудит всех writers/callers и object identity; runtime logger для текущего этапа не требуется.

## 22. Critical A: field writers, status-update lifecycle and HP-path coverage

### 22.1. Corrected writer audit for combatant `+0x31C`

A full disassembly scan of the supplied original EXE found the following explicit `0x31C` references. The combatant class is identified by vtable `0x005A5FAC`, installed by its constructor paths.

| Address | Operation | Interpretation |
|---|---|---|
| `0x0042D0A5`, `0x0042D243`, `0x0042D3B9` | store float `1.0` to `[esi+0x31C]` | combatant construction / initialization |
| `0x0042D402` | store float `1.0` to `[esi+0x31C]` | shared initializer `0x0042D3E1`, called by the constructor variants |
| `0x0042EEEC` → `0x0042EEFF` | obtain address of `[esi+0x31C]`, then multiply/store through that pointer | Active Type ID 1 apply handler |
| `0x0042E72F` | restore `[esi+0x2F8]` to `[esi+0x31C]` | active-effect restore handler |
| `0x0042E4B1` | load `[esi+0x31C]` | main hit-result HP application |

The previously suspected writes at `0x0047F94E`, `0x0047FF87` and `0x00480864` are false positives for this field's combatant semantics:
- `0x0047F94E` belongs to initialization of a different class with vtable `0x005A7368`;
- `0x0047FF87` belongs to a positioning method on that same class, called while iterating objects in an array at parent offset `+0x45E0`;
- `0x00480864` belongs to another class with vtable `0x005A73D4`.

Neither vtable matches the combatant vtable `0x005A5FAC`. Equal numeric offsets across unrelated class layouts do not imply equal field semantics. These three instructions must not be treated as combatant multiplier resets.

Within the direct references found in the disassembly, there is no additional combatant `+0x31C` writer beyond initialization, Type ID 1 multiplication and restore. This substantially weakens the hypothesis of an unknown ordinary overwrite. It does not rule out an indirect alias that does not contain the literal displacement in its instruction.

### 22.2. Status-update gate can restore the multiplier

Combatant vtable `0x005A5FAC` contains:
- slot 0: `0x0042DC18`, per-combatant update method;
- slot 6 (`+0x18`): `0x0042E110`, enables status-list updates by setting `combatant+0x304 = 1`;
- slot 7 (`+0x1C`): `0x0042E1DA`, disables status-list updates.

The update method `0x0042DC18` enters the status/effect update block only when `combatant+0x314 == 5` and `combatant+0x304 != 0`. When enabled, it calls `0x0042EE65` (queued Behaviour dispatch), `0x0042E62E` (active effect expiry/update), and other timed HP/status update helpers.

The disable method `0x0042E1DA` calls `0x0042E701` before clearing `+0x304`. Therefore, disabling status updates also restores any currently active restorable effect, including Type ID 1's saved damage multiplier. This is a concrete cancellation path independent of the final damage arithmetic.

### Confirmed combatant-group lifecycle path

- `0x004227C1` iterates the child list at parent `+0xD0` and reads each child's `+0x284` HP-component pointer and component `+0x5C` HP field. This establishes that these list entries are combatants.
- `0x00422A30` iterates the same list and calls each child object's virtual slot `+0x18`. For combatant vtable `0x005A5FAC`, this is `0x0042E110`, which enables status updates.
- `0x00422812` iterates the same child list and calls virtual slot `+0x1C`. For combatant vtable `0x005A5FAC`, this is `0x0042E1DA`, which restores the current active effect and disables status updates.
- Wrapper methods `0x004217C2` (enable) and `0x004217B1` (disable) call these group methods. Their wrapper vtable is `0x005A5DC0`, where they occupy slots `+0x18` and `+0x1C`. The controller constructor path is `0x0041E99D` (vtable assignment at `0x0041EBC8`); `0x0041ED58` is its cleanup/destructor path, not the constructor.

The state-machine class at vtable `0x005A7870` stores a controller pointer in its `+0x08` field (constructor `0x004A5BA9`); its update method `0x004A7A98` reads controller state through `0x0042106C` and then calls the controller's virtual slots `+0x18` / `+0x1C` in the state-specific branches. The matching controller vtable `0x005A5DC0` maps those slots to `0x004217C2` / `0x004217B1`. The higher-level transition conditions and exact identity of the constructor argument still require final cross-reference confirmation.

The earlier helpers `0x0058F4A9` / `0x0058F4D0` are a separate scene/render-object collection and are not evidence of combatant status toggling.

### 22.3. Queue replacement semantics

The queue dispatcher `0x0042EE65) calls `0x0042E701) before dispatching each newly due Behaviour record. The restore routine uses `combatant+0x2EC) to identify the currently active record and restores its saved value before the new record becomes current.

Consequently, the combatant has one shared current-effect slot represented by `+0x2EC) and associated saved/timing fields, rather than independent simultaneously active slots for every Type ID. A later due Behaviour record on the same combatant can restore Critical A before its nominal 5000-unit expiry and replace it with the new effect. Critical A's 5000-unit duration is therefore an upper bound when no later due record or explicit disable transition intervenes.

This is statically established replacement behavior. Whether ordinary gameplay schedules another due record on the affected combatant during the relevant interval must be checked separately.

### 22.4. The HP updater does not apply Critical A globally

`0x00439643` is a generic HP component updater: it adds the supplied integer delta to `component+0x5C` and clamps the result to `0..component+0x60`. It does not read `combatant+0x31C`.

The `+0x31C` multiplier is applied by its caller at `0x0042E4B1`, in the main hit-result path `0x0042E384`. Therefore, any other caller that sends an HP delta directly to `0x00439643` bypasses Critical A unless it applies the multiplier separately.

Confirmed examples of separate direct HP-update paths include:
- `0x0042ECFF`: percentage/max-HP based periodic HP delta;
- `0x0042ED43`: timed HP delta stored in `+0x30C`;
- `0x0042EDF9` and `0x0042EE12`: condition-driven fixed HP deltas;
- `0x0042EFDA`: direct fixed-damage Behaviour path (Attack Type ID 6).

These paths do not load `+0x31C) at their callsites. They may be outside the intended scope of the Critical A label, but they prove that the modifier is not a global multiplier on every HP change.

### 22.5. Separate `+0x303) gate

The main hit-result path checks `receiver+0x303` before applying its HP delta. Combatant constructors initialize this byte to 1; bulk routine `0x004CD000) clears it while iterating a set of combatants. If the byte is zero, `0x0042E384) skips the direct HP update entirely, rather than merely ignoring the Critical A multiplier.

Thus `+0x303` is a separate HP-update enable gate, not the multiplier variable. If ordinary damage is visibly being applied through `0x0042E384`, this gate must be open for that hit; it cannot by itself explain a selective absence of the multiplier on the same path.

### 22.6. Current conclusion and next static questions

**Confirmed:** the combatant multiplier's explicit writer set; the unrelated-class false positives; the `+0x304) enable/disable methods; immediate restore on disable; one-current-effect replacement behavior; the fact that `0x00439643) is multiplier-agnostic and that the main spell hit caller applies `+0x31C` explicitly.

**Not established:** whether the relevant combatant is disabled between Critical A dispatch and the next hit; whether another queued Behaviour replaces Critical A first; whether the user's observed damage type uses `0x0042E384) or a bypass caller; and the exact runtime value of `+0x31C`.

The highest-value next static task is to map the state-machine branches that call `0x004AF057)/`0x004AF2F3) and their group helpers to actual battle phases, then determine whether those transitions occur between the delayed Critical A activation (`hitTime+250)) and subsequent damage. No runtime logger is assumed available for this stage.


## 22.7. Прямая xref-карта всех вызовов 0x00439643

В оригинальном EXE с SHA-256 1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc найдено 13 прямых инструкций call 0x00439643 в .text. Это уточняет §22.4: updater является общим механизмом изменения HP, а не единым damage handler.

| Call site | Краткая классификация | Учитывает +0x31C перед вызовом? |
|---|---|---|
| 0x00423856 | Групповой проход, HP delta вычисляется для child | Нет чтения на callsite |
| 0x0042E4C7 | Main hit-result path через 0x0042E384 | **Да** |
| 0x0042ECFF | Timed/status HP delta | Нет чтения на callsite |
| 0x0042ED43 | Истечение таймера, delta из +0x30C | Нет чтения на callsite |
| 0x0042EDF9, 0x0042EE12 | Две condition-driven фиксированные delta -10 | Нет чтения на callsite |
| 0x0042EFDA | Attack Behaviour Type ID 6 direct damage | Нет чтения на callsite |
| 0x0042F6E3 | Owner-side HP helper 0x0042F6CA | Нет чтения на callsite |
| 0x00439593 | Внутренний HP-component method: полное восстановление | Не применимо; это не урон |
| 0x00473652 | Stateful control path, HP delta из аргумента | Нет чтения на callsite |
| 0x004CCEA4, 0x004CD309 | Расчётная установка HP к целевому значению | Не применимо как обычный hit-result |
| 0x004CF1E2 | Расчётная установка положительного HP delta | Не установлено; на callsite нет чтения |

Внутри самого 0x00439643 нет чтения combatant+0x31C: функция получает только HP component в ECX и signed integer delta на стеке. Она прибавляет delta к текущему HP +0x5C, ограничивает значение диапазоном 0..maxHP (+0x60), помечает HP state/revision и вызывает 0x0043967C для пересчёта процента HP.

**Вывод:** Critical A multiplier — не свойство общего HP updater. Он применяется в одном конкретном upstream hit-result path (0x0042E384 → 0x0042E4B1 → 0x00439643). Другие прямые callers могут законно обходить его, если соответствующий тип урона/изменения HP не предназначен для Critical A. Наличие таких callers не устанавливает корень наблюдаемого бага.

Полная классификация и ограничения семантики внешних callers записаны в исследовательском журнале §14.84.


## 22.8. Secondary HP application inside 0x0042E384

The function 0x0042E384 has three direct call sites in the analyzed .text: 0x0042E49C, 0x0043A599 and 0x0043A5AE. The first is an internal secondary call from 0x0042E384 itself; the other two are in the external result-handling caller around 0x0043A4D0.

The internal call at 0x0042E49C is not a same-object recursive loop. Before the call, ECX is loaded from the current function's third argument, while the original ESI combatant pointer is passed as the third argument of the new call. The two combatant arguments are therefore swapped.

This secondary branch is gated by a nonzero Support lookup Type ID 12 and result flag +0x10. It scales the signed delta by the Type ID 12 coefficient, converts it to an integer and invokes 0x0042E384 for the other combatant. The second invocation then applies that object's own +0x31C multiplier if its +0x303 HP-update gate is open.

**Implication:** the Support Type ID 12 secondary/reflect path reuses the same HP application function rather than bypassing it. Critical A can therefore affect the secondary HP update on whichever combatant is the receiver of that second invocation. This does not mean the first combatant's Critical A multiplier is applied to damage reflected onto the other combatant; the receiver object changes in the inner call.

The exact gameplay semantics of result flag +0x10 and the external +0x301 caller branch remain open. Detailed pointer-role and branch evidence is recorded in journal §14.85.


## 22.9. Attack Type ID 13 secondary call and the independent +0x303 gate

The external result handler around 0x0043A4D0 calls 0x0042E384 for the first receiver. Afterward it checks receiver+0x301; if nonzero, it calls 0x0042E384 again with the two combatant arguments swapped.

The apply jump table at 0x0042F2DC maps Type ID 13 (zero-based index 12) to handler 0x0042F222, which sets combatant+0x301 to 1. The restore dispatcher 0x0042E701 clears this flag at 0x0042E787. This establishes +0x301 as the trigger for the external second hit-result call associated with Attack Behaviour Type ID 13.

The second invocation is not a direct HP updater bypass. It re-enters 0x0042E384, so the new receiver's own +0x303 gate and +0x31C multiplier are checked and applied. Critical A can therefore affect the second/source-side reapplication when the object receiving that second call has an active multiplier and HP updates enabled.

This path is distinct from the internal Support Type ID 12 secondary path described in §22.8: both re-enter 0x0042E384 with the other combatant as receiver, but their triggering conditions differ.

### Explicit writers of combatant +0x303

The direct .text reference audit found these explicit stores:
- 0x0042D079, 0x0042D217 and 0x0042D38D set +0x303 to 1 in combatant initialization paths.
- 0x004CD03C clears +0x303 for each child while the group iteration routine beginning at 0x004CD000 walks its child list.

No other direct +0x303 stores were found in the scanned .text. This is an explicit direct-reference result, not proof against indirect alias writes.

**Implication:** +0x303 is a separate HP-update enable gate, not a Critical A status field. Its group-level clear can suppress HP updates entirely, while +0x304 controls status-list updates/dispatch and causes active Behaviour restoration when disabled. The gameplay transition and timing that invoke 0x004CD000 remain open.

Detailed evidence is recorded in journal §14.86.


## 22.10. Detailed dataflow: signed hit delta → Critical A → HP component

This section narrows the question from the formula itself to the exact path that turns its signed integer result into a change of receiver HP. The addresses below were rechecked against the supplied original `zanthp.exe` (SHA-256 recorded above).

### Caller and pre-application stage

The relevant caller is `0x0043A4B6`:

1. It calls `0x004497C5` at `0x0043A505`, passing the current hit context and a result structure at `[EBX+0x44]`.
2. It then calls `0x0042E263` at `0x0043A511` with that result and the selected receiver.
3. If the selected receiver exists, it calls `0x0042E384` at `0x0043A599`. If receiver `+0x301` is nonzero, it makes a second call at `0x0043A5AE` with the combatant arguments swapped; this is the separate Type ID 13 source-side reapplication path documented in §22.9.

The pre-application helper `0x0042E263` reads the signed result at `[result+0]`. For a negative delta it reads current HP and computes the projected value; if that value is below zero, it adds a derived amount to an auxiliary field through `0x004237A5` (which adds to `[object+0xBC]`). It does **not** write the HP component's `+0x5C` field. It is therefore a pre-application/overkill-accounting stage, not the HP update itself.

### Inside `0x0042E384`

The function receives the receiver in ECX/ESI and the result pointer in its first stack argument (EDI):

1. It may prepare a secondary/reflect correction using Support lookup Type ID 12. In that branch it recursively calls `0x0042E384` for the other combatant and subtracts the recursively applied integer amount from the original delta. Thus, in this branch the value later multiplied is a residual delta, not necessarily the untouched `[result+0]`. In the ordinary non-secondary branch, the FPU stack carries the original signed integer delta loaded by `FILD [EDI]`.
2. Before HP application, the function processes the optional Attack/Critical Behaviour registration. Under its registration conditions, it calls `0x0042E701` and queues the new record through `0x0042EE23`. This registration block is before the later read of `receiver+0x31C`; whether it changes that field in a given hit depends on the active Behaviour state and the registration conditions.
3. At `0x0042E4A7`, it checks `[receiver+0x303]`. If zero, it discards the pending float delta at `0x0042E4CE`; neither the multiplier read nor the HP updater is reached.
4. If nonzero, it reads `[receiver+0x31C]` at `0x0042E4B1`, multiplies the current delta at `0x0042E4B7`, converts the result through `0x00535370` at `0x0042E4B9`, and passes the resulting signed integer to `0x00439643` at `0x0042E4C7`.

The order above is a static instruction/call order. It does not by itself establish the runtime value of `+0x31C`, whether a particular hit enters the registration branch, or whether `+0x303` is open for the tested fairy.

### Integer conversion and HP write

`0x00535370` sets x87 rounding-control bits to `11b` temporarily and executes `FISTP`; this is truncation toward zero. The same helper is used at the Critical A multiplication site. Small fractional increases can therefore disappear when converted to an integer delta.

`0x00439643` receives only the HP component in ECX and a signed integer delta on the stack. It adds that delta to component `+0x5C`, clamps the result to `0..[component+0x60]`, and calls `0x0043967C` to recalculate the percentage in `+0x64`. It does not read `combatant+0x31C`; Critical A is exclusively upstream of this generic updater.

### Confirmed blockers / masking points

- **HP-update gate:** `receiver+0x303 == 0` bypasses both Critical A multiplication and `0x00439643`; the delta is discarded in this path. This is a confirmed general bypass, but it does **not** fit the user's clarified symptom (HP decreases, while the damage multiplier is absent) if that decrease is produced by this same `0x0042E384` call. In that observed path, `+0x303` must be nonzero and is no longer a leading explanation.
- **Multiplier value/order:** when the gate is open, the multiplier actually used is the value present in `receiver+0x31C` at `0x0042E4B1`. Static order alone does not prove what that value is at runtime.
- **Integer truncation:** `0x00535370` truncates toward zero; a fractional bonus may not change the integer delta.
- **HP clamping:** the generic updater clamps to zero and max HP; distinct incoming deltas can produce the same final HP at either boundary.
- **Secondary/reflect correction:** in the Type ID 12 recursive branch, Critical A is applied to the residual delta for the current receiver, while the recursive call applies the other receiver's own multiplier/gate. This must not be conflated with the ordinary single-receiver path.

The duration field for Critical A is `5000` and the pending activation threshold is `+0xFA` (250). Under the game's millisecond interpretation used in this investigation, these correspond to 5 seconds and 0.25 seconds respectively. These timing values describe the effect lifecycle; they do not establish that a particular hit occurred after activation.

### Still open

1. Establish the runtime conditions that call the group routine `0x004CD000`, which clears `+0x303` on the child objects it enumerates, and determine whether the tested fairy is among those objects at the relevant time.
2. Identify the exact gameplay state/owner represented by `+0x303` for the receiver in the user's scenario.
3. Trace the active Behaviour state at the instant of `0x0042E4B1`, especially on hits that do **not** register a new Behaviour record.
4. Treat the reported symptom as: HP decreases, but the decrease is not amplified by Critical A. Do not investigate the full HP-update bypass as the primary cause for this observation; first verify that the observed HP decrease is indeed the call through `0x0042E384` → `0x00439643`.
5. Keep the conditional repeated-Critical-A replacement path from journal §14.98 as one possible way to change `+0x31C` before the read, not as a general explanation until the runtime path is established.

**Status:** the static damage-to-HP dataflow and several distinct gates/masking points are now established. Given the user's clarification that HP decreases but is not amplified, the `+0x303 == 0` full-update bypass is not the primary candidate for the reported symptom on the ordinary hit-result path. The key unresolved point is the multiplier value/dataflow at `0x0042E4B1` and its conversion into the applied integer delta. Runtime root cause remains open.

### 22.11. Behaviour replacement can restore Critical A before the current hit is multiplied

A further static pass through 0x0042E384, 0x0042E701, 0x0042EE23, and the Behaviour dispatcher identifies a conditional path that can explain why a hit reduces HP but receives no Critical A amplification.

#### What 0x0042E701 restores

The function first checks receiver+0x2EC, the pointer to the currently active Behaviour. If it is non-null, it dispatches by the active record's Type ID ([record+0x04]). For Type ID 1, its restore case is:

    0042E729  fld   dword ptr [esi+0x2F8]
    0042E72F  fstp  dword ptr [esi+0x31C]

The corresponding Type ID 1 activation case in the dispatcher beginning at 0x0042EE65 saves the previous multiplier and multiplies it by the active record's value:

    0042EEE0  fld   dword ptr [esi+0x31C]
    0042EEF2  fstp  dword ptr [esi+0x2F8]
    0042EEF8  fld   dword ptr [ecx+0x1C]
    0042EEFB  fld   dword ptr [eax]
    0042EEFD  fmulp st(1), st
    0042EEFF  fstp  dword ptr [eax]

Here ESI is the receiver, ECX points to the active Behaviour record, and EAX points to receiver+0x31C. Thus Type ID 1 activation applies the Behaviour value multiplicatively, while 0x0042E701 restores the saved pre-activation value. The general initializers at 0x0042D0A5, 0x0042D243, 0x0042D3B9, and 0x0042D402 initialize +0x31C to 1.0.

#### Conditional restore in the hit-result function

In 0x0042E384, the code can call 0x0042E701 before reaching the later damage multiplication at 0x0042E4B1. The relevant static conditions are:

1. [receiver+0x314] == 5;
2. [result+0x08] != 0;
3. the local flag at [EBP+0x0B] is zero. That flag is set earlier only on the separate Type ID 12 / [result+0x10] branch;
4. if [receiver+0x280] is non-null, the Type ID 10 lookup result is compared with 0.0 at 0x005A54DC. The lookup call supplies 1.0 as its fallback value, so a missing Type ID 10 entry also passes this nonzero test; an explicit zero result blocks the restore/registration path. If +0x280 is null, this lookup is skipped and the restore path is entered directly.

When these conditions pass:
- 0x0042E408 calls 0x0042E701, restoring the currently active Behaviour (including Type ID 1's +0x31C multiplier, if Type ID 1 is active);
- the code then prepares the incoming Behaviour record and calls 0x0042EE23 at 0x0042E449;
- 0x0042EE23 allocates/appends a pending Behaviour entry to the receiver's queue at +0x29C;
- only after this registration block does execution proceed to the damage-delta handling and, if +0x303 is nonzero, read +0x31C at 0x0042E4B1.

The new record is queued here; this call does not itself activate its multiplier. Queue processing/activation is performed by the separate dispatcher beginning at 0x0042EE65.

#### What this establishes—and what it does not

**Confirmed statically:** on the conditional registration path above, the old active Behaviour is restored before the same invocation reaches the current hit's +0x31C read. If the active Behaviour was Critical A (Type ID 1), the multiplier used for this hit can therefore be the restored baseline (normally 1.0), even though Critical A had been active before this hit. The incoming Behaviour is only queued at this point.

**Not established:** whether the user's observed hits satisfy these conditions; whether the Type ID 10 lookup passes its comparison in those cases; whether the active record at +0x2EC is Critical A; and whether the hit follows this non-Type-ID-12 branch. No runtime register or memory capture is available in this static pass.

This is broader than a hypothesis about reapplying Critical A specifically: the restore is associated with this conditional incoming-Behaviour registration path, and the incoming record need not be Type ID 1. It is therefore a strong, testable candidate for hits that carry/register a Behaviour, but it is not yet a universal explanation for ordinary hits with no Behaviour registration.

#### Refinement: what [result+0x08] represents

The caller at 0x0043A4B6 passes the output structure at [EBX+0x44] to formula 0x004497C5. Before calculation, 0x0042F8AB initializes that structure: +0x08 = 0, +0x0C = -1, +0x10 = 1, and +0x11 = 0.

Inside the formula, BL is initialized to zero at 0x004498B0. It is set to one at 0x0044995C only after the critical-roll comparison branch reaches 0x00449952. At 0x004499B0, the formula checks BL. Only when it is nonzero does it call:
- 0x004946A5, which checks whether Spell column 13 (Behaviour) exists and returns its value;
- 0x004946C4, which validates that index against the Critical Hit Behaviour table range and returns the corresponding record pointer (0x005FEA50 + index * 0x2C).

The returned pointer is written to [result+0x08] at 0x004499CC; the raw Behaviour index is written to [result+0x0C] at 0x004499D4. If the critical roll did not pass, or the spell has no valid Critical Hit Behaviour index, the initial zero pointer remains.

Therefore the nonzero [result+0x08] condition in 0x0042E384 is not a generic “new Behaviour exists” flag. It identifies a successful critical-roll result for a spell with a valid Critical Hit Behaviour record. The restore/enqueue path is consequently tied to that case. It does not run merely because an ordinary hit occurs, nor merely because the spell has some Support Behaviour.

The record pointer is taken from the Critical Hit Behaviour table, not the Support Behaviour table. This is independently consistent with the two table accessors: 0x004946C4 uses the 43-entry table at 0x005FEA50; 0x004946F7 uses the 55-entry Support Behaviour table at 0x005FF1B8. The external zzdocs/zzio schema labels Spell column 13 as Behaviour and distinguishes these tables; that is corroborating reference information, not proof of identical internal naming in the original executable.

**Implication for the Critical A hypothesis:** the conditional restore can occur on a successful critical roll when the spell has a valid Critical Hit Behaviour record. If the currently active Behaviour is Critical A (Type ID 1), its multiplier can be restored before this same hit reads +0x31C. This makes repeated critical hits with a Critical Hit Behaviour a much more specific candidate than generic incoming-Behaviour registration. It still does not prove that the user's tested hits meet the conditions or that the active record at +0x2EC is Type ID 1.

### 22.13. Original EXE descriptor values for Critical A indices 0x01–0x05

The Critical Hit Behaviour descriptors are constructed by the original EXE initializer around 0x00499C20–0x0049AC9F. The descriptor constructor at 0x00499B7E stores:
- constructor argument 1 at record +0x04 (the Behaviour Type ID used by the dispatcher);
- constructor argument 5 at record +0x1C (the float coefficient read by the Type ID 1 activation handler);
- constructor argument 6 at record +0x20 (the duration field).

The first six descriptors are contiguous at base 0x005FEA50 with stride 0x2C. For indices 0x01–0x05, the initializer passes Type ID 1, the following coefficient at +0x1C, and duration 5000 at +0x20:

| Critical Hit Behaviour index | Record VA | Type ID (+0x04) | Multiplier (+0x1C) | Duration (+0x20) |
|---:|---:|---:|---:|---:|
| 0x01 | 0x005FEA7C | 1 | 1.2 | 5000 |
| 0x02 | 0x005FEAA8 | 1 | 1.4 | 5000 |
| 0x03 | 0x005FEAD4 | 1 | 1.6 | 5000 |
| 0x04 | 0x005FEB00 | 1 | 1.8 | 5000 |
| 0x05 | 0x005FEB2C | 1 | 2.0 | 5000 |

This is direct static evidence from the original executable's descriptor initialization, independent of the external zzdocs/zzio descriptions. It confirms that Critical A indices 0x01–0x05 are all Type ID 1 records, that the value used by the activation handler at record +0x1C is the damage multiplier, and that the descriptor duration is 5000.

Combined with §§22.11–22.12, the mechanism is now clear at the static level: a successful critical roll with a valid Critical Hit Behaviour index 0x01–0x05 supplies a Type ID 1 descriptor; the hit-result function can restore the currently active Type ID 1 Behaviour before applying the current hit's damage, then enqueue the new descriptor. This explains how repeated critical hits can repeatedly restore the previous Critical A multiplier before the damage calculation. It remains a runtime hypothesis for the user's specific test until the relevant active record and +0x31C value are observed in-game.



### 22.14. Очередь Behaviour: отложенная активация после hit-result

Статический анализ 0x0042EE23, 0x0042EE65, 0x0042F7D5 и update path 0x0042DC18 уточняет, что происходит с Behaviour, поставленным в очередь в §22.11.

**Постановка в очередь (0x0042E43E–0x0042E449 → 0x0042EE23):**
- Перед вызовом формируются три аргумента: descriptor pointer, timestamp now + 0xFA и исходный now. 0xFA = 250 ms.
- 0x0042EE23 выделяет запись размером 0x18 байт. В ней сохраняются descriptor pointer по +0x08, scheduled activation time по +0x10 и исходное время попадания по +0x14.
- Запись добавляется в хвост двусвязной очереди, встроенной по receiver+0x29C (helper 0x0042F7D5). Это не немедленная активация Behaviour.

**Потребление очереди (0x0042EE65):**
- Единственный найденный callsite — 0x0042DC43 внутри update routine 0x0042DC18.
- Этот update path вызывает очередь только при [receiver+0x314] == 5 и [receiver+0x304] != 0. Если любой из этих gates закрыт, вызов 0x0042EE65 пропускается и отложенная активация на этом update не происходит.
- Dispatcher сравнивает переданное текущее время с entry+0x10. Запись становится пригодной к активации, когда now >= scheduledTime, а entry+0x08 содержит ненулевой descriptor pointer. По коду он просматривает связанный список, а не требует, чтобы первая запись уже созрела.
- При активации dispatcher сначала вызывает 0x0042E701 для восстановления предыдущего активного Behaviour, затем записывает новый descriptor pointer в receiver+0x2EC и переходит к handler по Type ID.
- Для Type ID 1 handler по 0x0042EEE0–0x0042EEFF сохраняет текущее receiver+0x31C в receiver+0x2F8, затем умножает +0x31C на descriptor +0x1C. Таким образом, после наступления scheduled time новый Critical A действительно может снова включить multiplier.

**Сценарии для Critical A:**

| Состояние при попадании / update | Статическое следствие |
|---|---|
| Нет валидного [result+0x08] (нет успешного critical roll с действительной Critical Hit Behaviour) | Условный restore/enqueue в 0x0042E384 не выполняется. Уже активный Critical A не сбрасывается этой веткой. |
| [receiver+0x314] != 5 | Restore/enqueue не выполняется; обычное чтение +0x31C в hit-result остаётся возможным. |
| Type ID 12 secondary path выставил локальный флаг [EBP+0x0B] | Restore/enqueue пропускается. Это отдельная ветвь, не эквивалентная обычному критическому попаданию. |
| receiver+0x280 != 0 и Support Type ID 10 lookup возвращает явный 0.0 | Restore/enqueue блокируется. Отсутствующая запись при fallback 1.0 сама по себе не блокирует путь. |
| Все условия регистрации выполнены, активного Behaviour нет | 0x0042E701 не имеет активной записи для восстановления; новый descriptor ставится в очередь на now+250 ms. |
| Все условия выполнены, активен Critical A (Type ID 1) | Предыдущий +0x31C восстанавливается до чтения multiplier для текущего попадания; новый Critical A ставится в очередь и может активироваться после 250 ms, когда update gates открыты. |
| Очередь достигла scheduled time, но +0x304 выключен или +0x314 != 5 | Dispatcher не вызывается на этом update; активация откладывается до update, на котором оба gates разрешают обработку. |
| После активации нового Critical A проходит следующее попадание без новой Behaviour-регистрации | Эта ветка сама по себе не сбрасывает multiplier; он может оставаться активным до следующей замены/restore/истечения поведения. |

**Ключевое уточнение:** повторное критическое попадание с валидной Critical Hit Behaviour способно сбросить текущий Critical A перед собственным расчётом урона, но после этого новая запись не теряется: она ожидает scheduled time и затем активируется через update dispatcher. Поэтому статический код предсказывает не постоянное отключение, а потенциальные окна без multiplier — как минимум на повторно регистрирующем попадании и до фактической активации очередной записи. Длительность окна может превышать 250 ms, если update gates закрыты или update не обрабатывает очередь.

**Не установлено:** какие gates и descriptor indices фактически встречаются в игровом тесте; с какой частотой вызывается update; успевает ли новая запись активироваться до следующего попадания; какой Behaviour заменяет активный Critical A; наблюдаемый runtime multiplier в 0x0042E4B1. Это статическая модель, не runtime доказательство причины полного отсутствия эффекта.

### 22.15. Остальные пути восстановления активного Behaviour

Поиск прямых вызовов 0x0042E701 в полном дизассемблировании оригинального EXE дал шесть callsites. Следовательно, conditional restore при Critical Hit Behaviour — только один из путей сброса активного Behaviour.

| Callsite | Контекст | Что подтверждено статически |
|---|---|---|
| 0x0042E408 | Hit-result, conditional incoming-Behaviour registration | Условия §22.11–22.12; restore выполняется до применения урона текущего попадания, затем descriptor ставится в очередь. |
| 0x0042EEBE | Queue consumer 0x0042EE65 | При наступлении scheduled time восстанавливается предыдущий Behaviour перед назначением и активацией следующего descriptor. |
| 0x0042E69A | Periodic active-Behaviour update 0x0042E62E | Restore при истечении времени действия; для Critical A descriptor поле +0x18 равно 1, поэтому он идёт по обычной timed ветви, а не по special-case 2/3. |
| 0x0042DD6E | Battle/Behaviour state machine 0x0042DC18 | На переходе состояния в значение 3 выполняется restore. Сам переход связан с таймером в +0x310; точное игровое событие, соответствующее фазе 3, отдельно не атрибутировано. |
| 0x0042DF84 | Та же state machine | Перед restore код устанавливает +0x314 = 2 и затем вызывает 0x0042F60A. Это отдельный state-transition path. |
| 0x0042E1EF | Cleanup routine 0x0042E1DA | Restore выполняется при очистке состояния; далее routine сбрасывает +0x304 и другие флаги. Не следует автоматически приравнивать этот путь к обычному завершению 5-секундного таймера. |

**Обычное истечение Critical A:** при регистрации descriptor, у которого +0x18 не равен 2 или 3, код сохраняет время начала в +0x2F0 и deadline в +0x2F4 = now + descriptor[+0x20]. У Critical A descriptor +0x18 = 1, а +0x20 = 5000. Периодическая функция 0x0042E62E сравнивает текущее время с +0x2F4 и при наступлении deadline вызывает 0x0042E701. Таким образом, 5 секунд — штатный срок действия, но реальная обработка истечения зависит от вызова update.

**Общий update gate:** routine 0x0042DC18 вызывает и очередь 0x0042EE65, и active-Behaviour update 0x0042E62E только в фазе +0x314 == 5 и при +0x304 != 0. Поэтому закрытый gate может задержать как повторную активацию из очереди, так и обработку истечения времени. Cleanup path 0x0042E1DA сам сбрасывает +0x304.

**Следствие для проверки бага:** даже обычное попадание без нового Critical Hit Behaviour может не получить усиление, если до него активный Critical A уже был восстановлен state-transition или cleanup path, либо его срок действия истёк. Для каждого тестового попадания необходимо знать не только critical-roll outcome, но и предшествующие переходы +0x314, gate +0x304, active descriptor +0x2EC и deadline +0x2F4.

**Ограничение:** прямые callsites функции восстановления перечислены полностью для текущего образца по статическому поиску call 0x0042E701. Это не доказывает, что поле +0x31C не меняется другими функциями напрямую; отдельные writes к +0x31C и object-copy/initialization paths требуют самостоятельной классификации.