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
6. Дополнительный Support Behavior Type ID 11 после расчёта может влиять на дальнейшую обработку; его назначение не установлено.
7. Точное округление float → integer в helper 0x00535370 и порядок применения результата к HP.

## 12. Сопоставление с zzdocs

Формула zzdocs по структуре совпадает с машинным кодом оригинального EXE. Следовательно, её можно перевести из статуса внешней гипотезы в **подтверждённую формулу оригинала** с оговорками по именам отдельных modifier IDs и anti-pirate механизму.

Источник zzdocs: https://helco.github.io/zzdocs/internal/Spell%20Damage/  
Связанный код zzio: zzio/db/SpellRow.cs, zzio/db/FairyRow.cs.  
zzio предоставляет данные и выбор заклинаний, но в просмотренном срезе не содержит этого боевого расчёта; формула подтверждена именно оригинальным EXE.


## 13. Дополнительный Behavior Type ID 11 в основном damage path

**Новый этап исследования:** 2027-01-01.  
**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.  
**Метод:** дизассемблирование полного `.text` через GNU objdump (PE32/i386), поиск прямых call sites `0x0043A82B` и анализ caller/callee контекста.

### 13.1. Вызов Type ID 11 внутри основной функции расчёта

В функции `0x004497C5`, после формирования и первичного преобразования целочисленного результата урона (участок `0x004499E5–0x004499EB`), выполняется дополнительный lookup:

- `0x00449A31–0x00449A35`: передаётся Behavior Type ID `0x0B` (11);
- вызывается общий helper `0x0043A82B`;
- helper получает Behavior record через цепочку `0x00449AB9` → `0x004064A4` → `0x004946F7`;
- `0x004946F7` читает FBS Spell column 13, проверяет индекс Support Behavior и возвращает запись из runtime table `0x005FF1B8`;
- `0x0043A82B` сравнивает запрошенный Type ID с DWORD `[record+0x04]` и при совпадении возвращает float `[record+0x1C]`; иначе возвращает переданное значение по умолчанию (здесь 0.0).

Следовательно, Type ID 11 — это **тип записи Support Behavior**, а не индекс записи Spell.Behavior/FBS03. Это различие обязательно сохранять.

### 13.2. Что делает полученное значение

Если lookup Type ID 11 возвращает 0.0, ветвь пропускается. Если значение не равно нулю, код:

1. читает уже рассчитанный целочисленный результат `[result+0x00]`;
2. меняет его знак;
3. преобразует в float;
4. умножает на float, возвращённый Type ID 11;
5. снова преобразует результат в integer через `0x00535370`;
6. передаёт его в `0x0042F6CA`.

Функция `0x0042F6CA` проверяет объект по `[context+0x284]` и byte flag `[context+0x303]`; только при ненулевом объекте и установленном флаге вызывает `0x00439643`, применяющую переданное изменение HP. То есть Type ID 11 не просто меняет локальную переменную формулы: он запускает отдельное условное применение рассчитанной доли урона к HP.

**Ограничение интерпретации:** по одной арифметике нельзя назвать это «+N% к урону активного заклинания». Код подтверждает умножение целочисленного damage result на float из Support Behavior record и отдельный HP side effect. Точное назначение эффекта, объект-получатель и игровое условие доступности side effect ещё не установлены.

### 13.3. Соседний, но отдельный Type ID 6

В вызывающей функции `0x0043A4B6`, после основного расчёта и вызова `0x0042E263`, есть независимая проверка `[record+0x04] == 6` по адресу `0x0043A5D5`. При совпадении float `[record+0x1C]` складывается с числовым результатом урона, после чего результат передаётся дальше.

Это арифметически **сложение**, а не умножение на процент. Пока не доказано, какой именно объект/record находится в `[ebx+0x4C]`, поэтому нельзя считать Type ID 6 модификатором активного заклинания или отождествлять его с Critical A index 6.

### 13.4. Значение для текущего исследования

Найденный Type ID 11 — конкретный кандидат на процентоподобную добавочную составляющую урона, потому что его float-параметр умножается на уже вычисленный integer damage. Но наблюдаемая ветвь выполняет отдельное применение HP, а не очевидное изменение основного `[result+0x00]`. Поэтому текущий вывод ограничен:

