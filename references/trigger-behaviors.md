# Trigger behaviors — структура триггеров сцен и параметры

> **Источник:** [zzdocs / Internal / Trigger behaviors](https://helco.github.io/zzdocs/internal/Triggers/), дата обращения 2026-12-29.  
> **Исходники zzio:** `zzio/scn/Trigger.cs`, `zzio/scn/TriggerType.cs`, commit `16a1aa90e818e8b568727f7480d5835c22b5ad35`.  
> **Статус:** внешний референс. Семантика неизвестных параметров остаётся гипотезой.

## 1. Бинарная структура Trigger в zzio

`zzio/scn/Trigger.cs` читает поля в следующем порядке:

| Порядок | Поле | Тип чтения | Значение |
|---:|---|---|---|
| 1 | idx | uint32 | ID триггера |
| 2 | colliderType | int32 enum | Box=0, Sphere=1, Point=2 |
| 3 | requiresLooking | uint32 | true, если значение не 0 |
| 4 | dir | Vector3 | направление |
| 5 | type | int32 enum | TriggerType |
| 6 | ii1 | uint32 | параметр 1 |
| 7 | ii2 | uint32 | параметр 2 |
| 8 | ii3 | uint32 | параметр 3 |
| 9 | ii4 | uint32 | параметр 4 |
| 10 | s | zstring | строковое поле |
| 11 | pos | Vector3 | позиция |
| 12 | end или radius | Vector3 или float | зависит от colliderType |

Collider:
- Box: после pos читается end Vector3;
- Sphere: после pos читается radius float;
- Point: дополнительных данных нет.

Это структура, которую реализует zzio. Для оригинального SCN требуется проверить сериализацию на реальном файле.

## 2. TriggerType enum в zzio

`zzio/scn/TriggerType.cs` содержит следующие значения в порядке enum:

| ID | Имя |
|---:|---|
| 0 | Doorway |
| 1 | SingleplayerStartpoint |
| 2 | MultiplayerStartpoint |
| 3 | NpcStartpoint |
| 4 | CameraPosition |
| 5 | Waypoint |
| 6 | StartDuel (unused) |
| 7 | LeaveDuel (unused) |
| 8 | NpcAttackPosition |
| 9 | FlyArea (unused) |
| 10 | KillPlayer |
| 11 | SetCameraView (unused) |
| 12 | SavePoint (unused) |
| 13 | SwampMarker |
| 14 | RiverMarker |
| 15 | PlayVideo (unused) |
| 16 | Elevator (в EXE, по комментарию zzio, называется teleporter) |
| 17 | GettingACard (unused) |
| 18 | Sign |
| 19 | GettingPixie (unused) |
| 20 | UsingPipe (unused) |
| 21 | DancePlatform (unused) |
| 22 | LeaveDancePlatform (unused) |
| 23 | RemoveStoneBlocker (unused) |
| 24 | RemovePlantBlocker (unused) |
| 25 | EventCamera |
| 26 | Platform |
| 27 | CreatePlatforms |
| 28 | ShadowLight |
| 29 | CreateItems |
| 30 | Item |
| 31 | Shrink (unused) |
| 32 | WizformMarker (unused) |
| 33 | IndoorCamera (unused) |
| 34 | UnusedCameraTrigger (unused) |
| 35 | LensFlare |
| 36 | FogModifier |
| 37 | RuneTarget |
| 38 | Unused38 |
| 39 | Animal |
| 40 | AnimalWaypoint |
| 41 | SceneOpening (unused) |
| 42 | CollectionWizform |
| 43 | ElementalLock |
| 44 | ItemGenerator |
| 45 | Escape |
| 46 | Jumper |
| 47 | RefreshMana (unused) |
| 48 | StartSubgame (unused) |
| 49 | TemporaryNpc |
| 50 | EffectBeam |
| 51 | MultiplayerObserverPosition |
| 52 | MultiplayerHealingPool |
| 53 | MultiplayerManaPool |
| 54 | Ceiling |
| 55 | HealAllWizforms |

Комментарии unused/no-name — комментарии zzio, не самостоятельное подтверждение отсутствия соответствующей логики в оригинальном EXE.

## 3. Известная семантика параметров по zzdocs

### Doorway

Три параметра:
1. собственный doorway ID;
2. doorway ID в целевой сцене;
3. ID целевой сцены.

### SingleplayerStartpoint

По zzdocs, возможно, устаревший тип, вытесненный Doorway. Присутствует в overworld и многих duel-сценах. В overworld описывает точку размещения Amy при teleport через console. Значение в duel-сценах автору неизвестно; предположение о сходстве с MultiplayerStartpoint не подтверждено.

### NpcAttackPosition

Используется для атаки диких фей, предупреждений дружелюбных фей и вызова боя эльфом. Четыре параметра:
1. NPC UID, часто dummy UID для диких фей; реальные скрипты генерируются runtime;
2. неизвестное условие, значения 0, 1, 2, 3 или 50; по zzdocs 0 или 2 используют процент в ii3;
3. шанс атаки в процентах;
4. индекс списка групп фей (AttackGroups).

Таблица GroupId и составов находится в [random-fairy-selection.md](random-fairy-selection.md). Важная проверка: zzdocs говорит о 33 группах, но перечисляет 0–33, а zzio содержит 34 AttackGroups.

### CameraPosition

Используется скриптовой командой setCamera. Единственный параметр — ID CameraPosition trigger.

### Waypoints

Два типа: обычные для NPC и AnimalWaypoint для животных. По zzdocs триггеры соединяются в маршрут, если:
- тип одинаковый;
- group parameter ii2 одинаковый;
- расстояние между ними не превышает 7 единиц.

Первый параметр предположительно является ID для скриптов; ii3 ненулевой, если waypoint выбран целью NPC. Это предположения zzdocs.

### Animal

ii1 — тип животного, ii2 и ii3 — параметры конкретного вида. Для деталей см. страницу [Animals](https://helco.github.io/zzdocs/internal/Animals/).

### Platform

Используется CreatePlatforms для определения позиции и движения платформ. В zzdocs указана модель `g_plt00h`; ii1 — индекс Behavior:
- 0 MagicBridgeStatic — неподвижная платформа;
- 1 MagicBridge0 — unused;
- 2 MagicBridge1;
- 3 MagicBridge2.

### CreatePlatforms / CreateItems

Срабатывают при столкновении игрока с соответствующим триггером. Положение и тип объекта задаются отдельными Platform/Item triggers. zzdocs сообщает:
- эффект в точке триггера неизвестен;
- для каждой платформы/предмета используется effect 4022;
- если найден EventCamera trigger, камера переключается;
- появление начинается через 1 секунду после активации, далее интервалы 0.3 секунды;
- первый объект, таким образом, появляется через 1.3 секунды;
- порядок появления обратен порядку сохранения в сцене.

### Item

Используется CreateItems. ii1 — ID предмета. Для coins/crystals применяется Behavior `GenBehavior_EFF0`, для остальных предметов — `GenBehavior`.

## 4. Сопоставление с кодом zzio

- `Trigger.cs` подтверждает наличие четырёх параметров ii1–ii4 и сериализацию collider/position/direction.
- `TriggerType.cs` даёт числовой порядок enum.
- `NPCScript.cs` использует trigger indices для setCamera, waypoint, NPC deployment и динамических предметов.
- `NPCScript.Execute.cs` содержит opcode-команды, которые принимают trigger index.
- `NPCScript.DefaultWizform` использует AttackGroups по groupOrSlotI, когда fairyId < 0.

В коде zzio не все значения ii1–ii4 имеют универсальный смысл: их семантика зависит от TriggerType. Не интерпретировать один и тот же параметр одинаково для всех триггеров.

## 5. Поиск в оригинальном EXE

Для поиска обработчика:
1. Найти загрузку SCN Trigger и места чтения четырёх uint32 параметров.
2. Найти enum/таблицу диспетчеризации TriggerType и проверить значения 0, 8, 25–30, 39–46, 55.
3. Для NpcAttackPosition искать обработчик, читающий ii1–ii4, шанс/условие и таблицу из 34 групп.
4. Сопоставить trigger index с командами setCamera, changeWaypoint, deployNpcAtTrigger, createDynamicItems.
5. Для waypoint проверить сравнение group ii2 и расстояния 7.0; определить, применяется ли квадрат расстояния.
6. Для CreatePlatforms/CreateItems проверить тайминги 1.0 и 0.3, effect ID 4022 и обратный порядок обхода.
7. Каждую гипотезу подтвердить на SCN-файлах и игровым тестом.

## 6. Неизвестные вопросы

- Точное значение NpcAttackPosition ii2 и различие условий 0/1/2/3/50.
- Назначение ii4 у типов, не описанных zzdocs.
- Семантика ряда TriggerType, отмеченных unused.
- Точная единица расстояния и сравнение для Waypoints.
- Версионные различия в SCN и enum TriggerType.
- Совпадает ли бинарная сериализация zzio с оригинальным EXE.

## 7. Первичный поиск имён в оригинальном EXE

В пяти проверенных образцах (zanthp.exe и четыре модифицированных EXE) выполнен поиск ASCII-строк для названий TriggerType и ключевых параметров: Doorway, SingleplayerStartpoint, MultiplayerStartpoint, NpcStartpoint, CameraPosition, Waypoint, NpcAttackPosition, CreatePlatforms, CreateItems, AnimalWaypoint, ElementalLock, ItemGenerator, CollectionWizform, HealAllWizforms, AttackGroups и LevelRangeId.

Найден только фрагмент Waypoint по FO 0x001C5843; он находится внутри строковых имён скриптовых команд (например, changeWaypoint / beginIf_closeToWaypoint), а не доказывает наличие строкового имени TriggerType. Остальные перечисленные имена как ASCII-строки не найдены в этих образцах.

Это означает, что поиск названий триггеров по строкам не является рабочим способом локализации их обработчиков в оригинальном EXE. Следующий этап должен опираться на бинарную структуру SCN, числовые значения TriggerType и функцию чтения/диспетчеризации. Enum из zzio остаётся гипотезой для поиска, а не доказательством оригинальных numeric IDs.
