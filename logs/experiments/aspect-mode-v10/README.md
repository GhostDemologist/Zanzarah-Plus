# AspectMode v10 — экспериментальная проверка

**Пакет:** `ZanzarahRecompile_v10_aspect_mode2.zip`  
**Дата пакета:** 14 декабря 2026 (по временным меткам архива)  
**Цель:** проверить геометрию режимов AspectMode 1 (letterbox) и 2 (stretch) после исправления логики выбора режима.

## Состав исходного пакета

- `source/Hook.cpp` — DLL hook implementation.
- `source/Zanzarah.ini.example` — пример конфигурации.
- `test_tools/aspect_test.cpp` — standalone test.
- `test_tools/aspect_extracted.inc` — извлечённые функции геометрии из Hook.cpp.
- `logs/aspect_test_output.txt` — результат запуска теста.
- `logs/sha256.txt` — SHA-256 собранной DLL.
- `bin/Zanzarah.dll` — собранный бинарный файл; в исходники репозитория не импортирован.

SHA-256 исходного ZIP: `037421e7584f6b646e01f3b6a8048c194a9770fb568a7e5106b15ff3ce681ebd`.

## Условия и границы результата

Тест проверяет только геометрические функции, извлечённые из Hook.cpp. Он не является тестом запуска игры и не доказывает, что DirectDraw hook корректно срабатывает в реальном игровом процессе.

Согласно README пакета:
- MinGW-w64 i686 build заявлен как успешный, без предупреждений;
- запуск игры, реальный лог режима 2 и сборка MSVC не проверены;
- курсор и ввод не пересчитываются.

Подробности семантики режимов находятся в [документе AspectMode](../../../docs/modifications/graphics/aspect-mode.md).

## Контрольные хеши

- Hook.cpp: `22a1294e106e16a7d96e8a46fac3874e4a9d421cd395675cf7743361c9a9542e`
- Zanzarah.ini.example: `b02ae95564e336006542aaf10c85ce9a749d17e143d2e91b512b575295bbba6c`
- Zanzarah.dll: `ff166ce2cba44480718ec26c5f007a50ba5c053e25c8f002af3a54960f3e3e08`

В этой папке хранятся небольшие текстовые результаты эксперимента. Бинарные EXE/DLL не включаются.