- **Подтверждено:** Type ID 11 извлекается из Support Behavior record в основном damage function; его ненулевое значение масштабирует рассчитанный урон и может вызвать дополнительное применение HP через `0x42F6CA` → `0x439643`.
- **Не подтверждено:** что это именно пользовательский эффект «процент больше урона на активном заклинании», а не иной дополнительный/условный эффект.
- **Не подтверждено:** фактические значения Type ID 11 для конкретных Spell records и то, являются ли они долями вроде 0.2/0.5/1.0.
- **Не подтверждено:** что отдельная ветвь Type ID 6 в caller относится к тому же эффекту или к активному заклинанию.

### 13.5. Следующие проверки

1. Получить raw `fb0x03.fbs` конкретной версии игры и зафиксировать SHA-256; в проверенных материалах репозитория raw FBS03 отсутствует.
2. Для Spell records сопоставить column 13 (Behavior index) с runtime Support Behavior records, затем отдельно проверить Type ID и float `+0x1C`; не смешивать индекс и тип.
3. Проследить, что именно передаётся в `0x42F6CA` как context, и доказать объект-получатель по цепочке `[context+0x284]` / `[context+0x303]`.
4. Сопоставить Type ID 11 с пользовательским crosswalk `spell_behavior_index_map.xlsx`, но не считать текстовое описание crosswalk доказательством назначения EXE.
5. Проследить downstream применение основного `[result+0x00]` и определить, складывается ли отдельный Type ID 11 side effect с основным уроном, заменяет его или имеет независимую цель.

До этих проверок Type ID 11 следует обозначать как **процентоподобный дополнительный damage path с условным HP side effect**, а не как установленный процентный бонус активного заклинания.

## 14. Разделение двух Support Behavior lookup и связь с активным заклинанием

**Этап исследования:** 2027-01-01. **Образец:** оригинальный `zanthp.exe` и SHA-256 из заголовка.

В основном расчёте `0x004497C5` два Support Behavior lookup выполняются из разных контекстов:
- Type ID 5: вызов `0x0043A82B` по VA `0x00449875–0x00449879`; перед вызовом в ECX загружается аргумент функции `[EBP+0x0C]`.
- Type ID 1: вызов `0x0043A82B` по VA `0x0044988A–0x0044988C`; перед вызовом в ECX загружается `[EBP-0x08]`, ранее полученный как `[arg3+0x280]` по VA `0x004497DB`.

Caller `0x0043A4B6` передаёт в `0x004497C5`: arg1 = `[caller+0x04]`; arg2 = caller context pointer; arg3 = объект из массива `[manager+0x10][arg1]`; arg4 = адрес результата `[caller+0x44]`; ECX = `[caller+0x0C]`.

Таким образом, Type ID 5 и Type ID 1 извлекаются не из одного и того же указателя: Type 5 lookup использует caller context, а Type 1 lookup — объект, полученный через arg3+0x280. Это сужает задачу: для определения активного/поддерживающего источника нужно восстановить семантику caller context и объекта arg3, а не только названия множителей из внешней формулы.

### Сопоставление с пользовательской картой Support P

В доступной пользовательской книге `spell_behavior_index_map.xlsx` записи Support P `0x05–0x09` описаны как 20/40/60/80/100% дополнительного урона на каждый удар. Записи `0x0A–0x0E` отдельно описаны как 20/40/60/80/100% дополнительного урона при критическом ударе. Это полезный crosswalk, но не raw FBS03 и не доказывает, какой Type ID записан в каждой строке. Индексы `0x05–0x09` — Behavior indices; Type IDs 1 и 5 — поле внутри runtime Behavior record. Нельзя отождествлять index 5 с Type ID 5 только по совпадению числа.

**Рабочая гипотеза:** постоянный бонус урона на каждом ударе может проходить через один из двух Support Behavior lookup основного расчёта, вероятнее всего через ветвь Type ID 5, которую отчёт формулы предварительно связывает с SupportAttackF. Это не доказано: соответствие FBS03 indices `0x05–0x09` Type ID 5 и их float values требует raw resource или другого прямого evidence.

### Следующие проверки
1. Установить семантику двух входных контекстов Type ID 5/1 через constructors, writers и call chain.
2. Найти записи Support P `0x05–0x09` в raw FBS03 и прочитать их Behavior index, Type ID и float value.
3. Проверить, меняет ли Type ID 5 только основной multiplier либо его эффект дополнительно проходит через status dispatcher.
4. Отдельно исследовать `0x0A–0x0E` (critical-hit-only) и не смешивать его с бонусом на каждый удар.
5. Оставить Type ID 11 отдельным кандидатом до определения его реального FBS03 mapping и HP side-effect target.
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

