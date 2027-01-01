# Original EXE: таблицы Attack/Critical Hit Behaviour и Support Behaviour

> **Статус:** статически подтверждённые адреса, layout, записи и значения constructor arguments. Семантика отдельных полей и соответствие некоторых строк конкретным игровым механикам не выводятся только из этой таблицы.
> **Образец:** `zanthp.exe`; SHA-256: `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`.
> **Метод:** PE32/i386 disassembly GNU objdump, анализ initializer/constructor/getter/destructor, чтение embedded strings и float constants.

## 1. Важное разделение нумерации

В EXE присутствуют две самостоятельные runtime-таблицы:

- **Attack / Critical Hit Behaviour** — getter `0x004946C4`, 43 записи.
- **Support Behaviour** — getter `0x004946F7`, 55 записей.

В обеих системах индекс записи, внутренний Type ID и номер эффекта из пользовательской таблицы — разные сущности:

1. Индекс записи передаётся в getter и выбирает запись таблицы.
2. Внутри выбранной записи DWORD `[record+0x04]` содержит Type ID.
3. Float `[record+0x1C]` и другие поля являются параметрами записи.
4. Индекс из FBS Spell column 13 выбирает запись соответствующей таблицы; сам по себе он не является Type ID.
5. Число/название эффекта в пользовательском crosswalk — отдельное сопоставление, пока не доказано, что оно равно индексу column 13 для конкретной строки FBS.

Нельзя смешивать, например, Support Behaviour index 46, Type ID 11 и условный номер эффекта «27».

## 2. Адреса и PE mapping

| Параметр | Attack / Critical Hit | Support |
|---|---:|---:|
| Getter | `0x004946C4` | `0x004946F7` |
| Getter RVA / FO | `0x000946C4` | `0x000946F7` |
| Runtime table VA | `0x005FEA50` | `0x005FF1B8` |
| Runtime table RVA | `0x001FEA50` | `0x001FF1B8` |
| Record stride | `0x2C` | `0x2C` |
| Record count | 43 (`0x2B`) | 55 (`0x37`) |
| Last index | `0x2A` | `0x36` |
| Last record VA | `0x005FF188` | `0x005FFB00` |
| Constructor | `0x00499B7E` | `0x0049ACE2` |
| Initializer | `0x00499C13` | `0x0049AD77` |
| Destructor/count setup | `0x0049ACAD` | `0x0049C2D1` |

Обе таблицы расположены в виртуальном хвосте PE-секции `.data`: у неё VirtualSize `0x59784`, RawSize `0x2B000`; таблицы находятся за пределами file-backed RawSize, но внутри VirtualSize. Поэтому для самих runtime-записей **нет прямого File Offset**. Они создаются при инициализации процесса конструкторными вызовами из EXE. Адреса инструкций initializer/constructor находятся в `.text` и для этого образца переводятся в FO как `VA - 0x00400000`.

Destructor setup непосредственно задаёт:
- Attack: base `0x005FEA50`, count `0x2B`, stride `0x2C`;
- Support: base `0x005FF1B8`, count `0x37`, stride `0x2C`.

## 3. Layout записи

Оба конструктора создают запись размером `0x2C`:

| Offset | Что непосредственно видно в constructor |
|---:|---|
| `+0x00` | указатель на vtable: Attack `0x005A775C`; Support `0x005A7764` |
| `+0x04` | Type ID (DWORD, constructor arg 1) |
| `+0x08` | строковый объект/описание, инициализируемое из constructor arg 3 |
| `+0x18` | DWORD constructor arg 4 |
| `+0x1C` | float constructor arg 5 |
| `+0x20` | DWORD/float constructor arg 6 |
| `+0x24` | DWORD/float constructor arg 7 |
| `+0x28` | DWORD constructor arg 2 |

Таблицы ниже показывают Type ID, числовые значения аргументов, записываемых в `+0x18`, `+0x1C`, `+0x20`, `+0x24`, и embedded English string. Значения float округлены для читаемости до обычной десятичной записи; фактические значения — IEEE-754 float32. Столбец `+0x28` показывает сырой DWORD constructor arg 2 (числовое значение после разрешения очевидных регистров `EDI=0/1`, `ESI=1`, `EBX=0` в этих initializer-ах); его семантика не интерпретируется. Внутреннее устройство строкового объекта также пока не интерпретируется.

## 4. Attack / Critical Hit Behaviour — все 43 записи

Формула адреса: `VA = 0x005FEA50 + index * 0x2C`.

