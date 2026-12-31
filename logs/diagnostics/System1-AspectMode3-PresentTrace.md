# System(1).zip — AspectMode=3 / PresentTrace

- **Task ID:** GFX-F-001.
- **Вопрос этапа:** что фиксирует исторический runtime-log о выводе UI в режиме AspectMode=3 при 1366×768 и какие callsite остаются без масштабирования?
- **Статус:** извлечение и первичная классификация выполнены; соответствие текущему исходному коду/сборке не подтверждено.

## Источник и provenance

- Исходный контейнер: `research-temp/Logs_dump/file_00000000c408822f868eb9c08b020f25.dat` (`System(1).zip`).
- Вложенный файл: `Zanzarah.log`, 284 512 байт, 1 691 строка, CRC32 `ad02c63b`.
- Контейнер прикреплён в беседе `Модульная архитектура модов (14)`, thread `6b22d210-c224-83ea-a039-a75666906d16`, message `d03ac707-da3e-4a60-91d1-dc00fde77821`.
- Лог уникален среди 15 отдельно сохранённых `.log`-вложений: CRC32 `ad02c63b` не совпадает ни с одним из них.
- Внутреннее время лога: примерно 08:37:24–08:37:54; календарная дата в самом логе отсутствует. По метаданным беседы контейнер был приложен в интервале 2026-12-16—2026-12-17.

## Условия, записанные в логе

- INI path: `E:\Zanzarah The Hidden Portal CP\System\Zanzarah.ini`.
- `AspectMode=3`, `ScaleUI=0`, `Graphics.Enabled=0`, `Gameplay.Enabled=0`.
- `Logging=1`, `LogSurfaces=1`, `PresentTrace=1`, `TraceUIBlt=1`, `minimal=0`.
- DLL/build version и SHA-256 исходного EXE в логе не указаны.
- Лог сообщает о применении трёх in-memory patch groups (group 2 SetDisplayMode args, group 3 mode descriptor, group 4 3D view init size) и read-back verification OK. Отдельно записано, что EXE на диске не изменялся.

## Наблюдаемые счётчики

- DirectDrawCreateEx: 4 вызова.
- SetDisplayMode: 0 вызовов.
- CreateSurface: 247 вызовов; 247 записей returned.
- Blt: 60 145; Flip on primary: 858.
- Registered surfaces: 244; registry overflow: 0.
- В тексте не найдено маркеров ERROR/FAIL/ASSERT.

## UI callsite

Финальная сводка для caller `0x00507B42` сообщает 58 203 Blt-вызова, из них 24 608 destinations внутри 640×480 и 33 595 снаружи; `scaled=0`, `skipped=0`, `logicalOnOutputSurface=24602`. Сам лог помечает этот callsite как **UNSCALED-LOGICAL**: рисование в координатах 640×480 на output surface без масштабирования.

Это сильное runtime-свидетельство для одной исторической сессии, но текстовая метка лога сама по себе не доказывает корректность интерпретации всех Blt-вызовов. Не переносить этот результат на текущую DLL без привязки к исходникам/EXE и воспроизведения.

## Что уже закрыто и что остаётся

- **Закрыто для этого артефакта:** log извлечён, CRC/размер проверены, он не дублирует 15 сохранённых log-вложений; ключевые счётчики и UI callsite извлечены.
- **Не установлено:** точная дата запуска, SHA-256 EXE, версия DLL, соответствующий commit Hook.cpp/Launcher, визуальный результат запуска.
- **Следующий шаг:** сопоставить указанные patch groups и callsite `0x00507B42` с конкретным историческим Hook.cpp/INI snapshot и проверить, не изменились ли адреса/условия в текущем коде. До этого не считать лог доказательством актуального поведения.

## Связанные материалы

- [GFX-F-001 в knowledge register](../../docs/reverse-engineering/knowledge-register.md).
- [Инвентаризация вложений](../conversation-archive/attachment-inventory.md), §4.9–4.11.
- Сырой журнал: [System1-AspectMode3-PresentTrace.log](System1-AspectMode3-PresentTrace.log).
