# Original EXE: преобразование FBS Spell.Mana и Spell.Damage

> **Тип результата:** подтверждённый статический анализ оригинального машинного кода.  
> **Образец:** zanthp.exe  
> **SHA-256:** 1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc  
> **Метод:** поиск диагностических строк, поиск указателей на них, дизассемблирование функций чтения FBS-полей и switch-подобных ветвлений.  
> **Дата:** 2026-12-29.

## 1. Результат

Оригинальный EXE читает из записи Spell два целочисленных поля FBS:
- Mana: column index 7;
- Damage: column index 12.

Затем преобразует эти индексы в реальные значения.

### Mana

| FBS Mana index | Значение в оригинальном EXE |
|---:|---:|
| 0 | 5 |
| 1 | 15 |
| 2 | 30 |
| 3 | 40 |
| 4 | 55 |
| 5 | 1000 (sentinel/практически без ограничения) |
| другой | диагностическое сообщение и fallback 1000 |

### Damage

| FBS Damage index | Base damage в оригинальном EXE |
|---:|---:|
| 0 | 50 |
| 1 | 65 |
| 2 | 70 |
| 3 | 95 |
| 4 | 110 |
| другой | диагностическое сообщение и fallback 0 |

Это подтверждает mapping Damage из zzdocs, но опровергает значения Mana 4/5 в таблице zzdocs. Реализация zzio SpellRow.MaxMana (4→55, 5→1000) в этой части соответствует оригинальному EXE.

## 2. Чтение FBS-полей

### Mana getter

Функция по VA 0x004947F9:
- передаёт индекс столбца 0x07 в helper 0x004995EE;
- при успешном наличии поля получает cell через 0x004995DB;
- читает 32-битное значение из возвращённого адреса;
- если поле отсутствует, возвращает 0.

Адреса:
- VA: 0x004947F9;
- RVA / File Offset: 0x000947F9.

### Damage getter

Функция по VA 0x00494877 выполняет ту же схему, но использует column index 0x0C (12).

Адреса:
- VA: 0x00494877;
- RVA / File Offset: 0x00094877.

Таким образом, соответствие column 7 и column 12 не выведено из названий zzio: оно непосредственно видно в машинных аргументах оригинального EXE.

## 3. Преобразование Mana

Функция начинается по VA 0x0044B3CF (RVA/FO 0x0004B3CF). Она вызывает getter 0x004947F9 и выбирает значение по результату:

| Index | Машинная ветвь | Immediate value |
|---:|---|---:|
| 0 | push 0x05 | 5 |
| 1 | push 0x0F | 15 |
| 2 | push 0x1E | 30 |
| 3 | push 0x28 | 40 |
| 4 | push 0x37 | 55 |
| 5 | ветвь 0x0044B41D | 1000 |

При неизвестном индексе код формирует диагностическую строку, используя:
- FO 0x001C9B50 / VA 0x005C9B50: spell card id %d, mana id: %d.

Затем возвращает 1000.

Основные адреса:
- функция преобразования: VA 0x0044B3CF, RVA/FO 0x0004B3CF;
- getter Mana: VA 0x004947F9, RVA/FO 0x000947F9;
- ссылка на diagnostic string: instruction VA 0x0044B407, RVA/FO 0x0004B407; immediate pointer находится по FO 0x0004B408.

## 4. Преобразование Damage

Функция начинается по VA 0x0044B4D6 (RVA/FO 0x0004B4D6). Она вызывает getter 0x00494877, читающий FBS column 12, и сопоставляет результат с пятью константами:

| Index | VA инструкции push | Immediate | Результат |
|---:|---:|---:|---:|
| 0 | 0x0044B52E | 0x32 | 50 |
| 1 | 0x0044B52A | 0x41 | 65 |
| 2 | 0x0044B526 | 0x46 | 70 |
| 3 | 0x0044B522 | 0x5F | 95 |
| 4 | 0x0044B51E | 0x6E | 110 |

Для неизвестного индекса код формирует диагностическую строку:
- FO 0x001C9B84 / VA 0x005C9B84: spell card id %d, damage id: %d.

После диагностического вызова функция возвращает 0.

Основные адреса:
- функция преобразования: VA 0x0044B4D6, RVA/FO 0x0004B4D6;
- getter Damage: VA 0x00494877, RVA/FO 0x00094877;
- ссылка на diagnostic string: instruction VA 0x0044B50B, RVA/FO 0x0004B50B; immediate pointer находится по FO 0x0004B50C.

## 5. Граница с модификацией FIX_SPELL_DAMAGE3

Оригинальный EXE использует BaseDamage 70 для FBS Damage index 2; это часть исходного механизма, подтверждённая в §4.

Изменение значения 70 → 80 является отдельной модификацией и не должно трактоваться как восстановление исходного поведения. Её функциональная и техническая спецификация находится в [FIX_SPELL_DAMAGE3](../../modifications/spells/fix-spell-damage3.md). Здесь сохраняется только описание оригинального преобразования.

## 6. Сопоставление zzdocs, zzio и оригинала

| Положение | zzdocs | zzio на commit 16a1aa90 | Original zanthp.exe |
|---|---|---|---|
| Mana index 0 | 5 | 5 | 5 |
| Mana index 1 | 15 | 15 | 15 |
| Mana index 2 | 30 | 30 | 30 |
| Mana index 3 | 40 | 40 | 40 |
| Mana index 4 | 50 | 55 | **55** |
| Mana index 5 | Unlimited | 1000 | **1000** |
| Damage index 0 | 50 | raw index exposed; no conversion in SpellRow | **50** |
| Damage index 1 | 65 | raw index exposed; no conversion in SpellRow | **65** |
| Damage index 2 | 70 | raw index exposed; no conversion in SpellRow | **70** |
| Damage index 3 | 95 | raw index exposed; no conversion in SpellRow | **95** |
| Damage index 4 | 110 | raw index exposed; no conversion in SpellRow | **110** |

Выводы:
- zzdocs верно описывает пять базовых значений Damage.
- zzdocs ошибается в Mana index 4/5 или использует неточную терминологию для значения 1000.
- zzio SpellRow не преобразует Damage в BaseDamage; соответствующее преобразование найдено в оригинальном EXE.
- zzio MaxMana в этой части соответствует оригинальному EXE.
- Оригинальный EXE возвращает 70 для Damage index 2; иное значение является изменением исходного поведения. Отдельная модификация документируется в [FIX_SPELL_DAMAGE3](../../modifications/spells/fix-spell-damage3.md).

## 7. Граница вывода

Этот отчёт подтверждает только чтение FBS Mana/Damage и преобразование индексов. Он **не подтверждает** полную формулу итогового урона из zzdocs:
- ClassF;
- SupportAttackF;
- SupportDefenseF;
- CritF;
- ChargeF;
- LevelF и коэффициенты 0.95/0.05;
- anti-pirate множитель.

Для восстановления итоговой формулы нужны отдельные функции/вызовы боевого расчёта и контролируемые игровые тесты. Сводка гипотезы zzdocs и дальнейших поисковых ориентиров остаётся в [references/spell-damage.md](../../../references/spell-damage.md).
