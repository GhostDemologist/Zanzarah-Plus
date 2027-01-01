# Original EXE: XP eligibility filter and post-battle participant pass

**Date:** 2027-01-01  
**Binary:** original `zanthp.exe` supplied in the current research session  
**SHA-256:** `1e90cb72ab83c88c74bf3488d9c9e56dd9fd18abf6e66c4fe98f375b9f6e2cdc`  
**Format:** PE32 / i386; ImageBase `0x400000`; `.text` VA range begins at `0x401000`.

This is a static re-check against the original executable. It is not a runtime trace and does not establish that every battle mode follows the same participant-registration path.

## 1. Confirmed machine-code facts

### 1.1 `0x42F7BD` is a byte getter

The complete routine is:

```asm
0042F7BD  mov al, byte ptr [ecx+0x2D8]
0042F7C3  ret
```

It returns the byte at offset `+0x2D8` of the object passed in ECX. The routine itself performs no comparison and assigns no semantic name to the field.

### 1.2 The XP award candidate filter

The post-battle processing code at `0x43B616–0x43B6A1` walks an array based at `[controller+0x1B8]`, using `[controller+0x1CC]` as the current index. For each entry (held in EDI), it:

1. obtains the fairy object pointer from `[participant+0x284]`;
2. rejects the entry if the fairy's current HP at `fairy+0x5C` is zero;
3. calls `0x42F7BD` with the participant pointer and rejects the entry if the returned byte is zero;
4. rejects the entry if current EXP at `fairy+0x4C` equals `0x3A98` (15000);
5. otherwise advances into the XP award flow and increments `[controller+0xC0]`.

The relevant instructions are visible at:

- `0x43B63F–0x43B657`: fairy pointer, HP check, `+0x2D8` check;
- `0x43B65D–0x43B66A`: current EXP cap check;
- `0x43B68A`: increment of `[controller+0xC0]`.

This confirms that `+0x2D8` is one gate in the existing XP-candidate filter. It does **not**, by itself, prove that the field means “belongs to player”, nor that every participant with the flag set is necessarily a player fairy in every battle type.

### 1.3 A second pass over the participant container

In the routine beginning at `0x43BAB2`, for battle-mode values 0 and 3, the code walks the sequence whose container is reached through `[controller+0x0C]+0xD0`. Each non-null entry is passed to `0x43C03A` with the destination container at `controller+0x1A8`.

The same routine then performs another pass over the `+0xD0` sequence. For each non-null entry it calls `0x42F7BD`; if the returned byte is nonzero, it increments `[controller+0xB8]`. It subsequently reads the old accumulator through `0x4237B2` and divides it by `[controller+0xB8]` at `0x43BC0D`.

Thus the `+0x2D8` flag is also used to form a divisor from the participant sequence. The code alone does not establish that this sequence is the complete union of both teams for every encounter, nor that the divisor's set is identical to the later XP-award candidate array.

### 1.4 The accumulator

`0x4237A5` adds its stack argument to `[ecx+0xBC]`; `0x4237B2` returns that accumulator. A call to `0x4237A5` occurs at `0x42E292`. The caller obtains the fairy's current HP from `[object+0x284]+0x5C`, combines it with a signed value, and adds the result to the accumulator. This is consistent with the accumulated-damage path discussed in the project, but the precise damage-event semantics require following the caller's upstream inputs and all callsites before being treated as a complete definition.

## 2. Field initialization and state changes

Static xref scanning of the original `.text` found these writes to byte offset `+0x2D8` on the relevant object:

- `0x42D028`, `0x42D1C6`, `0x42D33C`: copy BL into the field during initialization/reset-like paths;
- `0x42D42B`: writes zero;
- `0x42DBF1`: writes one, immediately before calling `0x42F72F`;
- `0x42E11F`: writes zero in a routine that also resets/updates adjacent participant state.

The observed one-write at `0x42DBF1` and zero-write at `0x42E11F` indicate that the flag is stateful and can change during object lifecycle. They do not yet reveal the higher-level condition that makes the flag true. The surrounding state-machine methods and their callers remain to be traced.

## 3. Corrections to earlier working interpretations

- Do not describe `0x42F7BD` as a “player-side test”. It is only a getter.
- Do not equate all objects with `+0x2D8 != 0` to the full player roster without runtime evidence.
- The later XP-award filter is stricter: nonzero flag, nonzero current HP, and EXP below 15000.
- The `+0xD0` participant sequence and the `+0x1B8` candidate array are distinct structures in the code. Their relationship and completeness have not been established for all modes.
- The proposed set operation `EnemyFairies = AllBattleParticipants - PlayerFairies` remains a project hypothesis. The original EXE evidence currently supports an XP eligibility gate, not yet a universal side-classification contract.

## 4. Experiments and validation status

