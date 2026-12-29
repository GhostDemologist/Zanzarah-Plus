# zzdocs — внешний справочный источник

Документация проекта zzio: https://helco.github.io/zzdocs/

zzdocs следует рассматривать как документацию независимого проекта zzio, а не как официальную документацию оригинальной Zanzarah. Описания скриптового языка, игровых сущностей, форматов и механик полезны для ориентации и формирования гипотез, но не подтверждают автоматически, что оригинальный EXE реализует их тем же способом.

## Локальные конспекты

- [FBS — формат бинарных таблиц](fbs-format.md) и [схемы модулей](fbs-schema.md): базовый формат и подробные поля всех шести таблиц.
- [Script language](script-language.md) и [каталог команд](script-command-catalog.md): синтаксис, реализации, полная таблица opcode, аргументы, семантика команд и расхождения с zzio.
- [Random Fairy Selection](random-fairy-selection.md): группы, диапазоны, выбор заклинаний.
- [Spell Damage](spell-damage.md): гипотетическая формула урона и anti-pirate механизм.
- [Trigger behaviors](trigger-behaviors.md): типы триггеров и параметры.
- [Internal — карта раздела](zzdocs-internal.md): индекс всех тем Internal и краткие описания.

## Правила использования

- Ссылаться на конкретную страницу и раздел, а не только на главную страницу документации.
- Фиксировать заголовок страницы, URL и дату доступа; если документация ссылается на конкретную версию zzio, фиксировать также commit/tag.
- Пересказывать отдельно содержание zzdocs и гипотезу о соответствии оригинальной игре.
- Не выдавать названия команд, поля, форматы и семантику из zzdocs за доказанные свойства оригинала без независимой проверки.
- При наличии соответствующего исходного кода сопоставлять страницу zzdocs с конкретными файлами/классами/методами zzio; расхождения фиксировать, а не сглаживать.

## Использованные страницы

| Вопрос | Страница / раздел | Дата доступа | Локальный конспект |
|---|---|---|---|
| FBS: индекс, строки и типы ячеек | [Resources / FBS / Basic information](https://helco.github.io/zzdocs/resources/FBS/) | 2026-12-29 | [fbs-format.md](fbs-format.md), [fbs-schema.md](fbs-schema.md) |
| Схемы шести FBS модулей | [Resources / FBS](https://helco.github.io/zzdocs/resources/FBS/) и дочерние страницы fb0x01–fb0x06 | 2026-12-29 | [fbs-schema.md](fbs-schema.md) |
| Язык скриптов и таблица opcode | [Internal / Script language](https://helco.github.io/zzdocs/internal/Scripts/) | 2026-12-29 | [script-language.md](script-language.md), [script-command-catalog.md](script-command-catalog.md) |
| Отдельные страницы script commands | [Script commands](https://helco.github.io/zzdocs/) — modifyWizform, wizform, spell, fight, ifPlayerHasCards, ifPlayerHasSpecials, givePlayerCards, say и другие | 2026-12-29 | [script-command-catalog.md](script-command-catalog.md) |
| Выбор случайных фей | [Internal / Random Fairy Selection](https://helco.github.io/zzdocs/internal/randomFairySelection/) | 2026-12-29 | [random-fairy-selection.md](random-fairy-selection.md) |
| Формула урона заклинаний | [Internal / Spell Damage](https://helco.github.io/zzdocs/internal/Spell%20Damage/) | 2026-12-29 | [spell-damage.md](spell-damage.md) |
| Типы триггеров и параметры | [Internal / Trigger behaviors](https://helco.github.io/zzdocs/internal/Triggers/) | 2026-12-29 | [trigger-behaviors.md](trigger-behaviors.md) |
| Внутренние игровые механизмы | [Internal](https://helco.github.io/zzdocs/) и вложенные страницы Internal | 2026-12-29 | [zzdocs-internal.md](zzdocs-internal.md) |
| Структура версии и её применение в save-файлах | [Internal / ZZVersion](https://helco.github.io/zzdocs/internal/ZZVersion/) | 2026-12-29 | [savegame-format.md](savegame-format.md) |
| Глобальные переменные и save-файл | [Internal / Global variables](https://helco.github.io/zzdocs/internal/GlobalVars/) | 2026-12-29 | [savegame-format.md](savegame-format.md) |
