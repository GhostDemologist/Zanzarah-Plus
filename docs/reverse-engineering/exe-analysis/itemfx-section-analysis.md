# Исторический ItemFX candidate — указатель на профильные документы

Этот файл ранее объединял исследование оригинального диспетчера `modifyWizform` и статический анализ EXE candidate, содержащего три обработчика. После функционального разделения он больше не является источником технических сведений.

## Оригинальный механизм

Оригинальный диспетчер, его таблица ID 0–18 и исходные обработчики описаны в [modifyWizform/Main.md](../modify-wizform/Main.md) и профильных Child-документах.

## Функциональные модификации candidate

Исторический candidate включал две разные модификации:

- [FIX_ITEM_EXP_LIMIT](../../modifications/items/fix-item-exp-limit/README.md) — единая bug fix для ID 1 и ID 8; её обоснование и байты находятся в [Research](../../modifications/items/fix-item-exp-limit/Research.md) и [Patch](../../modifications/items/fix-item-exp-limit/Patch.md).
- [ADD_ITEM_EXP_EFFECT](../../modifications/items/add-item-exp-effect/README.md) — новый эффект ID 3; его обоснование и байты находятся в [Research](../../modifications/items/add-item-exp-effect/Research.md) и [Patch](../../modifications/items/add-item-exp-effect/Patch.md).

Общий исторический EXE candidate не является основанием объединять эти изменения в одну функциональную модификацию.

## Смежная модификация

Предварительный вызов ID 16 и HP guard исследуются отдельно в [resurrection-candidate-analysis.md](resurrection-candidate-analysis.md).

## История

Подробная история получения результатов сохранена в Git history прежней версии этого отчёта и в [архивной исследовательской цепочке](../../../logs/conversation-archive/segments/itemfx-resurrection-research-chain.md).