No live game execution, memory snapshot, or `-duelstart` trace was performed in this pass. Therefore:
- the field's runtime values for known OWN/OTHER participants are unknown;
- the completeness of the participant sequence for NPC support decks and arena-triggered participants is unknown;
- the relationship between the divisor count at `[controller+0xB8]` and the later candidate count at `[controller+0xC0]` is not yet proven;
- the exact meaning and lifecycle of `+0x2D8` remain open.

## 5. Next static-analysis steps

1. Trace callers of the state transitions around `0x42DBF1` and `0x42E11F`, including the meaning of the state value at `[participant+0x314]`.
2. Trace construction/population of `[controller+0xD0]` and the candidate array `[controller+0x1B8]`; compare their insertions, removals and ownership.
3. Follow all relevant callsites of `0x4237A5` and the damage path at `0x42E263` to characterize exactly what contributes to the old accumulator.
4. Only after static tracing, use a reproducible `-duelstart` setup to validate known OWN/OTHER, dead, max-EXP and support-deck cases.

## 6. Provenance and interpretation boundaries

Addresses and instruction sequences above are facts from static disassembly of the identified original binary. Field names such as “participant”, “candidate” and “controller” are descriptive labels used in this report, not recovered source-level type names. No `zzio` behavior is used as proof of the original implementation.

## 7. Follow-up: state transition that sets the eligibility byte

A further caller check narrows the lifecycle of `+0x2D8`:

- `0x42DBC7` writes `[object+0x314] = 6`, writes byte `[object+0x2D8] = 1`, and calls `0x42F72F`.
- `0x42DBC7` is called from `0x422AA1`, `0x422C0F`, and several UI/game-flow locations (including `0x4C81C2`, where the caller has just tested the same object's `+0x314` state against 6).
- The call at `0x422AA1` selects an object through an indexed collection rooted at `[esi+0xE0]`, using an index from `[esi+0xF4]`; the called method receives that object as ECX.
- `0x42E11F` clears `+0x2D8` and is part of a separate routine that also updates child collections and participant state.

This establishes a direct correlation in code between setting state value 6 and setting the XP-filter byte. It still does not reveal the semantic name of state 6, or prove that all and only player-side fairies enter it. The caller's collection type and lifecycle must be traced before assigning ownership semantics.

## 8. Follow-up: relation between the raw participant sequence and XP candidate array

The routine at `0x43BAB2` contains the full chain that had previously been treated as separate fragments:

1. The constructor-like routine at `0x43B1A6` initializes the queue/container at `controller+0x1A8` with capacity 5 (arguments 5 and 0 to `0x55E604`).
2. In battle modes 0 and 3, `0x43BB95–0x43BBC6` iterates the raw sequence reached through `[controller+0x0C]+0xD0` and passes each non-null participant pointer to `0x43C03A`, with ECX = `controller+0x1A8`.
3. `0x43C03A` inserts the passed pointer into the queue's backing storage at `controller+0x1B8` (the `+0x10` member of the container). The container also has a companion storage pointer at `+0x14`, a capacity at `+0x0`, a cursor at `+0x4`, and counters at `+0x8/+0xC`.
4. Later in the same routine, `0x43B616–0x43B6A1` iterates that backing pointer array and applies the HP, `+0x2D8`, and EXP checks before incrementing the number of actual XP candidates.

This establishes a direct construction relationship: in modes 0 and 3, the candidate-processing array is populated from the raw `+0xD0` sequence through a bounded capacity-5 container. It does **not** establish that the raw sequence or this 5-entry staging container contains every fairy spawned by additional NPC decks or arena triggers. The fixed capacity makes that completeness question especially important; overflow/rotation behavior and the number of simultaneously represented participants must be checked before treating it as a universal roster.

The divisor pass at `0x43BBCA–0x43BC04` still traverses the raw `+0xD0` sequence directly and counts non-null entries with `+0x2D8 != 0`. It is therefore not the same traversal as the later bounded queue's XP-award candidate pass. No equivalence between the divisor count and the candidate count is assumed.

## 9. Follow-up: the raw `+0xD0` sequence is a participant registry

Additional callers of the iterator helper `0x42386B` clarify the role of the raw sequence:

- `0x4227C1` clears owner counters `+0xAC`, then iterates the collection at `owner+0xD0`. For each element at iterator field `+0x1C`, it obtains the fairy pointer at `participant+0x284`, reads current HP at `fairy+0x5C`, and increments `owner+0xAC` only when HP is nonzero. This is a live-participant count over the same collection layout.
- `0x422812` resets iterator/collection state and walks the same `owner+0xD0` collection, calling a virtual cleanup method on each element.
- `0x4237C8` and `0x4237E5` are further passes over the same collection; the former calls `0x42F7C4` on each element, while the latter reads the associated fairy's HP and maximum HP getter to process living participants.
- The iterator uses `0x42386B` as its availability/advance test and stores the current element at `iterator+0x1C`.

This supports describing `owner+0xD0` as a battle participant registry, with participant objects that expose a fairy object through `+0x284`. It does not prove that the registry includes every script-created or support fairy in all encounter types; the registration callsites that populate this registry are still to be found.