Support P index 46 is initialized at `0x005FF9A0` with Type ID 11 and float value 1.0. In `0x004497C5`, Type ID 11 is queried after the main integer damage result is available. The code negates that result, multiplies it by the Type ID 11 factor, converts it to integer, then calls `0x0042F6CA`. That function conditionally passes the value to HP update routine `0x00439643` for the object at `[context+0x284]` when `[context+0x303]` is set.

This matches the user crosswalk description for Support P index 46: restoring HP corresponding to damage dealt. Therefore the earlier §13 label «percentage-like additional damage path» is superseded: Type ID 11 is the conditional life-steal/healing path, not the +damage-per-hit modifier.

Support P index 47 is initialized as Type ID 12 with float 0.5, consistent with the separate reflect-damage entry in the user crosswalk. This further confirms that the Type ID number must not be confused with the Support P index number.

### 17.5. Address conflict requiring correction elsewhere

In the current original sample and all four supplied modified samples, the 91-byte function body at VA `0x0049ACE2` is identical. Its disassembly is a constructor for a 0x2C-byte Support Behavior record: it copies the Type ID and float fields and initializes the record object. This conflicts with an earlier project note that identified VA `0x0049ACE2` as the original regeneration handler. Do not use that address as a regeneration handler without revalidating the earlier trace; the current evidence identifies it as the Support Behavior record constructor in all five checked samples.

### 17.6. Evidence boundary

- **Confirmed statically:** table base/count/stride; getter's Spell column 13 index path; Type IDs and float values for Support P 5–9, 10–14, 46 and 47; Type ID 5 integration into the main formula; Type ID 11 conditional HP update path.
- **Not yet confirmed dynamically:** in-game damage values for each index, rounding at every level/base-damage combination, and exact runtime object identity at `[context+0x284]`.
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
## 20. Разграничение Support Behaviour и Attack/Critical Hit Behaviour

**Коррекция предмета исследования (2027-01-01).** Предыдущие §§14–19 и EXE-F-014–020 описывают Support Behaviour и не являются исследованием целевого эффекта Attack Behaviour `Critical Hit - 20–100% more damage`. Их результаты по Support P нельзя использовать как доказательство реализации целевого Attack Behaviour.

В оригинальном EXE используются отдельные таблицы и getter-функции:
- Support Behaviour: getter `0x004946F7`, 55 записей; это отдельная система поддержки.
- Critical Hit / Attack Behaviour: getter `0x004946C4`, 43 записи (индексы `0x00–0x2A`). Именно к этой таблице относятся записи Critical A `0x01–0x05`, исследованные в [critical-a-01-05-missing-effect-handler-investigation.md](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md).

### 20.1. Уже подтверждённый Attack Behaviour путь

