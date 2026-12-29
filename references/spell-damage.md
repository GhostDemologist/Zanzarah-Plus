# Spell Damage — формула урона и связанные параметры

> **Источник:** [zzdocs / Internal / Spell Damage](https://helco.github.io/zzdocs/internal/Spell%20Damage/), дата обращения 2026-12-29.  
> **Связанные источники:** [FBS Spells](https://helco.github.io/zzdocs/resources/FBS/fb0x03/), `zzio/db/SpellRow.cs`, `zzio/db/FairyRow.cs`, commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Статус:** формула итогового урона и anti-pirate механизм остаются гипотезами zzdocs; сама страница помечена автором как «To be extended/simplified». При этом преобразование FBS Damage index в BaseDmg и Mana index в максимальную ману уже независимо подтверждено по оригинальному EXE: см. [spell-data-mapping.md](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md).

## 1. Переменные, перечисленные zzdocs

| Переменная | Значение в описании |
|---|---|
| BaseDmg | базовый урон заклинания; значения перечислены как 50, 65, 70, 95, 110 |
| ClassF | эффективность класса: 1 нейтрально, 3 эффективно, 1/3 неэффективно |
| SupportAttackF | бонус поддержки атакующей феи к наносимому урону |
| SupportDefenseF | снижение получаемого урона поддержкой защищающейся феи |
| CritF | множитель критического урона |
| ChargeF | степень зарядки заклинания, 0–1 |
| Level | уровень атакующей феи |

## 2. Формула zzdocs

```
LevelF = Level / 60
SpellF = CritF * SupportAttackF * SupportDefenseF * ClassF * ChargeF * -1
FinalF = SpellF * LevelF * 0.95 + SpellF * 0.05
Damage = FinalF * BaseDmg
```

Эквивалентная алгебраическая запись:
```
Damage = -BaseDmg * CritF * SupportAttackF * SupportDefenseF * ClassF * ChargeF
         * (0.95 * Level/60 + 0.05)
```

Отрицательный знак в SpellF не объяснён на странице. Возможно, это соглашение о направлении изменения HP или знак внутренней функции; не удалять его и не интерпретировать как отрицательный наносимый урон без проверки.

## 3. Anti-pirate mechanism по zzdocs

Если механизм срабатывает:
- урон атакующей NPC-феи умножается на 10;
- урон атакующей феи игрока делится на 10.

Это утверждение zzdocs о механизме анти-пиратской защиты. В проектной документации оригинального EXE оно пока не подтверждено.

## 4. Связь с FBS Spells и оригинальным EXE

В `fb0x03.fbs` column 12 Damage — индекс от 0 до 4. Его преобразование в оригинальном EXE подтверждено функцией VA 0x0044B4D6: 0→50, 1→65, 2→70, 3→95, 4→110. Getter VA 0x00494877 читает именно column 12.

Column 7 Mana преобразуется функцией VA 0x0044B3CF: 0→5, 1→15, 2→30, 3→40, 4→55, 5→1000. Это совпадает с `zzio/db/SpellRow.cs` и расходится с таблицей zzdocs для значений 4 и 5.

В проектных заметках ранее встречались ожидаемые значения 50, 65, 80, 95, 110 и исправление 70→80 для индекса 2. Это не исходное значение оригинала: оригинал возвращает 70; патч меняет immediate 0x46 на 0x50 в VA 0x0044B526 / FO 0x4B527. См. [отчёт по преобразованию Spell.Mana и Spell.Damage](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md).

## 5. Связанные Behavior indices из FBS

FBS Spells имеет поле Behavior (column 13). zzdocs описывает два массива поведения в зависимости от Type:
- Support Behavior, индексы 0–54;
- Critical hit Behavior, индексы 0–42.

Среди значений есть уменьшение/увеличение урона, critical hit, ускорение зарядки, движение, прыжок, лечение, отражение урона, иммунитеты к Poison/Freeze/Silence/Curse/Burn и специальные состояния. Полный перечень см. [fbs-schema.md](fbs-schema.md), раздел 4, и [страницу FBS Spells](https://helco.github.io/zzdocs/resources/FBS/fb0x03/).

Не предполагать, что любой Behavior влияет на прямой урон: часть индексов относится к movement, jump, mana, status effects и другим механикам.

## 6. Что удалось найти в zzio

В зафиксированном commit:
- `zzio/db/SpellRow.cs` предоставляет Type, PriceA/B/C, Mana, Loadup, MissileEffect, ImpactEffect, Damage и Behavior.
- `zzio/db/FairyRow.cs` предоставляет Class0, CriticalHit и параметры движения.
- `zzre/game/StdSpellId.cs` реализует выбор допустимых заклинаний по уровню и классу.

В просмотренных файлах нет реализации формулы Damage из zzdocs и нет идентичных имён переменных `BaseDmg`, `ClassF`, `SupportAttackF`, `SupportDefenseF`, `CritF`, `ChargeF`. Поэтому формулу нельзя приписывать zzio как реализованный алгоритм: это описание zzdocs, а не найденный код zzre.

## 7. План поиска в оригинальном EXE

Искать не C#-имена как строки, а вычислительную структуру:
1. Уже восстановлен путь чтения column 12 и преобразование Damage index 0–4 в BaseDmg 50/65/70/95/110 (см. spell-data-mapping.md).
2. Следующий шаг — найти вызывающий боевой код, который использует возвращённый BaseDmg, и проследить последующие множители.
3. Найти вычисления с уровнем феи и константами 60, 0.95, 0.05.
4. Найти обращения к Class0 атакующей и защищающейся феи и таблицу class effectiveness.
5. Найти чтение/применение Behavior и поддержку/критические эффекты.
6. Отдельно проверить возможный anti-pirate multiplier/divider 10 и условие срабатывания.
7. Сопоставить статический вывод с игровыми измерениями урона на нескольких уровнях, классах, зарядках и типах фей.

## 8. Статус достоверности

- **Подтверждено внешней страницей:** формула и anti-pirate описание опубликованы в zzdocs.
- **Подтверждено кодом zzio:** структура SpellRow/FairyRow и наличие полей Damage, Behavior, Class0, CriticalHit.
- **Подтверждено оригинальным EXE:** mapping Damage 0–4 → 50/65/70/95/110 и Mana 0–5 → 5/15/30/40/55/1000.
- **Не подтверждено:** формула итогового урона, знак результата, коэффициенты LevelF/ClassF/SupportAttackF/SupportDefenseF/CritF/ChargeF и anti-pirate условие.
- **Отдельный проектный ориентир:** ранее найденные значения и патч Spell Damage 3 должны оставаться в документации EXE-модификаций со своими сигнатурами/байтами, а не подменяться формулой zzdocs.
