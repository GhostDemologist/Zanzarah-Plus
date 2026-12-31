# Spell Damage — внешний референс zzdocs

> **Основной источник:** [zzdocs / Internal / Spell Damage](https://helco.github.io/zzdocs/internal/Spell%20Damage/), дата обращения 2026-12-29.  
> **Дополнительные внешние источники:** [zzdocs / FBS Spells](https://helco.github.io/zzdocs/resources/FBS/fb0x03/), `zzio/db/SpellRow.cs`, `zzio/db/FairyRow.cs`, commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Назначение этого файла:** фиксировать содержание внешнего референса и его происхождение. Реконструкция оригинального EXE, адреса, подтверждённая формула и открытые вопросы хранятся в [профильном EXE-отчёте](../docs/reverse-engineering/exe-analysis/spell-damage-formula.md).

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

Автор zzdocs помечает страницу как «To be extended/simplified». Формула зафиксирована здесь как содержание внешнего источника; её соответствие машинному коду оригинала подтверждено отдельно в [EXE-отчёте](../docs/reverse-engineering/exe-analysis/spell-damage-formula.md).

## 3. Anti-pirate mechanism по zzdocs

Внешнее описание утверждает, что при срабатывании механизма:
- урон атакующей NPC-феи умножается на 10;
- урон атакующей феи игрока делится на 10.

Наличие условной пары множителей ×10/×0.1 в оригинальном EXE подтверждено статически, но точная семантика внутренних полей и global flag остаётся отдельным вопросом. Адреса, машинные условия и границы доказательств описаны только в [EXE-отчёте](../docs/reverse-engineering/exe-analysis/spell-damage-formula.md). Сопоставление ветвей с NPC/игроком также маркируется там как пользовательское уточнение, а не как самостоятельный вывод из дизассемблирования.

## 4. Связь с FBS Spells

По zzdocs, FBS Spell содержит поля Damage и Behavior. Внешнее описание Behavior разделяет записи на:
- Support Behavior, индексы 0–54;
- Critical hit Behavior, индексы 0–42.

Перечень Behavior включает изменение урона, critical hit, ускорение зарядки, движение, прыжок, лечение, отражение урона, иммунитеты к Poison/Freeze/Silence/Curse/Burn и специальные состояния. Не следует предполагать, что любой Behavior влияет на прямой урон: часть индексов относится к другим механикам.

Позиционная схема и ограничения FBS03 описаны в [FBS schema reference](fbs-schema.md), раздел 4. Фактическое преобразование Spell.Mana и Spell.Damage в оригинальном EXE — в [отдельном отчёте](../docs/reverse-engineering/exe-analysis/spell-data-mapping.md).

## 5. Что найдено в zzio

В зафиксированном commit:
- `zzio/db/SpellRow.cs` предоставляет Type, PriceA/B/C, Mana, Loadup, MissileEffect, ImpactEffect, Damage и Behavior.
- `zzio/db/FairyRow.cs` предоставляет Class0, CriticalHit и параметры движения.
- `zzre/game/StdSpellId.cs` реализует выбор допустимых заклинаний по уровню и классу.

В просмотренных файлах не найдена реализация формулы Damage из zzdocs и нет идентичных имён переменных `BaseDmg`, `ClassF`, `SupportAttackF`, `SupportDefenseF`, `CritF`, `ChargeF`. Поэтому формулу нельзя приписывать zzio как реализованный алгоритм: это описание zzdocs, а не найденный код zzre.

## 6. Граница достоверности

- **Внешний источник zzdocs:** формула и anti-pirate описание опубликованы в документации Helco.
- **Внешний код zzio:** подтверждены структуры данных SpellRow/FairyRow и поля, перечисленные выше; это не доказывает идентичность оригинальной реализации.
- **Оригинальный EXE:** соответствие формулы и anti-pirate ветвления машинному коду, а также открытые детали modifier IDs и полей, описаны в [профильном EXE-отчёте](../docs/reverse-engineering/exe-analysis/spell-damage-formula.md).