По журналу Critical A `0x01–0x05` для оригинального `zanthp.exe` (SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`) статически установлено:

- Getter `0x004946C4` возвращает запись из таблицы по base `0x005FEA50`, stride `0x2C`.
- Инициализатор `0x00499C13` вызывает конструктор `0x00499B7E` для пяти записей `0x01–0x05`.
- У всех пяти записей `[record+0x04] = 1`; `[record+0x1C]` содержит соответственно `1.2`, `1.4`, `1.6`, `1.8`, `2.0`; `[record+0x20] = 5000`.
- Critical A record pointer передаётся из результата атаки через `0x0042E384` в status list, создаваемый `0x0042EE23`.
- Consumer `0x0042EE65` dispatch-ит по `[record+0x04]`; Type ID 1 path `0x0042EEE0–0x0042EF01` сохраняет прежний `[ESI+0x31C]` и умножает его на `[record+0x1C]`.
- Временная граница формируется в `0x0042E384` как `EBX + [record+0x20]`; `0x0042E62E` проверяет истечение, а `0x0042E701` восстанавливает прежний множитель.

Это подтверждённая статическая цепочка Attack/Critical Hit Behaviour. Она не использует Support P indices `0x05–0x09` и не должна описываться через Support Type ID 5.

### 20.2. Что остаётся открытым именно для Attack Behaviour

Наличие и действие общего обработчика Type ID 1 статически подтверждены. Не закрыты runtime-достижимость ветки для каждого эффекта, точный смысл state/flags `[ESI+0x314]`, `[ESI+0x303]`, `[ESI+0x304]`, `[ESI+0x2DC]`, а также соответствие времени `5000` реальным пяти секундам в игровом clock domain. Поле `[record+0x24]` для пяти записей также пока не имеет установленной семантики.

Отдельно следует проверить индексы `0x01–0x04`, явно обозначенные пользователем как целевой диапазон, и не предполагать без проверки, что пятая запись `0x05` обязательно входит в ту же требуемую группу. Существующий журнал исследовал все пять записей `0x01–0x05`.

### 20.3. Support Behaviour findings remain separate

Результаты §§7–19 о Support Behaviour могут оставаться полезными для общей формулы урона и соседних механик, но они не отвечают на вопрос о Attack Behaviour `Critical Hit - 20–100% more damage`. В частности, Support P `0x0A–0x0E` (Type ID 7) — отдельная support-ветка критического урона; её нельзя отождествлять с Critical A / Attack Behaviour `0x01–0x05`.

## 21. Attack/Critical Hit Behaviour: применение временного множителя получаемого урона

Этот раздел обобщает подтверждённую статическую механику из [журнала Critical A 0x01–0x05](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md). Он описывает отдельную систему Attack/Critical Hit Behaviour и **не относится** к Support Behaviour multiplier-ам §§7–19.

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.

### 21.1. Таблица Critical Hit / Attack Behaviour

- Getter: `0x004946C4`.
- Таблица: base `0x005FEA50`, stride `0x2C`, 43 записи (`0x00–0x2A`).
- Записи Critical A `0x01–0x05` инициализируются через `0x00499C13` / `0x00499B7E`.
- Для всех пяти записей `[record+0x04] = 1`, `[record+0x20] = 5000`; `[record+0x1C]` равно соответственно `1.2, 1.4, 1.6, 1.8, 2.0`.
- Значения соответствуют множителям +20%, +40%, +60%, +80%, +100%. Целевой диапазон пользователя — индексы `0x01–0x04`; индекс `0x05` исследован как соседняя запись, но не должен автоматически включаться в целевую группу.

Это другая таблица, чем Support Behaviour: getter Support Behaviour — `0x004946F7`, таблица содержит 55 записей и имеет другой base. Нельзя смешивать их индексы, Type IDs или назначение.

### 21.2. Регистрация эффекта из результата попадания

Основной caller прямого hit path — `0x0043A4B6`. Он выбирает target receiver из target pointer table `[manager+0xCEC]+0x10[index]`, передаёт тот же receiver в `0x004497C5` и затем в `0x0042E384`.

В `0x004497C5` при прохождении определённой ветви (локальный `BL != 0`) выполняется lookup property ID `0x0D` у target receiver через `0x004946A5` / `0x004946C4`. Если значение допустимо как индекс Critical Hit / Attack Behaviour table, указатель на запись помещается в `result+0x08`.

**Важное ограничение интерпретации:** `0x004946A5` и `0x004946C4` используют общий механизм доступа к коллекции свойств объекта. В этих getter-ах не обнаружено доказательства, что property ID `0x0D` принадлежит Support Behaviour. Поэтому его категория/игровое название пока не установлены. Подтверждено только то, что значение property ID `0x0D` target receiver используется здесь как индекс записи Critical A. Значение локального `BL` и полная семантика условий его установки также остаются открытыми.

Если `BL == 0`, property ID `0x0D` отсутствует или его значение вне диапазона таблицы, `result+0x08` остаётся нулевым; registration block в `0x0042E384` не получает указатель Critical A.

### 21.3. Условия регистрации и отдельные gates

Даже при ненулевом `result+0x08` регистрация на текущем receiver требует прохождения дополнительных условий в `0x0042E384`:

- `[receiver+0x314] == 5`;
- локальный запретительный flag остаётся нулевым; он устанавливается при сочетании ненулевого Support Type ID 12 и `result+0x10 != 0`;
- если Support component `[receiver+0x280]` существует, Support Type ID 10 не должен возвращать 0.

Последние два условия действительно используют Support Behaviour component, но это **отдельные registration gates**. Они не доказывают, что property ID `0x0D`, прочитанный в `0x004497C5`, сам является Support Behaviour property.

От регистрации нужно отличать две другие проверки:
- `[receiver+0x303] != 0` — gate самого прямого HP update в `0x0042E384`; при нуле пропускается всё прямое изменение HP, а не только Critical A multiplier.
- `[receiver+0x304] != 0` — gate обработки очереди эффектов в update path `0x0042DC18`; запись может быть создана при нуле, но не будет dispatch-иться до открытия gate.

### 21.4. Применение множителя к последующим изменениям HP

При успешной регистрации:
1. Предыдущий множитель восстанавливается через `0x0042E701`.
2. Запись эффекта добавляется в status list через `0x0042EE23`.
3. Queue consumer `0x0042EE65` dispatch-ит запись по `[record+0x04]`.
4. Для Type ID 1 участок `0x0042EEE0–0x0042EF01` сохраняет старое `[receiver+0x31C]` в `[receiver+0x2F8]` и умножает `[receiver+0x31C]` на `[record+0x1C]`.
5. По истечении эффекта `0x0042E62E` / `0x0042E701` восстанавливают предыдущее значение.

Queue entry получает временную задержку `250` единиц от переданного clock value; record duration `[record+0x20] = 5000` используется при расчёте expiry. Интерпретация этих значений именно как миллисекунд/250 мс и 5 секунд остаётся вероятной, но не доказанной до трассировки источника игрового clock.

В прямом hit handler `0x0042E384` signed HP delta умножается на `[receiver+0x31C]` до передачи в `0x00439643`. Следовательно, Critical A не увеличивает урон того попадания, которое его активировало: запись ставится в очередь, а множитель применяется позднее к последующим изменениям HP на этом receiver.

### 21.5. Граница действия: не все HP paths используют этот множитель

Подтверждённый путь `0x0043A4B6 → 0x004497C5 → 0x0042E384 → 0x00439643` применяет `+0x31C` при `+0x303 != 0`.

Однако в EXE имеются отдельные periodic/status/generic HP paths, которые вызывают `0x00439643` напрямую, не проходя через умножение на `+0x31C` (среди исследованных call sites: `0x0042ECAC`, `0x0042ED0C`, `0x0042EDAC` и отдельные ветви рядом с `0x0042EDF9`, `0x0042EE12`, `0x0042EFDA`, `0x0042F6CA`). Поэтому нельзя обобщать Critical A как глобальный множитель любого изменения HP. Для конкретного активного заклинания необходимо установить его фактический caller/HP path.

### 21.6. Что подтверждено и что остаётся открытым

**Подтверждено статически:**
- отдельная Critical Hit / Attack Behaviour table и пять записей Critical A с множителями 1.2–2.0;
- использование property ID `0x0D` target receiver как индекса Critical A record при успешной ветви `BL`;
- status-list registration, Type ID 1 consumer, сохранение/изменение/восстановление `+0x31C`;
- применение `+0x31C` к signed HP delta в прямом hit handler;
- независимые registration, HP-update и queue-dispatch gates.

**Не установлено:**
- точная категория и игровое имя property ID `0x0D`;
- точный смысл `BL` и условия, при которых он устанавливается;
- почему конкретный игровой сценарий может не проходить одну из registration gates;
- runtime-достижимость и фактическое время эффекта для каждого индекса;
- какие конкретно семейства активных заклинаний используют прямой hit path, а какие обходят его через отдельные HP handlers.

Для дальнейшего исследования использовать журнал Critical A как подробную хронологию дизассемблирования. Этот раздел — сводка подтверждённой механики, а не доказательство runtime-поведения каждого заклинания и не описание реализованной модификации.


## 22. Общая инфраструктура регистрации и обработки эффектов при попадании

Этот раздел переносит в профильное описание механики общие выводы из журналов Critical A и Soul Thief. Он описывает уже исследованную инфраструктуру оригинального EXE, а не утверждает, что каждое заклинание или каждый Attack Behaviour обязательно проходит через один и тот же путь.

**Образец:** оригинальный `zanthp.exe`, SHA-256 `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.

### 22.1. Общий прямой hit path

Для исследованного прямого попадания установлена следующая последовательность:

```text
0x0043A4B6 — выбор receiver
    ↓
0x004497C5 — расчёт hit result
    ↓
result structure
    ├─ +0x00: signed HP delta
    ├─ +0x08: pointer на Attack/Critical Hit Behaviour record (если получен)
    ├─ +0x0C: дополнительное значение
    └─ +0x11: установленный byte flag
    ↓
0x0042E263 — отдельная обработка/учёт результата
    ↓
0x0042E384 — применение результата к receiver
```

В `0x0043A4B6` receiver выбирается через manager pointer `owner+0xCEC`, затем через его member `+0x10` и переданный индекс. Тот же receiver передаётся в расчёт и последующую обработку результата. Поэтому выбор получателя — отдельная часть механизма, которую нельзя выводить только из того, какой объект является caster или целью визуально.

В `0x004497C5` при выполнении локальной ветви `BL != 0` выполняется lookup property ID `0x0D` у выбранного receiver. Getter `0x004946C4` трактует значение этого свойства как **индекс Attack/Critical Hit Behaviour table**, а не как Type ID. Полученный record pointer записывается в `result+0x08`. Точное игровое значение property ID `0x0D` и смысл условия `BL` пока не установлены.

### 22.2. Условия регистрации status-list entry

В `0x0042E384` указатель из `result+0x08` может быть передан в `0x0042EE23`, создающую запись в списке `receiver+0x29C`. Это не безусловная операция: для исследованного hit path установлены независимые проверки:

- `receiver+0x314 == 5`;
- локальный запретительный gate, связанный с Support Type ID 12 и `result+0x10`;
- при наличии Support component `receiver+0x280` значение Support Type ID 10 не должно быть нулевым.

Эти условия относятся к регистрации эффекта. Их нельзя смешивать с двумя другими gate-ами:
- `receiver+0x303 != 0` разрешает прямое изменение HP в этом handler-е;
- `receiver+0x304 != 0` разрешает обработку очереди status entries в update path.

Следовательно, отсутствие временного эффекта не обязательно означает отсутствие самого попадания или его HP delta: регистрация эффекта, изменение HP и последующая обработка очереди — отдельные этапы.

### 22.3. Общий status-list producer и consumer

У `0x0042EE23` обнаружены как минимум два прямых caller-а:

1. `0x0042E384` — producer, связанный с результатом боевого попадания.
2. `0x004BE7D0` (call site `0x004BE84F`) — отдельный путь разрешения Behavior record из внешнего контекста и добавления записи в тот же status list.

Поэтому `0x0042EE23` — общий механизм добавления status-list entries, но не уникальный «регистратор критического удара». Само наличие записи в списке также не доказывает, что её обработчик уже был выполнен.

Основной consumer — `0x0042EE65`, вызываемый из update routine `0x0042DC18`. Для исследованного combatant path перед dispatch проверяются `[object+0x314] == 5` и `[object+0x304] != 0`. Consumer проходит по списку `[object+0x29C]`, читает Behavior record pointer из entry `+0x08` и выбирает ветвь по внутреннему Type ID записи через jump table около `0x0042F2DC`. Проверяемый диапазон Type ID — 1–21.

Это общий dispatch по Type ID. Конкретное поведение определяется отдельной ветвью обработчика; нельзя переносить семантику Type ID 1 на остальные Type ID без разбора соответствующей ветви.

### 22.4. Пример обработчика и временного состояния: Type ID 1

Для исследованного Attack/Critical Hit Behaviour Type ID 1 подтверждено:

1. сохранение текущего `object+0x31C` в `object+0x2F8`;
2. умножение `object+0x31C` на float `record+0x1C`;
3. использование изменённого `+0x31C` в прямом HP path `0x0042E384`;
4. восстановление прежнего значения через `0x0042E701` при expiry/restore path.

Запись Critical A содержит duration field `record+0x20 = 5000`; queue entry использует значение `250` для временного планирования. Интерпретация этих величин как миллисекунд и соответствия 5000 пяти секундам подтверждается структурой кода и назначением полей, но точная шкала clock должна оцениваться с учётом источника времени. Само применение нового множителя происходит после регистрации и обработки очереди, а не задним числом к удару, который создал entry.

### 22.5. Изменение HP и границы общего механизма

В прямом hit handler `0x0042E384` signed HP delta умножается на `object+0x31C` (при `+0x303 != 0)) и передаётся в `0x00439643`. Но `0x00439643` вызывается и из других periodic/status/generic paths напрямую. Следовательно, `+0x31C` не является универсальным глобальным модификатором любого изменения HP.

Для анализа конкретного эффекта необходимо отдельно установить:
- какой producer создаёт его запись;
- на каком объекте выполняется регистрация;
- какой Type ID попадает в status list;
- какая ветвь consumer-а обрабатывает этот Type ID;
- какие HP paths используют изменённое состояние;
- как и когда состояние снимается.

### 22.6. Подтверждённое и открытое

**Подтверждено статически для исследованных путей:**
- структура прямого hit result и передача результата в post-hit consumers;
- lookup Attack Behaviour property ID `0x0D` у выбранного receiver;
- producer status-list entries через `0x0042EE23` как минимум из двух caller paths;
- consumer `0x0042EE65`, его очередь `object+0x29C`, dispatch по Type ID и gates update path;
- конкретная реализация Type ID 1 с временным множителем `+0x31C` и restore path;
- отдельность registration gate, direct HP gate и queue-dispatch gate.

**Не установлено как универсальное правило:**
- что все эффекты заклинаний используют этот status list;
- что все Attack Behaviour records создаются через прямой hit path;
- что каждый Type ID 1–21 имеет рабочую игровую реализацию;
- что все прямые, периодические и отражённые изменения HP проходят через один multiplier path;
- что каждый Spell Effect ID напрямую соответствует одному Attack Behaviour index или одному Type ID.

Подробная хронология дизассемблирования, call-site analysis, errata и проверки lifecycle fields остаётся в [журнале Critical A 0x01–0x05](../../../logs/exe-analysis/critical-a-01-05-missing-effect-handler-investigation.md). Исследование Soul Thief остаётся отдельным журналом и не считается завершённым этим общим описанием.


### 22.7. Status-queue entry: allocation, insertion, dispatch and removal

Дополнительное исследование оригинального EXE уточнило структуру общей очереди Behavior entries:

- producer 0x0042EE23 выделяет entry размером 0x18 bytes;
- entry+0x08 содержит pointer на Behavior record;
- entry+0x10 используется consumer-ом как due-time field;
- entry+0x14 получает третий аргумент producer-а; его семантика пока не установлена;
- entry+0x00/+0x04 используются как link fields, entry+0x0C инициализируется нулём;
- 0x0042F7D5 добавляет entry в конец двусвязного списка object+0x29C;
- 0x0042EE65 выбирает entry, сравнивает entry+0x10 с текущим временем и dispatch-ит record по Type ID;
- общий выход 0x0042F2C5 вызывает 0x0055B34C, который выполняет unlink обработанной entry из списка, после чего consumer продолжает цикл.

У 0x0042EE23 подтверждены как минимум два прямых producer paths:
1. 0x0042E384 — очередь, связанная с прямым hit-result path; в исследованном caller-е due-time argument формируется как base value + 0xFA.
2. 0x004BE84F — отдельный Behavior-record path; record pointer получается через 0x00494896, а значения остальных аргументов поступают из descriptor context. Не следует автоматически считать second producer time argument тем же clock value, что и в прямом hit path.

**Allocation failure:** если 0x00533FDC возвращает null, 0x0042EE23 всё равно передаёт null в 0x0042F7D5. Append helper не проверяет node pointer перед обращением к link fields. Статически это означает отсутствие корректной защиты от allocation failure и путь к null dereference; runtime-проявление не проверялось.

Эта структура подтверждает, что status list — общая очередь Behavior records с отдельными producer, append, consumer, dispatch и unlink этапами. Она не доказывает, что все spell effects или все Attack Behaviour records используют именно эту очередь.


### 22.8. Type ID 13: дополнительное применение damage к owner/source object

В оригинальном EXE Type ID 13 в dispatcher устанавливает byte receiver+0x301 = 1. В общем hit application path 0x0043A4B6 после основного вызова 0x0042E384 проверяется этот byte. Если он ненулевой, 0x0042E384 вызывается повторно:
- первый вызов применяет signed damage delta к выбранному receiver;
- второй вызов применяет тот же delta к owner/source object, передавая первоначальный receiver как противоположную сторону вызова.

Restore switch 0x0042E701 для Type ID 13 очищает receiver+0x301.

Следовательно, Type ID 13 включает дополнительное применение того же damage delta к owner/source object. Это может выглядеть как отражение/возврат урона, но точное игровое название не выводится только из кода.

Не доказано, что Spell Effect variable 0x27 Soul Thief создаёт Attack Behaviour Type ID 13: одинаковое числовое значение разных identifier namespaces не является доказательством соответствия. Для Soul Thief ещё требуется проследить запись от Spell Effect 0x27 до Behavior record и receiver, на котором выставляется +0x301.


### 22.9. Разделение queue due time и active effect expiry

В прямом hit-result producer 0x0042E384 использует два независимых времени:

- queue entry due time: base time + 0xFA (250 единиц);
- active effect expiry: combatant+0x2F4 = base time + record+0x20, если record+0x18 не равен 2 или 3.

Consumer 0x0042EE65 проверяет due time entry+0x10. После применения entry общий update path 0x0042DC18 вызывает 0x0042E62E, который проверяет active record и expiry timestamp +0x2F4, выполняет per-Type-ID update actions или вызывает restore 0x0042E701.

Для record+0x18 == 2 или 3 обычная установка +0x2F4 пропускается, а expiry handler вызывает restore по отдельной ветви. Type ID 10 дополнительно устанавливает state timer combatant+0x310 = queue due time + record+0x20; это отдельное поле, не тождественное +0x2F4.

Следовательно, queue activation delay и duration active effect — разные стадии и разные time fields. Их единицы и точная шкала должны интерпретироваться относительно clock source конкретного caller-а.


### 22.10. Type IDs 17–21: shared component-state transitions

Type IDs 17–21 form a shared state-transition family rather than five independent HP damage handlers. They query Support Behaviour Type IDs, compare the returned float values, call cleanup helper 0x0042F4C0, then set one of masks 1–5 in component+0x68 via 0x00439563. The lookups pass fallback 1.0, and the relevant Support records also have +0x1C = 1.0; therefore the zero comparisons do not by themselves prove presence-based immunity gates. Type IDs 20–21 perform the corresponding setup through helper functions 0x0042F330 and 0x0042F3BB; Type ID 19 uses 0x0042F404.

0x0042F4C0 normalizes the previous component state before the new mask is applied. States 3 and 4 apply multiplicative modifiers with matching inverse cleanup:
- state 3: Support fields +0xD0/+0xCC/+0xC8 ×0.7; cleanup ×1.4285714;
- state 4: [combatant+0x58]+0x2C and Support +0xD0 ×0.5; cleanup ×2.0.
State 5 clears combatant flags +0x2FC/+0x2FD and its cleanup does not restore them to 1. The exact gameplay names of states 1–5 and the associated Support Behaviour conditions remain unverified.


### 22.12. Support Type ID 12: scaled secondary damage application

Внутри 0x0042E384 Support Behaviour Type ID 12 запрашивается через 0x0043A82B с fallback 0. Parameter 0.5 возвращается только если record найден и helper проходит associated counter gate (либо property ID 7 == 5); при нулевом counter и property ID 7 != 5 возвращается fallback 0. Если lookup возвращает ненулевой parameter и byte result+0x10 ненулевой, функция:
- берёт signed damage delta из result+0x00;
- умножает его на Support Type ID 12 parameter;
- преобразует результат через 0x00535370;
- рекурсивно вызывает 0x0042E384 для связанного owner/source object.

Это отдельный secondary damage path от Attack Behaviour Type ID 13. Support index 47 (0x2F) — единственная запись с Support Type ID 12; её parameter равен 0.5, embedded string — “Reflect damage”. При успешном lookup Support Type ID 12 применяет 50% signed damage delta к owner/source object. Важная деталь: этот путь одновременно обходит обычную регистрацию текущего Behavior record в status queue для данного hit result. Attack Type ID 13 через receiver+0x301 повторно применяет исходный delta после основного hit result.

В стандартном hit path result+0x10 инициализируется в 1 функцией 0x0042F8AB и не изменяется в просмотренных 0x004497C5/0x0042E263. Однако ненулевой parameter зависит также от counter gate внутри 0x0043A82B. При одновременной активации Support Reflect и Attack Type ID 13 оба механизма могут инициировать дополнительные применения к owner/source object; фактическое runtime-сочетание пока не проверено. Точное имя Support Type ID 12 остаётся открытым.


### 22.13. Support Type IDs 10–12 in hit processing

- Support index 45 / Type ID 10 ("Critical hits have no effect") has parameter +0x1C = 0. The lookup in 0x0042E384 uses fallback 1.0. The branch is blocked only when 0x0043A82B returns the record parameter; if the record is absent or its counter gate is not passed (property ID 7 != 5 and counter is zero), fallback 1.0 is returned and the branch proceeds.
- Support index 46 / Type ID 11 has parameter 1.0. In 0x004497C5, negative damage delta is negated, multiplied by this parameter and sent to 0x0042F6CA for the owner object, producing a heal through the HP-like component updater when owner+0x303 permits it. The transfer occurs only when the Support lookup returns 1.0; its fallback is 0 and it is subject to the associated counter gate in 0x0043A82B.
- Support index 47 / Type ID 12 has parameter 0.5 and performs the separate 50% Reflect damage path described in §22.12 only when the lookup returns that parameter; fallback 0 and the associated counter gate can suppress it.

These are distinct from Attack/Critical Hit Behaviour Type ID 13, which uses receiver+0x301 to apply the original damage delta to owner/source. Do not merge the Support Type ID 11 transfer-to-heal path, Support Type ID 12 reflect path and Attack Type ID 13 secondary application into one mechanic.
