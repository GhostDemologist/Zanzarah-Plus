# Random Fairy Selection — группы фей, уровни и выбор заклинаний

> **Источник zzdocs:** [Random Fairy Selection](https://helco.github.io/zzdocs/internal/randomFairySelection/), дата обращения 2026-12-29.  
> **Источник zzio:** `zzre/game/StdFairyId.cs`, `zzre/game/StdSpellId.cs`, `zzre/game/systems/npc/NPCScript.cs`, commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Статус:** внешний референс и алгоритм zzio; не подтверждённая реконструкция оригинального EXE.

## 1. Назначение

zzdocs описывает две ситуации случайного выбора фей:
- встречи с дикими феями;
- некоторые NPC.

Группы используются в скриптовой команде `W` (`defaultWizform`) и как четвёртый параметр NpcAttackPosition trigger. Указанная в тексте документации цифра 33 не согласуется с таблицей: в ней присутствуют ID 0–33, то есть 34 записи. Массив `AttackGroups` в zzio также содержит 34 элемента.

## 2. AttackGroups

В `zzre/game/StdFairyId.cs` каждый элемент задаётся парой:
- `Extra` — levelRange;
- массив `Fairies` — кандидаты выбора.

Повторяющийся FairyId означает повторный элемент массива и, следовательно, больший вес при равномерном выборе случайного индекса.

| GroupId | LevelRange | Fairy IDs (веса учитываются повторениями) |
|---:|---:|---|
| 0 | 5 | 9, 26 |
| 1 | 13 | 10, 75 |
| 2 | 36 | 57, 1, 0 |
| 3 | 24 | 50, 57 |
| 4 | 13 | 18, 10 |
| 5 | 24 | 9, 19 |
| 6 | 24 | 18, 0 |
| 7 | 13 | 23 |
| 8 | 24 | 64, 23 |
| 9 | 36 | 64, 6 |
| 10 | 42 | 6, 6, 24, 25 |
| 11 | 5 | 20, 20 |
| 12 | 13 | 62, 20 |
| 13 | 24 | 4, 21 |
| 14 | 42 | 3, 62 |
| 15 | 13 | 27, 28 |
| 16 | 24 | 27, 47 |
| 17 | 36 | 27, 47 |
| 18 | 42 | 46, 46, 27 |
| 19 | 36 | 12, 13 |
| 20 | 36 | 41, 40 |
| 21 | 42 | 54, 40 |
| 22 | 42 | 55, 55 |
| 23 | 54 | 31, 31, 32 |
| 24 | 36 | 34, 35 |
| 25 | 42 | 36, 52 |
| 26 | 24 | 15, 37 |
| 27 | 36 | 15, 37 |
| 28 | 42 | 15, 53, 69 |
| 29 | 54 | 69, 70, 29 |
| 30 | 36 | 65 |
| 31 | 42 | 65 |
| 32 | 54 | 65, 66, 29 |
| 33 | 54 | 72, 72, 73, 43 |

IDs сверяются с `StdFairyId` enum и таблицей Fairy в FBS. Не путать FairyId с порядковым номером строки: использовать CardId/EntityId и UID.

## 3. Расчёт уровня

zzdocs приводит псевдокод:

```csharp
int ampl = levelRangeId / 4;
int baseLevel = levelRangeId - ampl - 1;
int newLevel = baseLevel + rand() % ampl;
```

В zzio `StdFairyGroups.GetLevel(Random random, int levelRange)` реализовано как:
- `ampl = levelRange / 4` (целочисленное деление);
- `baseLevel = levelRange - ampl - 1`;
- `baseLevel + random.Next(ampl)`.

То есть верхняя граница исключается. Например:
- LevelRange=5 → ampl=1, base=3 → всегда level 3;
- LevelRange=13 → ampl=3, base=9 → уровни 9–11;
- LevelRange=24 → ampl=6, base=17 → уровни 17–22;
- LevelRange=36 → ampl=9, base=26 → уровни 26–34;
- LevelRange=42 → ampl=10, base=31 → уровни 31–40;
- LevelRange=54 → ampl=13, base=40 → уровни 40–52;
- LevelRange=65 → ampl=16, base=48 → уровни 48–63.

Последний пример отличается от типовых диапазонов в zzdocs; его следует проверить в коде/данных и игре. Кроме того, в таблице zzdocs для GroupId 23 указан LevelRange 54 (40–52), тогда как zzio GroupId 23 хранит Extra=65. Это существенное расхождение: не применять диапазон 40–52 к группе 23 без независимой проверки.

## 4. DeckGroups

zzio также содержит отдельные `DeckGroups`, которые не следует смешивать с AttackGroups:

| Deck group | Размер колоды (Extra) | Fairy IDs |
|---:|---:|---|
| 0 | 3 | 15, 16, 17, 20, 34, 31, 53, 3 |
| 1 | 4 | 35, 21, 17, 48, 32, 40, 4 |
| 2 | 5 | 61, 63, 17, 70, 49, 59, 64, 36, 42, 5 |

`DefaultDeck` в NPCScript вызывает GetFromDeck, затем создаёт заданное число фей. Уровень каждой феи выбирается из переданного levelRange, а не из Extra группы; Extra в DeckGroups — число фей в колоде.

## 5. Выбор заклинаний

zzdocs сообщает: сначала определяется максимальная стоимость attack/support по level rank; затем выбираются заклинания того же элемента, без учёта способностей конкретной феи, случайным образом.

### Level rank

`rank = level / 5`, целочисленное деление вниз.

| Уровень | Rank |
|---:|---:|
| 0–4 | 0 |
| 5–9 | 1 |
| 10–14 | 2 |
| 15–19 | 3 |
| 20–24 | 4 |
| 25–29 | 5 |
| 30–34 | 6 |
| 35+ | 7+ |

### Max spell cost

| Rank | Max attack cost | Max support cost |
|---:|---:|---:|
| 0 | 1 | n/a |
| 1 | 1 | n/a |
| 2 | 1 | 1 |
| 3 | 2 | 1 |
| 4 | 2 | 2 |
| 5 | 2 | 2 |
| 6 | 3 | 2 |
| 7+ | 3 | 3 |

В `zzre/game/StdSpellId.cs` `GetMaxPriceFor(level)` реализует ту же таблицу через `level / 5`.

### Совместимость SpellRow

zzio:
1. считает число непустых PriceA/PriceB/PriceC (значение не равно ZZClass.None);
2. выбирает лимит цены по Type (Type=0 attack, иначе support);
3. требует `PriceA == fairy.Class0`;
4. требует, чтобы количество требований не превышало лимит.

Это важная деталь: проверяется именно PriceA на равенство классу феи; PriceB/PriceC учитываются только в количестве. Она должна быть отдельно сопоставлена с оригиналом.

Затем `GetRandomSpellSet` разделяет подходящие заклинания на attack (Type=0) и support (Type!=0), выбирает до двух каждого типа алгоритмом частичного перемешивания массива и возвращает attack0, support0, attack1, support1.

### Применение к NPC

`NPCScript.DefaultWizform`:
- если fairyId < 0, выбирает фею через AttackGroups по groupOrSlotI;
- создаёт фею с указанным уровнем;
- читает FairyRow и Class0;
- получает случайный набор заклинаний по Class0 и уровню;
- помещает их в четыре слота.

## 6. Ключевые расхождения и поисковые цели

| Вопрос | zzdocs | zzio | Что искать/проверять в оригинале |
|---|---|---|---|
| Число attack groups | текст говорит 33, таблица 0–33 | 34 элемента | границы таблицы и допустимый group index |
| Group 23 range | 54 (40–52) | Extra=65 | константу 65 и вызов GetLevel |
| LevelRange formula | целочисленное деление на 4 | то же | деление, вычитание, rand modulo |
| Deck groups | не раскрыты в основной таблице fairy encounters | 3 массива, размеры 3/4/5 | отдельный opcode defaultDeck и массив кандидатов |
| Spell rank | level/5 | level/5 | деление уровня на 5 |
| Spell compatibility | тот же элемент и стоимость | PriceA == Class0, цена = число непустых Price* | чтение трёх Price bytes и сравнение Class0 |
| Random choice | random | random.Next + частичное перемешивание | таблицы кандидатов и генератор случайных чисел |

## 7. Первичные источники кода

- `zzre/game/StdFairyId.cs`: enum Fairy IDs, AttackGroups, DeckGroups, GetLevel, GetFromAttackGroup, GetFromDeck.
- `zzre/game/StdSpellId.cs`: GetMaxPriceFor, IsSpellCompatible, GetRandomSpellSet.
- `zzre/game/systems/npc/NPCScript.cs`: DefaultWizform и DefaultDeck.
- `zzio/db/FairyRow.cs`: Fairy.Class0 и FairyLevelData.
- `zzio/db/SpellRow.cs`: Type, PriceA/B/C, Damage, Behavior.

Все эти ссылки относятся к commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.
