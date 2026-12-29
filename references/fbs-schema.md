# FBS — схемы таблиц и семантика полей

> **Происхождение:** внешний референс zzdocs + сопоставление с реализацией zzio.  
> **zzdocs:** [FBS Basic information](https://helco.github.io/zzdocs/resources/FBS/), [Fairies](https://helco.github.io/zzdocs/resources/FBS/fb0x01/), [Strings](https://helco.github.io/zzdocs/resources/FBS/fb0x02/), [Spells](https://helco.github.io/zzdocs/resources/FBS/fb0x03/), [Items](https://helco.github.io/zzdocs/resources/FBS/fb0x04/), [NPCs](https://helco.github.io/zzdocs/resources/FBS/fb0x05/), [Dialogs](https://helco.github.io/zzdocs/resources/FBS/fb0x06/). Дата обращения: 2026-12-29.  
> **zzio:** commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Ограничение:** таблицы ниже — описание внешнего источника и его сопоставление с кодом zzio. Совместимость с конкретной версией оригинальных FBS пока требует независимой проверки.

## 1. Общая модель

Набор содержит индекс `_fb0x00.fbs` и шесть таблиц данных:

| Файл | ModuleType в zzio | Содержимое |
|---|---:|---|
| `_fb0x00.fbs` | — | Индекс имён столбцов и их числовых значений |
| `_fb0x01.fbs` | Fairy = 0 | Феи |
| `_fb0x02.fbs` | Text = 1 | Локализованные строки, кроме диалогов |
| `_fb0x03.fbs` | Spell = 2 | Заклинания |
| `_fb0x04.fbs` | Item = 3 | Предметы и скрипты использования |
| `_fb0x05.fbs` | Npc = 4 | NPC и пять типов скриптов |
| `_fb0x06.fbs` | Dialog = 5 | Диалоговые строки и ссылка на NPC |

Источник типов модуля: `zzio/db/Module.cs`. Типы — enum проекта zzio; не следует автоматически считать их значениями, хранящимися в заголовках файлов.

Общая бинарная структура описана в [fbs-format.md](fbs-format.md). Важная особенность по zzdocs: каждая строка имеет собственный массив заполненных ячеек, а UID строки не включён в индекс столбцов. Индексы столбцов в данных могут быть некорректными, тогда как порядок ячеек в конкретной базе сохраняется. Это предупреждение теперь подтверждено аудитом исходных ресурсов проекта: см. [fbs-original-resource-audit.md](fbs-original-resource-audit.md). **Все числовые позиции в таблицах FairyRow/SpellRow и т. п. ниже — позиции ячеек в массиве Row, а не гарантированные значения raw ColumnIndex.**

## 2. Fairy — `_fb0x01.fbs`

Источник: zzdocs / Fairies; реализация: `zzio/db/FairyRow.cs`.

| Индекс | Поле zzdocs | Содержание по zzdocs | Представление в FairyRow |
|---:|---|---|---|
| 0 | Mesh | Имя mesh-файла | `Mesh` — String |
| 1 | Name | Foreign key UID в Text | `Name` — `foreignText(1)` |
| 2 | Class0 | Класс феи, 0–12 | `Class0` — Integer → ZZClass |
| 3 | CardId | Общий ID карты | `CardId` |
| 4 | unknown | Всегда 0, вероятно не используется | `Unknown` |
| 5–15 (как написано в zzdocs) | Level0–Level9 | Упакованные данные требований заклинаний; диапазон индексов содержит 11 позиций при десяти именах Level0–Level9 | `Levels` использует cells[5]…cells[14] |
| 16 (zzdocs) / 15 (zzio) | Info | Foreign key UID в Text | `Info` — `foreignText(15)` |
| 17 (zzdocs) / 16 (zzio) | MHP | Базовые hit points | `MHP` |
| 18 (zzdocs) / 17 (zzio) | EvolCId | -1 или ID феи эволюции | `EvolCId` |
| 19 (zzdocs) / 18 (zzio) | EvolVar | -1 или уровень эволюции | `EvolVar` |
| 20 (zzdocs) / 19 (zzio) | MovSpeed | Базовый параметр скорости | `MovSpeed` |
| 21 (zzdocs) / 20 (zzio) | JumpPower | Базовый параметр прыжка | `JumpPower` |
| 22 (zzdocs) / 21 (zzio) | CriticalHit | Параметр критического удара | `CriticalHit` |
| 23 (zzdocs) / 22 (zzio) | Sphere | По zzdocs неизвестно | На raw position 22 ColumnIndex 48 (`Glow`) встречается у 4 строк; распределение значений не совпадает с пользовательским набором эффектов ауры |
| 24 (zzdocs) | LevelUp | Неизвестно | в zzio cells[24] = `Unknown24`; raw ColumnIndex 50 (`LevelUp`) находится здесь у 4 строк |
| 25 (zzdocs) | Voice | ID для формирования некоторых имён звуков | в zzio cells[25] = `LevelUp`; raw position 25 у всех 79 строк совпадает с «Уровневой группой»/XP-коэффициентом и имеет ColumnIndex 19 (`unknown`) |
| 26 (zzdocs) | Class1 | Неизвестный класс 0–6 | в zzio cells[26] = `WingSound`; raw ColumnIndex 19 (`unknown`) у всех строк; по наблюдению пользователя, это звук крыльев феи в бою; отдельного Class1 property нет |
| 23 (zzio) | — | — | `Glow` отсутствует в таблице zzdocs; множество значений raw position 23 точно совпадает с пользовательским набором эффектов свечения ауры (`00,03,08,09,0A,0B,0C,0D,0E,1D`), хотя у 4 строк ColumnIndex на этой позиции равен 49 (`Sphere`) |

### Существенное расхождение FairyRow

В zzdocs указаны Level0–Level9 для индексов 5–15, то есть одиннадцати позиций, а следующая колонка Info имеет индекс 16. В `FairyRow.cs` массив Levels читает только cells[5]…cells[14] (десять значений), а Info находится в cells[15]. Далее все поля до Sphere смещены на одну позицию относительно индексов zzdocs. Кроме того, zzio имеет `Glow` в cells[23], `Unknown24` в cells[24] и `WingSound` в cells[26]; zzdocs называет cells[24] LevelUp, cells[25] Voice и cells[26] Class1. Отдельного свойства `Class1` в `FairyRow` нет. При этом raw FBS01 показывает имена ColumnIndex `Class1`/`Class2` в позициях 2 и 4: в 68 строках position 2 имеет ColumnIndex 37 (`Class0`), position 4 — 7 (`Class1`); в 11 строках position 2 помечен 7 (`Class1`), position 4 — 8 (`Class2`). `FairyRow` позиционно читает position 2 как `Class0`, а position 4 как `Unknown`. Поэтому нельзя делать вывод, что Class1/Class2 отсутствуют в raw-ресурсе; их семантика и корректность ColumnIndex требуют отдельного исследования.

Это не косметическая разница: сдвиг влияет на интерпретацию данных и любые поиски полей в EXE. Возможные объяснения — ошибка индексации в zzdocs, другая ревизия схемы или отличие реального файла. Причина не установлена. Не использовать одну из схем без проверки реального `fb0x01.fbs` и raw cell dump.

**Уточнение по названиям Class0/Class1/Class2:** здесь нужно различать row-level поля и три класса требований внутри каждого упакованного `Level0–Level9`. В текущем raw FBS01 позиция 2 содержит значение элементального класса во всех 79 строках; у 68 строк её ColumnIndex — `Class0`, у первых 11 фей — `Class1`. Позиция 4 равна нулю во всех 79 строках; её ColumnIndex обозначен как `Class1` у 68 строк и `Class2` у 11. Это не доказывает наличие у каждой феи трёх отдельных row-level классов. Сопоставление `Level0` показывает, что значение позиции 2 совпадает с нибблом bits 8–11 в 78 из 79 записей; единственное отличие — Tinezard, у которой записан joker-код 13. Поэтому рабочая интерпретация: позиция 2 — основной элементальный класс феи, а различающиеся ColumnIndex первых 11 записей не следует автоматически трактовать как другую систему классов. Подробности — в аудите исходных ресурсов.

**Результат проверки raw FBS01:** в `_fb0x01.fbs` присутствует 79 строк, и в каждой ровно десять ячеек на позициях 5–14. Это соответствует Level0–Level9 в `FairyRow.Levels`; дополнительной, одиннадцатой ячейки в этом блоке нет. Поэтому прежняя гипотеза об отдельном базовом слоте как одиннадцатой записи не поддерживается данным исходным ресурсом. Диапазон 5–15 в zzdocs, вероятнее всего, содержит ошибку границы/индексации. Подробные частоты ColumnIndex и исключения приведены в [аудите исходных ресурсов](fbs-original-resource-audit.md).

**Проверка упакованных значений:** из 790 ячеек `Level0–Level9` 37 содержат `-1`, остальные 753 декодируются как обычные значения. Во всех 753 значениях bits 14–15 равны нулю; bits 12–13 образуют четыре значения 0–3. Это подтверждает двухбитный индекс раскладки/слота для данного ресурса и согласуется с `FairyLevelData.SpellSlot` в zzio, а не с трёхбитным диапазоном 12–14 из zzdocs. Распределение индекса: 0 — 223, 1 — 212, 2 — 159, 3 — 159.

### Межресурсная связь эволюции фей

Raw FBS01 подтверждает, что `EvolCId` в позиционной ячейке 17 — это `CardId.EntityId` целевой феи, а не UID её строки FBS01. В текущем наборе 38 положительных значений `EvolCId`, и все 38 разрешаются в EntityId другой записи FBS01; остальные 41 строки имеют пару `EvolCId=-1`, `EvolVar=-1`. Например, Sillia (EntityId 0) указывает на Viteria (1), Viteria (1) — на Boneria (2), Grem (3) — на Gremor (4), Aquana (7) — на Oceana (8).

`EvolVar` в position 18 совпадает с отдельной колонкой «Уровень эволюции» в `fbx0s01.csv` для 37 из 38 эволюционирующих записей. Единственное расхождение — аннотационная строка Viteria: raw FBS01 содержит 31, а целевая фея по `EvolCId=2` — Boneria; соответствующая ячейка CSV содержит текст `41`. Поэтому ресурсная связь `EvolCId → CardId.EntityId` установлена, а `EvolVar` соответствует аннотированному уровню с одним локальным дефектом/расхождением CSV.

**Наблюдение пользователя об игровой механике:** при достижении значения `EvolVar` во время боя фея превращается в целевую фею из `EvolCId`. Это описание игрового поведения; оно не получено из статического разбора бинарного FBS.

У четырёх стартовых фей (Sillia, Viteria, Boneria, Grem) raw ColumnIndex на positions 17–18 равен 19 (`unknown`), хотя тип ячеек остаётся Integer. Три из этих четырёх строк всё равно содержат корректные эволюционные ссылки. Это подтверждает, что для восстановления связи нужно использовать позицию ячейки и её значение, а не полагаться исключительно на ColumnIndex.

Эта проверка устанавливает структуру идентификаторной связи между ресурсами, но не устанавливает точный runtime-триггер эволюции в оригинальном EXE. Подробные подсчёты, примеры и ограничение анноции — в [аудите raw FBS](fbs-original-resource-audit.md#65-fbs01-evolcid-и-evolvar--cardidentityid-феи).

### Коэффициент таблицы опыта в FBS01

В raw `_fb0x01.fbs` обнаружено отдельное значение на позиции 25 каждой строки. Оно совпадает для всех 79 записей с колонкой 275 «Уровневая группа» в аннотационном `research-temp/tables/fbx0s01.csv`. В этом наборе встречаются 12 значений: 300, 320, 330, 348, 350, 360, 370, 390, 400, 410, 450 и 700.

В `zzio/db/FairyRow.cs` позиционный accessor для `row.cells[25]` назван `LevelUp`. Однако raw ColumnIndex на этой позиции равен 19 (`unknown`) во всех 79 строках. Напротив, ColumnIndex 50 (`LevelUp` в `_fb0x00.fbs`) встречается в position 24 у четырёх строк (Lana, Liana и две записи Guard/assistant). Это противоречие означает, что имя accessor-а zzio нельзя считать установленной семантикой оригинального поля. Position 25 совпадает с колонкой 275 «Уровневая группа» во всех 79 строках и содержит коэффициенты 300–700; поэтому её корректнее предварительно описывать как поле XP/«Уровневой группы», а не как LevelUp. Семантика position 24 для всех записей остаётся неустановленной: ColumnIndex 50 есть лишь у четырёх строк, у остальных 75 он равен 19 (`unknown`). Использование обеих позиций оригинальным EXE ещё предстоит проследить.

Дополнительная неоднозначность: в zzdocs `LevelUp` указан на позиции 24; raw FBS01 действительно имеет ColumnIndex 50 (`LevelUp`) на позиции 24 у четырёх строк (Lana, Liana и две Guard/assistant-записи), тогда как у остальных 75 строк там ColumnIndex 19. Значения position24 распределены как 17/18/19/-1. Position25 у всех 79 строк имеет ColumnIndex 19 и совпадает с коэффициентом из fbx0s01.csv. Поэтому accessor `FairyRow.LevelUp` в zzio, читающий position25, вероятно, имеет неверное/неподтверждённое имя относительно исходного ресурса; окончательно подтвердить семантику можно только по оригинальному EXE.

Не путать это значение с десятью упакованными полями Level0–Level9: коэффициент находится отдельно, на позиции 25.

### Упаковка Level0–Level9

zzdocs описывает 32-битное значение каждого поля:
- bits 0–3: первый класс требования;
- bits 4–7: второй класс;
- bits 8–11: третий класс;
- bits 12–14: индекс spell slot;
- bits 16–31: уровень, с которого действует запись.

В zzio это структура `FairyLevelData` в `FairyRow.cs`:
- `Class0` читает bits 8–11;
- `Class1` читает bits 4–7;
- `Class2` читает bits 0–3;
- `SpellSlot` читает bits 12–13 (2 бита);
- `StartLevel` читает bits 16–31.

В текущем raw FBS01 порядок zzio получает независимую ресурсную поддержку: в 78 из 79 записей значение row-level элементального класса (position 2) совпадает с bits 8–11 первого поля `Level0`; в оставшейся записи Tinezard используется значение 13, которое zzdocs описывает как joker-класс. Это не подтверждает runtime reader оригинального EXE, но делает порядок `Class0=bits 8–11`, `Class1=bits 4–7`, `Class2=bits 0–3` предпочтительной моделью для дальнейшего анализа.

zzdocs описывает порядок нибблов как первый класс в bits 0–3, второй в bits 4–7 и третий в bits 8–11, а индекс слота — bits 12–14. Для текущего набора данных эмпирически подтверждается двухбитный индекс bits 12–13: bits 14–15 нулевые во всех 753 непустых значениях. Значение 13 используется как joker (подходит любой класс), 0 — отсутствие требования. Точное использование этих требований оригинальным EXE пока не проверено.

В zzio также присутствуют производные преобразования параметров:
- MovSpeed: 0→0.8, 1→0.95, 2→1.1, 3→1.25, 4→1.35, затем ×0.9;
- JumpPower: 0→0.5, 1→0.8, 2→1.2, 3→1.3, 4→1.6, затем ×1.2;
- CriticalHit: 0→1.0, 1→1.15, 2→1.3, 3→1.45, 4→1.6.

Это значения/преобразования из zzio, а не доказанные формулы оригинального EXE.

## 3. Text — `_fb0x02.fbs`

Источник: zzdocs / Strings; реализация: `zzio/db/TextRow.cs`.

| Индекс | Поле | Описание |
|---:|---|---|
| 0 | Text | Локализованный текст |
| 1 | Group | Категория 0–15 |
| 2 | Define | Строковый идентификатор/описание; zzdocs предполагает, что игра его не использует |

Группы:
| Значение | Категория |
|---:|---|
| 0 | WizForm names |
| 1 | Spell names |
| 2 | Item names |
| 3 | Credits |
| 4 | Menus |
| 5 | NPC names |
| 6 | Unused |
| 7 | Scene names |
| 8 | Signs |
| 9 | Item descriptions |
| 10 | Spell descriptions |
| 11 | WizForm descriptions |
| 12 | Help |
| 13 | Dance descriptions |
| 14 | Start Dialog |
| 15 | Class Group |

zzdocs отдельно отмечает особое использование группы 3 (Credits). zzio отображает поля как `Text`, `Group`, `Define`.

## 4. Spell — `_fb0x03.fbs`

Источник: zzdocs / Spells; реализация: `zzio/db/SpellRow.cs`.

| Индекс | Поле | Содержание по zzdocs | Представление в SpellRow |
|---:|---|---|---|
| 0 | Name | Foreign key UID в Text | `Name` |
| 1 | Type | 0 attack, 1 support | `Type` |
| 2 | CardId | Общий ID карты | `CardId` |
| 3 | PriceA | Первое классовое требование | `PriceA` — Byte → ZZClass |
| 4 | PriceB | Второе требование | `PriceB` |
| 5 | PriceC | Третье требование | `PriceC` |
| 6 | Info | Foreign key UID в Text | `Info` |
| 7 | Mana | Индекс шкалы расхода маны | `Mana` |
| 8 | Loadup | Индекс скорости зарядки 0–4 | `Loadup` |
| 9 | Trajectory (ColumnIndex 40) | zzdocs называет поле unknown и отмечает, что оно всегда 0; в raw FBS03 ColumnIndex 40 встречается в 112 строках, остальные 8 имеют ColumnIndex 19 | `Trajectory` (позиционное имя по raw index) |
| 10 | MissileEffect | -1 или часть имени файла эффекта | `MissileEffect` |
| 11 | ImpactEffect | -1 или часть имени файла эффекта | `ImpactEffect` |
| 12 | Damage | Индекс базового урона 0–4 | `Damage` |
| 13 | Behavior | Индекс таблицы поведения | `Behavior` |

**Trajectory:** название происходит не из отдельного предположения об анимации, а из raw ColumnIndex 40 в `_fb0x00.fbs`, который записан на position 9 у 112 из 120 заклинаний. У остальных восьми на этой позиции ColumnIndex 19 (`unknown`). Значение position 9 равно нулю во всех 120 строках. zzdocs называет его `unknown` и также отмечает постоянный ноль. Поэтому поле/метка `Trajectory` присутствует в разметке текущих ресурсов, но его назначение не установлено; трактовка как анимации выстрела остаётся гипотезой.

### Mana

| Значение поля | zzdocs | zzio SpellRow.MaxMana |
|---:|---:|---:|
| 0 | 5 | 5 |
| 1 | 15 | 15 |
| 2 | 30 | 30 |
| 3 | 40 | 40 |
| 4 | 50 | **55** |
| 5 | Unlimited | **1000** |

Расхождение разрешено анализом оригинального `zanthp.exe`: mapping function VA `0x0044B3CF` преобразует индексы 4 и 5 именно в 55 и 1000. Следовательно, для этих значений zzio совпадает с оригинальным EXE, а zzdocs (`50` и `Unlimited`) расходится с ним. Это подтверждает возвращаемые EXE значения, но само по себе не устанавливает, как игра использует 1000 на всех путях расхода маны. См. [отчёт Spell.Mana / Spell.Damage](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md).

### Behavior

zzdocs описывает Behavior как индекс внутреннего массива, выбор интерпретации зависит от Type. Для support-поведения перечислены индексы 0–54 (55 записей); для critical-hit поведения — 0–42 (43 записи).

Это разделение подтверждается оригинальным EXE:
- функция VA 0x004946F7 читает Spell column 13, проверяет индекс относительно границы 55 и получает запись из support behavior table;
- функция VA 0x004946C4 читает тот же столбец, проверяет индекс относительно границы 43 и получает запись из critical-hit behavior table;
- helper VA 0x0043A82B использует support behavior table и сопоставляет Type ID записи с запрошенным Behavior Type ID.

Таким образом, нужно различать **Behavior index** (индекс записи в одной из двух таблиц) и **Behavior Type ID** (тип эффекта внутри выбранной записи). Они не взаимозаменяемы. В частности, IDs 5, 1, 6, 7, 8 и 11, встречающиеся в боевом расчёте, являются проверяемыми Type IDs, а не индексами 5/1/6/7/8/11 в столбце Behavior.

Для support-поведения перечислены индексы 0–54: отсутствие эффекта; уменьшение/увеличение урона; критические бонусы; ускорение зарядки; шанс критического удара; скорость движения; скорость зарядки прыжка; лечение; иммунитеты к состояниям, отражение урона и другие специальные эффекты. Для critical-hit поведения перечислены индексы 0–42: бонус урона, восстановление HP, замедление движения/зарядки, снижение прыжка/маны, запрет типов заклинаний/прыжка, наложение состояний, instant burst, self-damage, invert control, teleport enemy и no view.

Полные таблицы индексов приведены ниже. Их точная семантика в оригинальном EXE требует отдельной проверки по коду и игровому поведению.

**Support Behavior (0–54):**

| Index | Описание zzdocs |
|---:|---|
| 0 | no support Behavior |
| 1–3 | 20/50/80% less damage |
| 4 | no damage |
| 5–9 | 20/40/60/80/100% more damage |
| 10–14 | 20/40/60/80/100% more damage on critical hit |
| 15–19 | повторная шкала 20/40/60/80/100% more damage on critical hit |
| 20–24 | 20/40/60/80/100% faster spell loadup |
| 25–29 | 20/40/60/80/100% more critical-hit probability |
| 30–34 | 15/30/45/60/75% faster movement |
| 35–39 | 20/40/60/80/100% faster jump-power loadup |
| 40–44 | heal 1/5/10/20/50 hitpoints |
| 45 | Critical hits have no effect |
| 46 | Convert enemy damage points into own puppet hitpoints |
| 47 | Reflect damage |
| 48 | Use support spell instead of jump power |
| 49 | Can't be poison |
| 50 | Can't be frozen |
| 51 | Can't be silent |
| 52 | Can't be curse |
| 53 | Can't be burn |
| 54 | No conditions |

**Critical hit Behavior (0–42):**

| Index | Описание zzdocs |
|---:|---|
| 0 | No critical hit Behavior |
| 1–5 | 20/40/60/80/100% more damage at enemy |
| 6–10 | Produce 5/10/25/30/50 hitpoints |
| 11–15 | 20/40/60/80/100% slower movement |
| 16–20 | 20/40/60/80/100% slower spell loadup |
| 21–22 | 50/100% less jump power |
| 23–27 | 20/40/60/80/100% less mana |
| 28 | No attack spells |
| 29 | No support spell |
| 30 | Disable jumping |
| 31 | Spin |
| 32–36 | Set condition: poison, burn, curse, frozen, silent |
| 37 | No critical hits |
| 38 | Instant spell burst |
| 39 | Enemy takes own damage |
| 40 | Invert control |
| 41 | Teleport enemy |
| 42 | No view |

При поиске в EXE приоритетны индексы 0–54 и 0–42, но их соответствие конкретным обработчикам нужно устанавливать по таблицам переходов/диспетчера и экспериментам.

### Damage

Поле Damage — индекс 0–4, а не готовое количество HP. Его преобразование в оригинальном EXE уже восстановлено: 0→50, 1→65, 2→70, 3→95, 4→110. Функция преобразования начинается по VA 0x0044B4D6; getter читает column 12. Подробности: [spell-data-mapping.md](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md). Не путать BaseDamage с итоговым уроном после классовых/поддерживающих/критических множителей.

## 5. Item — `_fb0x04.fbs`

Источник: zzdocs / Items; реализация: `zzio/db/ItemRow.cs`.

| Индекс | Поле | Описание |
|---:|---|---|
| 0 | Name | Foreign key UID в Text |
| 1 | CardId | Общий ID карты |
| 2 | Info | Foreign key UID в Text |
| 3 | Special | Byte; zzdocs предполагает флаг, но отмечает, что в таблице он равен 1 для всех предметов |
| 4 | Script | Скрипт использования на фее; implementation 2 |
| 5 | unknown | Необязательное целочисленное поле; присутствует у 49 из 74 строк, raw ColumnIndex 19 |

В текущем FBS04 значения position 5 распределены так: 0 — 3 строки, 1 — 12, 2 — 34. Значение 1 встречается, в частности, у предметов с `CardId.EntityId` 0–3, 7 и 13; значение 2 — у 29–37 и 44. Это согласуется с наблюдением, что предметы 0–2 применимы на фее, а 29–44 — нет, но не устанавливает назначение поля: часть предметов 29–44 не содержит position 5 вовсе, а у предмета 9 (Amulet of Experience) есть скрипт `;.1.5`, но дополнительная ячейка отсутствует. Возможная связь с режимом/типом использования требует проверки. Идентификаторы здесь — `CardId.EntityId`, не порядковая подпись из аннотационного CSV.

zzdocs приводит порядок предметов, начиная с Small Health, Medium Health, Large Health, Healing Leaf, Fairy Coin, Medicine, Golden Carrot, Resurrection spheres и ключей/рун. Порядок — это не гарантия, что ID равен номеру строки; для идентификации использовать CardId и UID.

## 6. NPC — `_fb0x05.fbs`

Источник: zzdocs / NPCs; реализация: `zzio/db/NpcRow.cs`.

| Индекс | Поле zzdocs | Назначение |
|---:|---|---|
| 0 | Name | Foreign key UID в Text |
| 1 | Script1 / Trigger | NPC активирован, обычно диалог; implementation 3 |
| 2 | Script2 / Init | NPC развёрнут, обычно setModel; implementation 1 |
| 3 | Script3 / Update | Циклическое обновление, точные детали неизвестны; implementation 1 |
| 4 | Script4 / Victory | Игрок выиграл бой; implementation 3 |
| 5 | Script5 / Defeat | Игрок проиграл бой; implementation 3 |

В zzio `NpcRow` дополнительно читает ячейку 6 как `InternalName`. В таблице zzdocs это поле не описано. Есть также расхождение назначения cells[4]/cells[5]: zzdocs указывает Script4=Victory и Script5=Defeat, тогда как `NpcRow.cs` и `DialogScript.GetScriptSource.cs` в zzio используют cells[4] как DefeatedScript, cells[5] как VictoriousScript. Это зафиксировано подробнее в [script-language.md](script-language.md). Не считать отсутствие поля в документации доказательством отсутствия поля в FBS.

## 7. Dialog — `_fb0x06.fbs`

Источник: zzdocs / Dialogs; реализация: `zzio/db/DialogRow.cs`.

| Индекс | Поле | Описание |
|---:|---|---|
| 0 | Text | Диалоговый текст |
| 1 | Npc | Ссылка на NPC; не всегда действительна, поскольку есть неиспользуемые строки |
| 2 | Voice | По zzdocs всегда пустое и не используется |

zzio отображает Npc как Integer, а не ForeignKey; это различие модели и требует проверки на бинарных данных.

## 8. CardId и связи таблиц

В `zzio/primitives/CardId.cs` 32-битное значение разбирается так:
- bits 0–7: `UnknownValidation`;
- bits 8–15: `CardType` (Item=0, Spell=1, Fairy=2);
- bits 16–31: `EntityId`.

Конструктор `CardId(CardType, entityId)` формирует значение как `type << 8 | entityId << 16`, то есть оставляет младший байт нулевым. Это не совпадает с гипотезой zzdocs о младшем байте 0xFF. Само свойство `UnknownValidation` в zzio показывает, что байт выделен, но не доказывает его семантику.

Связи:
- Fairy.Name и Fairy.Info → Text UID;
- Spell.Name и Spell.Info → Text UID;
- Item.Name и Item.Info → Text UID;
- NPC.Name → Text UID;
- Dialog.Npc → NPC UID/ID (интерпретация в zzio как integer).

## 9. Используемые исходники zzio

Зафиксированный commit: `16a1aa90e818e8b568727f7480d5835c22b5ad35`.

- `zzio/db/Module.cs` — ModuleType.
- `zzio/db/IndexTable.cs` — индекс столбцов.
- `zzio/db/Table.cs`, `Row.cs`, `Cell.cs` — бинарные таблицы.
- `zzio/db/FairyRow.cs`, `SpellRow.cs`, `ItemRow.cs`, `NpcRow.cs`, `TextRow.cs`, `DialogRow.cs` — типизированные представления.
- `zzio/db/MappedDB.cs` — связывание модулей и получение строк.
- `zzio/primitives/CardId.cs` — структура общего ID.
- `zzio_cli/converters/toCSV.cs` — CSV-заголовки и порядок полей.

## 10. Практический порядок анализа оригинала

1. Исходные `_fb0x00.fbs`–`_fb0x06.fbs` уже сохранены в `research-temp/fbs/` и структурно разобраны; размеры, Git blob SHA-1, row counts и raw cell dump описаны в [fbs-original-resource-audit.md](fbs-original-resource-audit.md). Для криптографической фиксации самих бинарников при необходимости отдельно рассчитать SHA-256.
2. При повторном разборе индекса и строк не предполагать, что ColumnIndex всегда корректен.
3. Сохранять raw cell type, ColumnIndex, позицию, размер и исходные байты каждой ячейки.
4. Сопоставлять типизированные модели zzio с фактическими позициями ячеек; уже подтверждённые на текущих ресурсах результаты не выдавать за доказательство reader оригинального EXE.
5. Приоритетные открытые вопросы: Fairy positions 2/4 и 19–26; использование packed Level0–Level9 и коэффициента position 25 в оригинальном EXE; NPC Script4/Script5; семантика полей FBS04; Dialog.Npc и неполные UID-ссылки; CardId low byte.
6. Новую схему оригинальной игры составлять только после анализа соответствующих reader/использований в EXE; текущие ресурсные факты уже собраны в `fbs-original-resource-audit.md`.