| Index | VA | Type ID (`+04`) | `+18` | Float `+1C` | `+20` | `+24` | `+28` (raw) | Строка EXE (`+08`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0x00 (0) | `0x005FEA50` | 0 | 0 | 0 | 0 | 0 | 0 | no criticla hit behaviour |
| 0x01 (1) | `0x005FEA7C` | 1 | 1 | 1.2 | 5000 | 0.2 | 1 | 20% more damage at the enemy |
| 0x02 (2) | `0x005FEAA8` | 1 | 1 | 1.4 | 5000 | 0.4 | 1 | 40% more damage at the enemy |
| 0x03 (3) | `0x005FEAD4` | 1 | 1 | 1.6 | 5000 | 0.6 | 1 | 60% more damage at the enemy |
| 0x04 (4) | `0x005FEB00` | 1 | 1 | 1.8 | 5000 | 0.8 | 1 | 80% more damage at the enemy |
| 0x05 (5) | `0x005FEB2C` | 1 | 1 | 2 | 5000 | 0.9 | 1 | 100% more damage at the enemy |
| 0x06 (6) | `0x005FEB58` | 6 | 2 | 5 | 0 | 0.1 | 1 | produce 5 hitpoint damage |
| 0x07 (7) | `0x005FEB84` | 6 | 2 | 10 | 0 | 0.1 | 1 | produce 10 hitpoint damage |
| 0x08 (8) | `0x005FEBB0` | 6 | 2 | 25 | 0 | 0.1 | 1 | produce 25 hitpoint damage |
| 0x09 (9) | `0x005FEBDC` | 6 | 2 | 30 | 0 | 0.1 | 1 | produce 30 hitpoint damage |
| 0x0a (10) | `0x005FEC08` | 6 | 2 | 50 | 0 | 0.1 | 1 | produce 50 hitpoint damage |
| 0x0b (11) | `0x005FEC34` | 2 | 1 | 0.8 | 1 | 0.2 | 4 | 20% slower movement |
| 0x0c (12) | `0x005FEC60` | 2 | 1 | 0.6 | 1 | 0.4 | 4 | 40% slower movement |
| 0x0d (13) | `0x005FEC8C` | 2 | 1 | 0.6 | 1 | 0.6 | 4 | 60% slower movement |
| 0x0e (14) | `0x005FECB8` | 2 | 1 | 0.2 | 1 | 0.8 | 4 | 80% slower movement |
| 0x0f (15) | `0x005FECE4` | 2 | 1 | 0 | 1 | 0.99 | 4 | 100% slower movement |
| 0x10 (16) | `0x005FED10` | 3 | 1 | 0.8 | 1 | 0.2 | 7 | 20% slower spell loadup |
| 0x11 (17) | `0x005FED3C` | 3 | 1 | 0.6 | 1 | 0.4 | 7 | 40% slower spell loadup |
| 0x12 (18) | `0x005FED68` | 3 | 1 | 0.6 | 1 | 0.6 | 7 | 60% slower spell loadup |
| 0x13 (19) | `0x005FED94` | 3 | 1 | 0.2 | 1 | 0.8 | 7 | 80% slower spell loadup |
| 0x14 (20) | `0x005FEDC0` | 3 | 1 | 0 | 1 | 0.99 | 7 | 100% slower spell loadup |
| 0x15 (21) | `0x005FEDEC` | 4 | 2 | 0.5 | 0 | 0.2 | 5 | 50% less jump power |
| 0x16 (22) | `0x005FEE18` | 4 | 2 | 0 | 0 | 0.05 | 5 | 100% less jump power |
| 0x17 (23) | `0x005FEE44` | 5 | 2 | 0.8 | 0 | 0.2 | 7 | 20% less mana |
| 0x18 (24) | `0x005FEE70` | 5 | 2 | 0.6 | 0 | 0.4 | 7 | 40% less mana |
| 0x19 (25) | `0x005FEE9C` | 5 | 2 | 0.4 | 0 | 0.6 | 7 | 60% less mana |
| 0x1a (26) | `0x005FEEC8` | 5 | 2 | 0.2 | 0 | 0.8 | 7 | 80% less mana |
| 0x1b (27) | `0x005FEEF4` | 5 | 2 | 0 | 0 | 0.99 | 7 | 100% less mana |
| 0x1c (28) | `0x005FEF20` | 7 | 1 | 0 | 1 | 0.5 | 7 | no attack spells |
| 0x1d (29) | `0x005FEF4C` | 8 | 1 | 0 | 1 | 0.5 | 7 | no support spells |
| 0x1e (30) | `0x005FEF78` | 9 | 1 | 0 | 1 | 0.3 | 5 | Disable jumping |
| 0x1f (31) | `0x005FEFA4` | 10 | 1 | 0 | 1 | 0.5 | 4 | Spin |
| 0x20 (32) | `0x005FEFD0` | 17 | 3 | 0 | 0 | 0.3 | 3 | Set condition poison |
| 0x21 (33) | `0x005FEFFC` | 18 | 3 | 0 | 0 | 0.3 | 3 | Set condition burn |
| 0x22 (34) | `0x005FF028` | 19 | 3 | 0 | 0 | 0.3 | 3 | Set condition curse |
| 0x23 (35) | `0x005FF054` | 20 | 3 | 0 | 0 | 0.4 | 3 | Set condition frozen |
| 0x24 (36) | `0x005FF080` | 21 | 3 | 0 | 0 | 0.3 | 3 | Set condition silent |
| 0x25 (37) | `0x005FF0AC` | 11 | 1 | 0 | 1 | 0.2 | 7 | No critical hits |
| 0x26 (38) | `0x005FF0D8` | 12 | 1 | 0 | 1 | 0.3 | 7 | Instant spell burst |
| 0x27 (39) | `0x005FF104` | 13 | 1 | 0 | 1 | 0.1 | 1 | Enemy take own damage |
| 0x28 (40) | `0x005FF130` | 14 | 1 | 0 | 1 | 0.1 | 6 | Invert control |
| 0x29 (41) | `0x005FF15C` | 15 | 2 | 0 | 0 | 0.1 | 4 | Teleport enemy |
| 0x2a (42) | `0x005FF188` | 16 | 1 | 0 | 1 | 0.1 | 6 | No conditions |

## 5. Support Behaviour — все 55 записей

Формула адреса: `VA = 0x005FF1B8 + index * 0x2C`.

| Index | VA | Type ID (`+04`) | `+18` | Float `+1C` | `+20` | `+24` | `+28` (raw) | Строка EXE (`+08`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0x00 (0) | `0x005FF1B8` | 0 | 0 | 0 | 0 | -1 | 0 | no support behaviour |
| 0x01 (1) | `0x005FF1E4` | 1 | 1 | 0.8 | 0.2 | 100 | 1 | 20% less damage |
| 0x02 (2) | `0x005FF210` | 1 | 1 | 0.5 | 0.5 | 100 | 1 | 50% less damage |
| 0x03 (3) | `0x005FF23C` | 1 | 1 | 0.2 | 0.8 | 100 | 1 | 80% less damage |
| 0x04 (4) | `0x005FF268` | 1 | 1 | 0 | 0.99 | 102 | 1 | no damage |
| 0x05 (5) | `0x005FF294` | 5 | 1 | 1.2 | 0.2 | 102 | 1 | 20% more damage |
| 0x06 (6) | `0x005FF2C0` | 5 | 1 | 1.4 | 0.4 | 102 | 1 | 40% more damage |
| 0x07 (7) | `0x005FF2EC` | 5 | 1 | 1.6 | 0.6 | 102 | 1 | 60% more damage |
| 0x08 (8) | `0x005FF318` | 5 | 1 | 1.8 | 0.8 | 102 | 1 | 80% more damage |
| 0x09 (9) | `0x005FF344` | 5 | 1 | 2 | 0.99 | 102 | 1 | 100% more damage |
| 0x0a (10) | `0x005FF370` | 7 | 1 | 1.2 | 0.2 | 102 | 1 | 20% more damage in case of a critical hit |
| 0x0b (11) | `0x005FF39C` | 7 | 1 | 1.4 | 0.4 | 102 | 1 | 40% more damage in case of a critical hit |
| 0x0c (12) | `0x005FF3C8` | 7 | 1 | 1.6 | 0.6 | 102 | 1 | 60% more damage in case of a critical hit |
| 0x0d (13) | `0x005FF3F4` | 7 | 1 | 1.8 | 0.8 | 102 | 1 | 80% more damage in case of a critical hit |
| 0x0e (14) | `0x005FF420` | 7 | 1 | 2 | 0.99 | 102 | 1 | 100% more damage in case of a critical hit |
| 0x0f (15) | `0x005FF44C` | 8 | 1 | 0.8 | 0.2 | 100 | 1 | 20% more damage in case of a critical hit |
| 0x10 (16) | `0x005FF478` | 8 | 1 | 0.6 | 0.4 | 100 | 1 | 40% more damage in case of a critical hit |
| 0x11 (17) | `0x005FF4A4` | 8 | 1 | 0.4 | 0.6 | 100 | 1 | 60% more damage in case of a critical hit |
| 0x12 (18) | `0x005FF4D0` | 8 | 1 | 0.2 | 0.8 | 100 | 1 | 80% more damage in case of a critical hit |
| 0x13 (19) | `0x005FF4FC` | 8 | 1 | 0 | 0.99 | 100 | 1 | 100% more damage in case of a critical hit |
| 0x14 (20) | `0x005FF528` | 3 | 2 | 1.2 | 0.2 | 103 | 7 | 20% faster spell loadup |
| 0x15 (21) | `0x005FF554` | 3 | 2 | 1.4 | 0.6 | 103 | 7 | 40% faster spell loadup |
| 0x16 (22) | `0x005FF580` | 3 | 2 | 1.6 | 0.6 | 103 | 7 | 60% faster spell loadup |
| 0x17 (23) | `0x005FF5AC` | 3 | 2 | 1.8 | 0.6 | 103 | 7 | 80% faster spell loadup |
| 0x18 (24) | `0x005FF5D8` | 3 | 2 | 2 | 0.6 | 103 | 7 | 100% faster spell loadup |
| 0x19 (25) | `0x005FF604` | 6 | 1 | 1.2 | 0.6 | 102 | 7 | 20% more cirtical hit probability |
| 0x1a (26) | `0x005FF630` | 6 | 1 | 1.4 | 0.6 | 102 | 7 | 40% more cirtical hit probability |
| 0x1b (27) | `0x005FF65C` | 6 | 1 | 1.6 | 0.6 | 102 | 7 | 60% more cirtical hit probability |
| 0x1c (28) | `0x005FF688` | 6 | 1 | 1.8 | 0.6 | 102 | 7 | 80% more cirtical hit probability |
| 0x1d (29) | `0x005FF6B4` | 6 | 1 | 2 | 0.6 | 102 | 7 | 100% more cirtical hit probability |
| 0x1e (30) | `0x005FF6E0` | 2 | 2 | 1.15 | 0.1 | 101 | 4 | 15% faster movement |
| 0x1f (31) | `0x005FF70C` | 2 | 2 | 1.3 | 0.3 | 101 | 4 | 30% faster movement |
| 0x20 (32) | `0x005FF738` | 2 | 2 | 1.45 | 0.5 | 101 | 4 | 45% faster movement |
| 0x21 (33) | `0x005FF764` | 2 | 2 | 1.6 | 0.7 | 101 | 4 | 60% faster movement |
| 0x22 (34) | `0x005FF790` | 2 | 2 | 1.75 | 0.9 | 101 | 4 | 75% faster movement |
| 0x23 (35) | `0x005FF7BC` | 4 | 2 | 1.2 | 0.2 | 101 | 5 | 20% faster jump power loadup |
| 0x24 (36) | `0x005FF7E8` | 4 | 2 | 1.4 | 0.4 | 101 | 5 | 40% faster jump power loadup |
| 0x25 (37) | `0x005FF814` | 4 | 2 | 1.6 | 0.6 | 101 | 5 | 60% faster jump power loadup |
| 0x26 (38) | `0x005FF840` | 4 | 2 | 1.8 | 0.8 | 101 | 5 | 80% faster jump power loadup |
| 0x27 (39) | `0x005FF86C` | 4 | 2 | 2 | 0.99 | 101 | 5 | 100% faster jump power loadup |
| 0x28 (40) | `0x005FF898` | 9 | 2 | 1 | 0.3 | 103 | 1 | Heal 1 hitpoint |
| 0x29 (41) | `0x005FF8C4` | 9 | 2 | 5 | 0.5 | 103 | 1 | Heal 5 hitpoint |
| 0x2a (42) | `0x005FF8F0` | 9 | 2 | 10 | 0.7 | 103 | 1 | Heal 10 hitpoint |
| 0x2b (43) | `0x005FF91C` | 9 | 2 | 20 | 0.8 | 103 | 1 | Heal 20 hitpoint |
| 0x2c (44) | `0x005FF948` | 9 | 2 | 50 | 0.999 | 103 | 1 | Heal 50 hitpoint |
| 0x2d (45) | `0x005FF974` | 10 | 1 | 0 | 0.3 | 100 | 2 | Critical hits have no effect |
| 0x2e (46) | `0x005FF9A0` | 11 | 1 | 1 | 0.3 | 100 | 1 | transform damagepoints at the enemy to hitpoints at the own puppet |
| 0x2f (47) | `0x005FF9CC` | 12 | 1 | 0.5 | 0.5 | 100 | 1 | Reflect damage |
| 0x30 (48) | `0x005FF9F8` | 13 | 1 | 1 | 0.01 | 101 | 7 | Use support spell instead off jumppower |
| 0x31 (49) | `0x005FFA24` | 14 | 1 | 1 | 0.1 | 104 | 3 | Can't be poison |
| 0x32 (50) | `0x005FFA50` | 16 | 1 | 1 | 0.1 | 104 | 3 | Can't be frozen |
| 0x33 (51) | `0x005FFA7C` | 17 | 1 | 1 | 0.1 | 104 | 3 | Can't be silent |
| 0x34 (52) | `0x005FFAA8` | 18 | 1 | 1 | 0.1 | 104 | 3 | Can't be curse |
| 0x35 (53) | `0x005FFAD4` | 15 | 1 | 1 | 0.1 | 104 | 3 | Can't burn |
| 0x36 (54) | `0x005FFB00` | 19 | 1 | 1 | 0.4 | 104 | 3 | No conditions |

## 6. Особо важные статические наблюдения

### 6.1. Support index 46 / Type ID 11

Запись Support index `0x2E` (46) расположена по VA `0x005FF9A0`. Её статические параметры:

- Type ID `[+0x04] = 11`;
- `[+0x18] = 1`;
- `[+0x1C] = 1.0`;
- `[+0x20] = 0.3`;
- `[+0x24] = 100`;
- embedded string: `transform damagepoints at the enemy to hitpoints at the own puppet`.

Это подтверждает, что сам EXE содержит отдельную Support-запись с таким текстом и указанными параметрами. Это **не доказывает**, что пользовательский эффект №27 или активное заклинание «Похититель Душ» обязательно выбирает именно этот индекс: для этого отдельно требуется связать конкретную FBS03 Spell row с column 13.

### 6.2. Support index 47 / Type ID 12

Запись `0x2F` по VA `0x005FF9CC` имеет Type ID 12, float `0.5` и embedded string `Reflect damage`. Она является отдельной записью, не тождественной index 46 / Type ID 11.

### 6.3. Одинаковые строки не означают одинаковый обработчик

Support indices `0x0A–0x0E` и `0x0F–0x13` имеют одинаковую серию embedded strings про увеличение урона при критическом попадании, но внутренние Type IDs различаются (7 и 8), как и значения параметров. Следовательно, строка описания сама по себе не задаёт уникальный Type ID или кодовый путь.

В Attack table также есть собственная серия записей с похожими описаниями. Совпадение текста не означает, что записи принадлежат одной таблице или обрабатываются одним и тем же кодом.

### 6.4. Несовпадения/опечатки embedded strings

Строки в таблицах приведены в том виде, в каком они хранятся в оригинальном EXE, включая орфографические ошибки (`criticla`, `cirtical`, `off`, `jumppower`). Они не исправлялись и не подменялись формулировками пользовательского crosswalk.

## 7. Что можно считать установленным без дальнейшего анализа consumers

Подтверждено статически:
- наличие двух отдельных таблиц;
- разные base addresses, getter-и и vtable pointers;
- точные count и stride;
- адрес каждой записи по формуле base + index*stride;
- Type ID каждой записи;
- значения constructor arguments, попадающие в `+0x18`, `+0x1C`, `+0x20`, `+0x24`;
- embedded English string для каждой записи;
- Support index 46 = Type ID 11 и его параметры/строка;
- Support index 47 = Type ID 12 и его параметры/строка;
- runtime records размещены в zero-filled virtual tail `.data`, поэтому таблицы не представлены непрерывным массивом байтов в файле.

Не следует пока считать установленным:
- семантику полей `+0x18`, `+0x20`, `+0x24`, `+0x28` во всех типах записей;
- что embedded string всегда точно описывает реальное поведение;
- что пользовательский номер эффекта совпадает с индексом записи;
- что конкретное заклинание выбирает определённую запись без чтения соответствующей FBS03 Spell row;
- runtime activation/counter availability Type ID 11 и случаи, когда HP update блокируется source-side gate `+0x303`.

## 8. Источники для следующего общего обновления

- Attack initializer: `0x00499C13`; constructor: `0x00499B7E`; getter: `0x004946C4`; destructor count setup: `0x0049ACAD`.
- Support initializer: `0x0049AD77`; constructor: `0x0049ACE2`; getter: `0x004946F7`; destructor count setup: `0x0049C2D1`.
- Support Type ID 11 consumer candidate in main damage function: `0x004497C5`, branch around `0x00449A2B–0x00449A65`; generic HP helper: `0x0042F6CA`.
- Existing broader combat calculation and path notes remain in [spell-damage-formula.md](spell-damage-formula.md). This table inventory is a data-layout reference and does not replace that report.
