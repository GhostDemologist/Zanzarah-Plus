# Исторические пакеты Hook/Launcher — декабрь 2026

**Назначение:** зафиксировать состав и заявленный статус двух ZIP-вложений из архива бесед. Это provenance-аудит исторических пакетов, а не утверждение, что их исходники являются текущей реализацией проекта.

## 1. Источники и идентичность

| Пакет | File ID | Размер | Git blob SHA | Origination thread |
|---|---|---:|---|---|
| `ZanzarahRecompile_v5_present_trace.zip` | `file_000000005a6c822fb9b82d5adc550636` | 64 780 B | `1d946a3f0f8129d9f88d7daa2d349735994fdd6c` | `6b1ea110-befc-83e9-83a5-b605404e4b98` |
| `ZanzarahRecompile_x86.zip` | `file_000000007864822f9f7f2c90d43be1c1` | 105 267 B | `cbf855b6687bc38b3b73751924505a15d49d8998` | `6b152b76-2620-83ea-a07b-b4cf2646973e` |

Оба файла находятся в `research-temp/Logs_dump/`. ZIP-каталоги проверены непосредственно по бинарным центральным директориям; исходные архивы не изменялись.

## 2. v5 PresentTrace package

Внутренние файлы:
- `source/Hook.cpp`;
- `source/Zanzarah.ini.example`;
- `README.md`;
- `Hook.cpp.diff`;
- `logs/build_dll.log`;
- `bin/Zanzarah.dll`.

README пакета утверждает, что относительно v3 изменены только Hook.cpp и пример INI; Launcher и `ZanzarahShared.h` не менялись, пересобрана только DLL.

Содержание диагностического изменения по README:
- отслеживание `IDirectDrawSurface7::Blt` (vtable slot 5) и `Flip` (slot 11);
- определение primary surface по caps после успешного `CreateSurface` и `GetSurfaceDesc`;
- запись адреса возврата, RECT, flags и HRESULT;
- ограничение частоты записей и сводные счётчики;
- включение через `[Debug] Logging=1`, `PresentTrace=1`.

**Заявленные проверки:** MinGW-w64 i686 compile без предупреждений; PE32 x86; экспорт `InitializeHook`; номера слотов 5/11/22 проверены static_assert по MinGW `ddraw.h`.

**Прямо обозначено как не проверенное в README:** MSVC-компиляция, любой запуск игры/DLL, работа хуков в процессе и производительность. README также указывает, что Release не перехватывается, поэтому сведения о поверхностях могут устареть после их уничтожения/повторного использования.

Это заявленный статус пакета и его документации; текущий аудит не воспроизводил сборку или запуск.

## 3. x86 resolution-hook package (дата в WORKLOG: 2026-12-08)

Внутренние файлы включают:
- `source/Hook.cpp`, `source/Launcher.cpp`, `source/orig_Hook.cpp`;
- `source/build_x86.bat`, `source/build_mingw_x86.sh`, пример INI;
- `logs/09_diff_Hook.patch`, `logs/10_diff_Launcher.patch`;
- сырые логи окружения, сборки, slot-check и Wine smoke attempt;
- `TESTING.md`, `SHA256SUMS.txt`;
- собранные `ZanzarahLauncher.exe` и `ZanzarahHook.dll`;
- тестовые утилиты и stub.

WORKLOG описывает следующие изменения/механизмы:
- Launcher задерживает инъекцию до завершения Windows loader: временно ставит в памяти процесса `EB FE` на entry point, ждёт достижения точки входа, восстанавливает исходные байты, затем выполняет инъекцию и вызывает `InitializeHook`;
- локальное отображение DLL для получения RVA экспорта выполняется с `DONT_RESOLVE_DLL_REFERENCES`;
- Hook читает `[Display] Width/Height`, перехватывает импорт `DirectDrawCreateEx` и слот 21 `IDirectDraw7::SetDisplayMode` (offset `0x54`);
- оригинальные BPP, refresh rate и flags передаются без изменений; заменяются только Width/Height.

WORKLOG сообщает, что вторая сборка MinGW-w64 i686 прошла без предупреждений и ошибок; EXE/DLL имеют PE32 x86, DLL экспортирует `InitializeHook`. Но это не подтверждает работоспособность в игре.

**Критически важное ограничение, прямо указанное в WORKLOG и TESTING.md:**
- дымовой тест под Wine не выполнился: Wine 9.0 падал при создании префикса до запуска кода проекта;
- ни Launcher, ни Hook не запускались под Windows или Wine;
- запуск в Zanzarah не выполнялся;
- все пункты TESTING.md — будущая инструкция, а не результаты тестирования.

WORKLOG объясняет причину задержки инъекции как анализ поведения Windows; сам автор пакета прямо указывает, что этот вывод на Windows не воспроизводился.

## 4. Статус и связь с рабочей структурой

- Эти ZIP — исторические исходные снимки и сборочные артефакты. Они не являются автоматически текущей базой Launcher/DLL.
- Файлы исходников не копировались в `Launcher/` или `DLL/`: оригинальные ZIP и provenance остаются в `research-temp/Logs_dump/`.
- Не следует повышать заявленные build checks до runtime-подтверждения.
- Не следует переносить поведение этих снимков на поздние версии AspectMode/PresentTrace без сравнения исходников и привязки к конкретным EXE/DLL hashes.
- Для дальнейшей работы нужно определить хронологию v3 → v5 → x86 prototype → v10 и сопоставить её с текущей архитектурной документацией, не смешивая независимые ветви изменений.

## 5. Ограничения текущего аудита

Содержимое README/WORKLOG/TESTING и выбранных исходников/patches просмотрено из ZIP. Полная построчная проверка всех сырых build/environment logs и полная сверка SHA256SUMS с бинарными файлами внутри архива ещё не выполнены. Никакой новый build или runtime test не выполнялся.
