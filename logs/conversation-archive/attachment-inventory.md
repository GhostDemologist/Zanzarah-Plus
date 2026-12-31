# Инвентаризация вложений архива бесед

**Дата:** 2027-01-01  
**Источник:** `research-temp/Logs_dump/export_manifest.json`, `library_files.json`, `conversation_asset_file_names.json`, Git tree `main`.  
**Назначение:** точная навигация от сохранённого файла к исходной беседе и сообщению. Наличие записи в этом реестре не означает, что вложение уже содержательно исследовано.

## Сводка

| Категория | Количество |
|---|---:|
| Файлы `.dat` в экспорте | 80 |
| Файлы `.dat`, сопоставленные с library metadata | 80 |
| Файлы `.dat`, присутствующие в Git tree | 80 |
| Metadata records всего | 103 |
| Metadata-only records без `.dat` в экспорте | 23 |
| Metadata records с Conversation ID вне инвентаризации 45 бесед | 0 |

Все 103 metadata records относятся к одной из 45 сохранённых бесед. Для всех 80 файлов `.dat` установлены исходное имя, Conversation ID, message ID и Git blob SHA.

## 1. Сохранённые файлы

| Файл в экспорте | Исходное имя | Тип | Размер, B | Conversation ID | Message ID | Git blob SHA |
|---|---|---|---:|---|---|---|
| `file_00000000d1f481f4bab66a8df5d4733e.dat` | `_fb0x01.fbs` | fbs | 126,591 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `e720ee9a-b183-4823-b7f0-d1076de18308` | `84d0d0bb567c9941e9393b7ca74c8e1ed87d38b3` |
| `file_00000000cdc081f4b697bd0697736615.dat` | `_fb0x01.rar` | rar | 12,481 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `72406b48-7a53-41e1-8964-5e63095fff35` | `c06482f8722eceeef91b53fdc3ec9884db7313ff` |
| `file_000000000ba881f4b7098972f7a989a2.dat` | `_fb0x01(1).fbs` | fbs | 128,851 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `71ebe352-02c3-49e4-8786-966f46f39ced` | `35524fdf8c5b97fb020a1130c55f62aabe42b95e` |
| `file_00000000cb1881f4b4a324da6227a90b.dat` | `_fb0x01(2).fbs` | fbs | 128,851 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `a5975c3d-cc93-463a-b799-5c396d41c10f` | `35524fdf8c5b97fb020a1130c55f62aabe42b95e` |
| `file_00000000f914820ab3edfb59279c7bee.dat` | `_fb0x01(3).fbs` | fbs | 128,851 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `f3f8da7a-7a4c-4a06-9201-e08e2b59689f` | `35524fdf8c5b97fb020a1130c55f62aabe42b95e` |
| `file_000000000d6c820aa9d9e194fbeca68f.dat` | `_fb0x01(4).fbs` | fbs | 128,851 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `a092aaaa-e2cc-47f8-b361-6b1953436dcd` | `35524fdf8c5b97fb020a1130c55f62aabe42b95e` |
| `file_00000000adb4820abad69587fed63b78.dat` | `exe_diff_ranges.csv` | csv | 14,450 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `39b90aea-3876-4f37-bc32-f6421f657a73` | `de59ed76ed44ebc4d930d215e278c6ef5e9ae37c` |
| `file_00000000b1d0820a84a9b0d937cec34d.dat` | `exe_diff_report.txt` | txt | 38,368 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `39b90aea-3876-4f37-bc32-f6421f657a73` | `bae6bdda48650d5b805701642e66c2076b657569` |
| `file_000000005d48820ab7a09669bded2501.dat` | `fb0x003_rasshifrovka(1).xlsx` | xlsx | 57,320 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `8d9f3f5d-8bf6-43fc-85f2-b5df3d6584ac` | `5b3750478411746c36ec264e882415d4081d2af0` |
| `file_00000000072c8243a19922b63088b338.dat` | `fb0x004_rasshifrovka.xlsx` | xlsx | 29,768 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `544315d8-f416-4f1d-9aae-d810bf3c1453` | `a054855e4b84c809b1bfadb5a35c87a6d2a82c9c` |
| `file_0000000053e881f4883c1a542a5e1f8c.dat` | `fbx0s01(1).xlsx` | xlsx | 449,657 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `71ebe352-02c3-49e4-8786-966f46f39ced` | `388ec2d345554a7c5143c0b1338b7194406a0601` |
| `file_000000001b3881f6acad196156ad9013.dat` | `Modded fbs01.fbs` | fbs | 128,851 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `443d6cff-a256-4fed-8e59-8d0b262477ce` | `35524fdf8c5b97fb020a1130c55f62aabe42b95e` |
| `file_000000009810820a8f8b8ea7d301b9f9.dat` | `source_exe.exe` | exe | 2,527,232 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `1c219e66-151a-4390-b276-0057319c3a38` | `54ce79ae52748a4b1eb4ed1adc6fe62246a49b99` |
| `file_000000000154820a9491d108620f4f12.dat` | `spell_behavior_index_map.xlsx` | xlsx | 14,270 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `c141e546-a277-41d8-866a-65d7b964bb91` | `60c5637e5293505eea5fd32e19715c78cad5b373` |
| `file_000000009dc0820a953b9684d1608d11.dat` | `Tablitsa_effektov_zaklinaniy(1).xlsx` | xlsx | 15,334 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `8b3cfc4e-d74e-4ceb-884c-4c0970176d31` | `37b48982c2bd625a413db15cd94e67bb3902847e` |
| `file_00000000cd94820aac29ed1ebdab7bf1.dat` | `zanthp.1366x768.exe` | exe | 2,437,120 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `1c219e66-151a-4390-b276-0057319c3a38` | `8ffdccc1025529c33882cca6937048e7180efb87` |
| `file_00000000e84c81f49bd08a50a1deeb1c.dat` | `Таблица опыта упрощённая (0-1300).xlsx` | xlsx | 802,753 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `cbe1a36c-be26-4ad3-8532-269774013ead` | `49f6db30e3f9926988d1be94000fa53348884f9a` |
| `file_00000000cb9081f4b4ffe5eb019cbe91.dat` | `2b3cc9aa7c25f38ae828379b90f0af9c3ea79f9958501d00227ae29b6c607c69-2026-11-01-03-00-45-38f7549e4d7b48329774d5cc51ff1ca8.zip` | zip | 13,989,962 | `6ae69e60-e8bc-83eb-9dbf-5c1b8b763102` | `78f1a466-ac48-45e8-9496-96019b1932e1` | `b530d3a5d026c94c743fb77c08f4aa3e6be3d571` |
| `file_000000006f3c822f88033e83f501bab8.dat` | `2b3cc9aa7c25f38ae828379b90f0af9c3ea79f9958501d00227ae29b6c607c69-2026-11-01-03-00-45-38f7549e4d7b48329774d5cc51ff1ca8(1).zip` | zip | 13,989,962 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `9a313dad-6dec-4d1a-8445-e79729efda10` | `b530d3a5d026c94c743fb77c08f4aa3e6be3d571` |
| `file_00000000921881f4a906d27422fbcbab.dat` | `wizform.cfg` | cfg | 2,235 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `59bd62d3-c6c3-4787-9a96-378e95df9a50` | `3fe5f61a3ffab4b49b65caf72d4da5b13f293c7a` |
| `file_00000000ad3481f59592676e487e54a3.dat` | `zanthp_itemfx_candidate_notes.txt` | txt | 2,773 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `c08c596c-08ed-46b1-98c9-64f897b905b1` | `df5282e8e20e83ed051e4449e765a1489f285ff5` |
| `file_0000000060b0820ab9f6aad80713ad79.dat` | `zanthp.1366x768_itemfx_candidate(1).exe` | exe | 2,441,216 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `00d50444-47e3-4aca-ab12-066737f0f893` | `8ef5eab86e8b50d99ec64983e15b07c5662d61be` |
| `file_00000000848481f5bf79729f7166b49d.dat` | `zanthp.1366x768_resurrection_candidate(1).exe` | exe | 2,441,216 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `c44a682a-c808-4609-9924-232b1be15f97` | `e49e1ce5108d1167387356c7b53e5bb10c06407b` |
| `file_00000000b23881f88096caba64ca29b5.dat` | `zanthp.1366x768(1).exe` | exe | 2,437,120 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `6b67230e-9688-47a2-9fb5-79a507655f50` | `e6de871eb7310ef433f5dae4c498e0ce5a210d4c` |
| `file_00000000d6b4820a9539edb0a7167f2a.dat` | `Вставленный текст(3).txt` | txt | 23,812 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `c44a682a-c808-4609-9924-232b1be15f97` | `377309e454cb158850fd76531828dd9a91ace499` |
| `file_00000000385c822fb415fd75fe3b771e.dat` | `zanthp.1366x768_resurrection_candidate.exe` | exe | 2,441,216 | `6aedd965-ac54-83eb-9409-ad35715db7c1` | `33d65f6c-f207-4137-aea8-e8def2f9ec31` | `e49e1ce5108d1167387356c7b53e5bb10c06407b` |
| `file_000000001d9481f48594d7983dd6328d.dat` | `game.cfg` | cfg | 576 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `5f2b6d42-b2b3-4277-bad4-9543724df254` | `ff60ca6ccdf2841f0bc96748397cd27ecec7a8b1` |
| `file_000000006b2081f4830f9b599cdd13ff.dat` | `zanthp.1152x864.exe` | exe | 2,437,120 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `04b928b4-fe06-48e3-8649-b765e7cb1d59` | `946f479fe2ceed906130d04fa968978e93464045` |
| `file_00000000c42c81f4925cc9cc91a62858.dat` | `zanthp.1280x720.exe` | exe | 2,437,120 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `cea0a773-0e6a-4383-b777-a3162f628dad` | `c5e874cf61e1fc1eefc4086d921afc9cfb60c2d9` |
| `file_0000000016c48246bb5a678f9a92050b.dat` | `zanthp.exe` | exe | 2,166,784 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `cea0a773-0e6a-4383-b777-a3162f628dad` | `819e61afa37fc0a41a715c210b599b4966bd658e` |
| `file_0000000077a081f4b49e9e4b85f59410.dat` | `Zanzarah.exe` | exe | 323,584 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `cea0a773-0e6a-4383-b777-a3162f628dad` | `fe76d5d0fbcdc9a13d669c9a61e8cbfcfbe91a94` |
| `file_00000000f2d081f4a4ef594c36209962.dat` | `ZaznarahPreset.ini` | ini | 5,475 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `04b928b4-fe06-48e3-8649-b765e7cb1d59` | `907240828f5ffc2bf1988e976748b4a6d54b74d5` |
| `file_000000008bbc81f48939842104f4d90f.dat` | `изображение.png` | png | 59,265 | `6b1506b3-2ef0-83ea-9ef3-78b51c484323` | `206e36f8-0f82-43d1-a9de-0bb986390a4a` | `4bbfce9089a8821e6315f0be01d5b71cdfe5c99f` |
| `file_000000007864822f9f7f2c90d43be1c1.dat` | `ZanzarahRecompile_x86.zip` | zip | 105,267 | `6b152b76-2620-83ea-a07b-b4cf2646973e` | `d97189d3-c587-4d1e-82d2-c35ca3df6864` | `cbf855b6687bc38b3b73751924505a15d49d8998` |
| `file_000000000e8c822fbb08a7319dc054e3.dat` | `ZaLauncher.rar` | rar | 6,180,262 | `6b184181-04dc-83e9-aa7c-398df84a4b60` | `c75f64d5-3163-4696-9753-f0cc42539997` | `7605926c4e76bc7b2021ea2a7ac7e3a1a3810064` |
| `file_00000000c53c822fb1ea4ba4d84e217a.dat` | `zanthp.1280x1024.exe` | exe | 2,437,120 | `6b184181-04dc-83e9-aa7c-398df84a4b60` | `47380061-b2a3-469d-ae5a-843b4a6da35c` | `b70763c243c8ab47c40ab1788feabdbfcca0c87c` |
| `file_0000000039ac822fb96d449932d92575.dat` | `zanthp.1280x720_original.exe` | exe | 2,166,784 | `6b184181-04dc-83e9-aa7c-398df84a4b60` | `47380061-b2a3-469d-ae5a-843b4a6da35c` | `1067934550387621f2957cac7714de0152b719ea` |
| `file_000000005608822fb656fe1e1aa53f68.dat` | `zanthp.1366x768.exe` | exe | 2,437,120 | `6b184181-04dc-83e9-aa7c-398df84a4b60` | `7a12e4b9-875f-439e-8037-ecb12d4fc544` | `e6de871eb7310ef433f5dae4c498e0ce5a210d4c` |
| `file_000000007f44822f913cbe7466f0b142.dat` | `изображение(1).png` | png | 557,638 | `6b184181-04dc-83e9-aa7c-398df84a4b60` | `c6306256-526a-496d-a3cb-17e34fd22e5e` | `3a395e954b820bddc02c76fc55640c16f6b22e26` |
| `file_000000009ba8822fa487d60b13d9a5a4.dat` | `zanthp 2026-12-11 11-42-52-84.bmp` | bmp | 921,666 | `6b1ac621-9518-83e9-928b-8365b0871e37` | `7da9ea69-34fa-47fd-9644-7b3d35523f76` | `2d251937dc03a828bd0f134007f70201e49be464` |
| `file_00000000e63c822f868b7f34c8dccabd.dat` | `zanthp 2026-12-11 11-44-03-77.bmp` | bmp | 3,142,722 | `6b1ac621-9518-83e9-928b-8365b0871e37` | `7da9ea69-34fa-47fd-9644-7b3d35523f76` | `832fcf6925051f68686d049792c647b46df035f3` |
| `file_00000000d734822f94af60c7785ff387.dat` | `zanthp.1366x768_original.exe` | exe | 2,166,784 | `6b1ac621-9518-83e9-928b-8365b0871e37` | `b359532d-c774-4230-91c3-40e9c32044bb` | `ec4229334e687febce0371d6225cf3ef5930a554` |
| `file_00000000f08c822fa55f59ffcb9a23d0.dat` | `Hook_surface_trace.cpp` | cpp | 34,023 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `aefb4a63-8e50-4611-82c0-dc4217b93a7e` | `e75348c6305ab12ebcce6ddcb140935ac7239e32` |
| `file_000000006c34822fabd2c68bfbbb4198.dat` | `zanthp 2026-12-11 11-42-52-84(1).bmp` | bmp | 921,666 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `c0253228-2dd6-4cb1-8ebf-4f8923fe7bec` | `2d251937dc03a828bd0f134007f70201e49be464` |
| `file_00000000745c822f8dde977a5ada880c.dat` | `zanthp 2026-12-11 11-44-03-77(1).bmp` | bmp | 3,142,722 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `c0253228-2dd6-4cb1-8ebf-4f8923fe7bec` | `832fcf6925051f68686d049792c647b46df035f3` |
| `file_00000000f324822faaa9ec6f1db76b1e.dat` | `Zanzarah.log` | log | 41,033 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `d89a61ec-a47b-4a18-a8e1-88bdeaff5603` | `fd54c5bb2c9d2b2d9d59c5ed70c70cc9b29e092f` |
| `file_00000000c584822fa28a060792e17988.dat` | `zanthp.1366x768_xp60_fix_candidate.exe` | exe | 2,437,120 | `6b1bc7aa-8858-83ea-9343-c8475ddf43ae` | `355931d5-b15a-4b8e-98df-b4819b7c366f` | `1ea2a7dbe4bd537ba53e46bb2dc8c60f5a794d4c` |
| `file_00000000d928822fab91113a8402f58f.dat` | `ZanzarahRecompile_Modifications_Catalog_v0.1.md` | md | 26,738 | `6b1bc7aa-8858-83ea-9343-c8475ddf43ae` | `ff6c42c7-bb9f-4570-8f23-2e85c9de3425` | `fe73fd9d7e75d15453c82984ed700d74e6a3744e` |
| `file_00000000ea24822f95e3b47ecff3a9e2.dat` | `изображение.webp` | webp | 12,932 | `6b1bc7aa-8858-83ea-9343-c8475ddf43ae` | `5efac212-65ea-4785-83cc-45b44a0013d5` | `e6217ea52a067ade755b9a58930d955bc43f3ac4` |
| `file_00000000bef4820aa9c73fb5a7286348.dat` | `Zanzarah(1).log` | log | 901,252 | `6b1c26bd-180c-83e9-bf6a-d785d0343547` | `6faf0d25-ad2f-4fea-bbd2-cfa6f9fbb033` | `ee2cac3f8310322df278623d5bee2ca3e835b2ff` |
| `file_00000000d148822fb2c6f832649027c7.dat` | `ZanzarahRecompile_Modifications_Catalog_v0.2.md` | md | 31,232 | `6b1c26bd-180c-83e9-bf6a-d785d0343547` | `61a71acb-e996-4e5d-8bee-4f92b9b90ef9` | `0e80f80739f59255c515bbadc66b3f1a15391aac` |
| `file_00000000e7d4820a941e11d9b7b892c0.dat` | `Zanzarah_v3_primary_present_trace.patch` | patch | 13,703 | `6b1d18cb-f210-83e9-b4aa-3360de3843b4` | `dfd78765-b415-4110-a92b-544650d196e6` | `c3316aec7d31009c027fe4612ee0cdeaa9303305` |
| `file_00000000a0a8822fbfbf3c2a947fcc71.dat` | `Zanzarah(2).log` | log | 41,444 | `6b1d18cb-f210-83e9-b4aa-3360de3843b4` | `1e60e53a-61a6-4a56-95f0-9bff1000cead` | `4f6fb35da7e00652da7592ee6fd173831da3e6cb` |
| `file_00000000b460822f96c7dcbb2b185a37.dat` | `Zanzarah(3).log` | log | 131,555 | `6b1d18cb-f210-83e9-b4aa-3360de3843b4` | `3c02aacd-15c4-47fd-82f7-fdae796291a6` | `2d3f4fd92608f9e02684df008a388352051c121e` |
| `file_000000006540822f9f398f90c70b8fe3.dat` | `Zanzarah.ini` | ini | 1,069 | `6b1ea110-befc-83e9-83a5-b605404e4b98` | `9cff9dd4-8c87-4bf8-ad8e-0ab8fa7c5c3b` | `971896adcaf23d835b7d4ea8550847e8d5016c4c` |
| `file_000000002ec4822f971d400d5aa4e430.dat` | `Zanzarah(4).log` | log | 127,575 | `6b1ea110-befc-83e9-83a5-b605404e4b98` | `9614351e-cda3-44b6-84fa-2ff9470800c0` | `37bd10e32c63ecc934e8b650fb73160e7b302511` |
| `file_000000002188822f983d68cf53471f01.dat` | `Zanzarah(5).log` | log | 185,096 | `6b1ea110-befc-83e9-83a5-b605404e4b98` | `472a0b92-5212-4aba-8793-964ea3cdd9d7` | `686dea8de7b13be4f09e0d07da19340d9e809fc0` |
| `file_000000005a6c822fb9b82d5adc550636.dat` | `ZanzarahRecompile_v5_present_trace.zip` | zip | 64,780 | `6b1ea110-befc-83e9-83a5-b605404e4b98` | `b4e013c8-902b-4392-957e-7fd7d021eb56` | `1d946a3f0f8129d9f88d7daa2d349735994fdd6c` |
| `file_0000000017c8822f876edbc744b2a53a.dat` | `изображение(1).webp` | webp | 67,038 | `6b1ea110-befc-83e9-83a5-b605404e4b98` | `5df2ec55-a2da-48ec-8f49-d52805a5812b` | `06565a1234465492b61ca363bc6ea6e62324689f` |
| `file_000000001bac822f91c81a6606af83a5.dat` | `Screens.rar` | rar | 7,650,073 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `3b726b8d-3598-46a7-9c10-1881ae819ea1` | `75cf41e539cd1541b475dad8c0f2ac5799f9df01` |
| `file_000000002a14822f946578b21cb009e8.dat` | `System.zip` | zip | 9,654,433 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `7a61f068-f3f3-48f0-9512-f376d109b462` | `1b57d3dbf8a7efd91387e589a99939ed59deed06` |
| `file_000000005648822f9c4cfa7914f76a1a.dat` | `zanthp 2026-12-14 21-16-01-73.bmp` | bmp | 3,142,722 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `606e0013-f5b0-42ca-9df2-3d8f1f9dcb7e` | `c8d6ad7fbed9721ab4c95708c5b64cf2365fd2c9` |
| `file_000000004888822fbeaa53dc633e1bc8.dat` | `zanthp 2026-12-16 20-28-59-54.bmp` | bmp | 3,142,722 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `c1a5a3a9-7a60-41ac-b693-3115ff517f1e` | `cb25fd02065644df4804ec40c7d484f1e064f4e1` |
| `file_00000000e930822f8fabb538bf551bf4.dat` | `zanthp 2026-12-16 20-29-00-89.bmp` | bmp | 3,142,722 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `c1a5a3a9-7a60-41ac-b693-3115ff517f1e` | `f8e4947ac1b0d6a80d5d3590fc3aeefb9e72ef3c` |
| `file_00000000f8fc822f983ebca24721d7cf.dat` | `Zanzarah(6).log` | log | 185,096 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `ed79cb78-9dfd-4ee5-a259-4969cdece0c2` | `686dea8de7b13be4f09e0d07da19340d9e809fc0` |
| `file_000000003a74822fa42ed407695efcf1.dat` | `Zanzarah(7).log` | log | 2,091 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `f674edf9-a893-44cb-bc16-788b5a8d424c` | `9969bebbd57faa4c8f81959adb2eb8fa2782b892` |
| `file_000000003d9c822fb052e712eff8c0b8.dat` | `Zanzarah(8).log` | log | 227,920 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `606e0013-f5b0-42ca-9df2-3d8f1f9dcb7e` | `79c61335e4ce5bb73e9015de71e5382d4c386c9c` |
| `file_0000000097c8822f8d369478b58ae7a1.dat` | `Zanzarah(9).log` | log | 410,189 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `c1a5a3a9-7a60-41ac-b693-3115ff517f1e` | `105565e6db7db67129c921a45e82506d71de9a0e` |
| `file_00000000fb24822f8efc0d1fe54f07cc.dat` | `Zanzarah.log` | log | 192,009 | `6b1ff165-3f78-83e9-9108-f8b367041b74` | `95ed84fd-69b7-48b3-b65f-0d7595703777` | `0a896153914baec729b6efd71a5d6ed383a14014` |
| `file_00000000c408822f868eb9c08b020f25.dat` | `System(1).zip` | zip | 11,393,778 | `6b22d210-c224-83ea-a039-a75666906d16` | `d03ac707-da3e-4a60-91d1-dc00fde77821` | `2488502e0c83401a108e6d0060ae29c167c46aa3` |
| `file_000000002960822fa450a7832bf2093e.dat` | `Zanzarah candidate vs original report.md` | md | 10,832 | `6b22d210-c224-83ea-a039-a75666906d16` | `ca6ab909-dbb3-472e-adb9-b3daafc0453d` | `fa7d20b06baae5abbe0f6dcc064c4aaf53fde1b1` |
| `file_000000006eac822fb614aebc7bf8dec4.dat` | `Zanzarah menu layout report.md` | md | 9,885 | `6b22d210-c224-83ea-a039-a75666906d16` | `fa68b802-ca43-4fdb-b768-035d89198c9c` | `76b2051b4c9de5a963e80216e59bc75d9157babc` |
| `file_000000008fb091f4acb5d5fa6ba639d7.dat` | `Zanzarah(10).log` | log | 128,708 | `6b2e8551-9648-83e9-89ac-f52696ce7f48` | `c6afb4a3-598c-45a7-ba66-8bdee56d83b0` | `3aa66356b098ed80f83ab0c61ec29e9660bdc090` |
| `file_00000000989891f486cb6c1fdeadc5fc.dat` | `Zanzarah(20261228-123652).log` | log | 119,013 | `6b2e8551-9648-83e9-89ac-f52696ce7f48` | `1e69b768-3dee-4141-bc77-3532f6d4f16d` | `2bd168ddc4a48f844b45bdd4e9b27d86e21c1ef9` |
| `file_00000000dfec91f4aa5b6b7179895cfa.dat` | `Zanzarah(20261228-124024).log` | log | 119,013 | `6b2e8551-9648-83e9-89ac-f52696ce7f48` | `ed1620bc-4ac3-427e-99cc-713eba4a2d39` | `2bd168ddc4a48f844b45bdd4e9b27d86e21c1ef9` |
| `file_00000000c180922fb3ed5a68b6863a03.dat` | `изображение(2).webp` | webp | 45,834 | `6b2e8551-9648-83e9-89ac-f52696ce7f48` | `6f205dd8-6264-4d7a-b807-f22736d2751a` | `e6d37b91e159563922c3dd75b5e47fb5be0cdbdb` |
| `file_0000000038ec922fb4ccc191f193caad.dat` | `изображение(3).webp` | webp | 91,352 | `6b2e8551-9648-83e9-89ac-f52696ce7f48` | `6f205dd8-6264-4d7a-b807-f22736d2751a` | `f53e619a780cfd9591c4b73c89cc96cdf091d920` |
| `file_00000000276491f4b41168ad2a4f3885.dat` | `Zanzarah(20261228-125418).log` | log | 101,213 | `6b325934-7a00-83ea-ab70-7ebcfa31b6ff` | `3552fa7e-86c3-42f0-940a-125136d843dc` | `1c42ed5ca58b85fa42fc4edd33d277fce998d137` |
| `file_0000000055789210bd5c664a6a1e911e.dat` | `Вставленный текст.txt` | txt | 46,622 | `6b33416b-6ce4-83ea-807c-26ea13ae21d8` | `1abd2135-853e-4f14-8f94-a4ed1de781ca` | `4f664fe57d1848abc29b02521f8392e692b2596d` |
| `file_0000000095c8920a9a6b7dfe7cf9e6b3.dat` | `zanthp_itemfx_candidate_notes.txt` | txt | 2,773 | `6b34266e-80ec-83ea-9458-2e03bf2f4542` | `dc4444a3-a203-45ce-86f5-877dad8fe730` | `df5282e8e20e83ed051e4449e765a1489f285ff5` |

## 2. Metadata-only объекты

Следующие 23 записи присутствуют в `library_files.json`, но не имеют соответствующего файла в `export_manifest.json`. Они не должны считаться сохранёнными бинарными вложениями. В текущей сессии доступ к Library отключён, поэтому восстановить их payload через Files не удалось.

| Исходное имя | Тип | Размер, B | Conversation ID | Message ID | Metadata state |
|---|---|---:|---|---|---|
| `zanthp.1366x768_resurrection_candidate.exe` | exe | 2,441,216 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `bf9dae8b-d1ce-40c7-aa7c-52e01e3d8076` | created |
| `zanthp.1366x768_xp60_fix_candidate.exe` | exe | 2,437,120 | `6ae42d5c-7250-83ea-b810-e2a77cb9ebf1` | `9830a512-3805-40f8-be6b-5d6b641ad86e` | created |
| `zanthp.1366x768_itemfx_candidate.exe` | exe | 2,441,216 | `6ae8a72e-4dbc-83ed-8952-f61c843618f3` | `c08c596c-08ed-46b1-98c9-64f897b905b1` | created |
| `zanthp.1366x768_itemfx_enemyxp_prototype.exe` | exe | 2,441,216 | `6b1338f1-44b0-83ea-adb5-d7a0de399bad` | `20f37a9c-62e8-4032-9f2a-141e57019110` | created |
| `zanzarah_resolution_hook_mvp_source.zip` | zip | 8,019 | `6b152b76-2620-83ea-a07b-b4cf2646973e` | `85458fcf-24a2-4e58-b05d-31f8f8b0e539` | created |
| `chart-1.png` | png | 486,068 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `ae258ba0-1c3a-43d7-bd2b-75248fefe3f8` | created |
| `ZanzarahRecompile_v3_surface_trace_source.zip` | zip | 25,654 | `6b1bb805-fe00-83ea-96e8-0b8d5da9d0f7` | `aefb4a63-8e50-4611-82c0-dc4217b93a7e` | created |
| `ZanzarahRecompile_v3_present_trace_source.zip` | zip | 58,173 | `6b1d18cb-f210-83e9-b4aa-3360de3843b4` | `dfd78765-b415-4110-a92b-544650d196e6` | created |
| `chart-1(1).png` | png | 3,812,420 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `5c3a260f-f8d5-4133-a973-6e67e01d630c` | created |
| `chart-1(2).png` | png | 437,554 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `chart-1(3).png` | png | 363,984 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `b522c8a8-2ffb-4f5c-a4cd-d672cc7e8193` | created |
| `chart-1(4).png` | png | 411,434 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `1dce7692-ca55-4861-a836-71f513dae4ab` | created |
| `chart-1(5).png` | png | 258,696 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `19e8d325-a930-4645-afde-ae2090b06c4e` | created |
| `chart-2.png` | png | 600,062 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `chart-2(1).png` | png | 578,706 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `b522c8a8-2ffb-4f5c-a4cd-d672cc7e8193` | created |
| `chart-2(2).png` | png | 573,291 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `1dce7692-ca55-4861-a836-71f513dae4ab` | created |
| `chart-2(3).png` | png | 344,073 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `19e8d325-a930-4645-afde-ae2090b06c4e` | created |
| `chart-3.png` | png | 567,957 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `chart-3(1).png` | png | 398,832 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `b522c8a8-2ffb-4f5c-a4cd-d672cc7e8193` | created |
| `chart-4.png` | png | 841,527 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `chart-5.png` | png | 568,759 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `chart-6.png` | png | 742,392 | `6b1eaac0-711c-83e9-bfa5-a0950175591a` | `12b4cf1f-ea38-4831-9bc8-9ab4eb312a36` | created |
| `zanzarah_three_candidate_baseline.zip` | zip | 3,437,128 | `6b336375-0524-83e9-9ed5-708f1e1cde2c` | `aed3be0b-9d5e-4ea2-b21b-85b206de403a` | created |

## 3. Правила интерпретации

- Git blob SHA — идентификатор объекта Git, а не SHA-256 исходного файла.
- Conversation ID и Message ID взяты из `origination_thread_id` и `origination_message_id` в library metadata.
- Исходные имена берутся из library metadata; отдельный `conversation_asset_file_names.json` содержит только 66 отображений из 80.
- Metadata-only объект не равнозначен доступному файлу. До восстановления payload он остаётся только записью о вложении.
- Не удалять metadata-only записи и не считать их содержимое известным по одному имени.
- Содержательный статус каждого вложения должен быть добавлен после проверки самого файла и соответствующей тематической документации.


## 3. Содержательная проверка вложений — первый проход

Проверены байты и текстовое содержимое следующих вложений из research-temp/Logs_dump/ (не только их metadata):

| Исходное имя | Что фактически содержит | Статус первого прохода |
|---|---|---|
| Zanzarah.log | 388 строк runtime-лога инициализации DLL/DirectDraw. Зафиксированы включённые Graphics hooks, вызовы DirectDrawCreateEx, SetDisplayMode с исходными 640×480×16 и изменёнными 1366×768×32, а также 121 CreateSurface; завершение — detach при выходе процесса. | Содержимое прочитано. Это диагностический артефакт одного запуска, не доказательство универсального поведения. Для полноценной записи нужны условия запуска, точная версия DLL/EXE и сопоставление с соответствующим экспериментом. |
| Hook_surface_trace.cpp | Исходный C++ диагностического DLL-кода: инициализация из Launcher, чтение INI, IAT hook DirectDrawCreateEx, hooks IDirectDraw7 и диагностическая трассировка поверхностей. | Содержимое частично проверено. Это исходник конкретной диагностической версии; не следует автоматически считать его текущим исходником DLL. Нужна сверка с актуальными файлами DLL и историей коммитов. |
| exe_diff_report.txt | Текстовый отчёт сравнения source_exe.exe и zanthp.1366x768.exe: PE32/i386, SHA-256, размеры, секции и диапазоны различий с отдельными фрагментами дизассемблирования. | Содержимое прочитано выборочно. Отчёт является производным анализом; его выводы следует сверять с самими EXE и CSV. |
| exe_diff_ranges.csv | Таблица RVA/file offset/длины и байтовых различий между двумя EXE. | Содержимое прочитано. Машинно-проверяемый список различий; не самостоятельное объяснение назначения патчей. |
| zanthp_itemfx_candidate_notes.txt | Описание кандидата ItemFX/XP cap: базовый и выходной EXE, SHA-256, секция .itemfx, изменения jump table, логика effect 3 и guard для effects 1/8, статическая проверка и явно перечисленные непроведённые игровые тесты. | Содержимое прочитано. Сам документ прямо говорит, что кандидат не запускался в игре; нельзя классифицировать как подтверждённую рабочую модификацию. Сверять с docs/reverse-engineering/exe-analysis/itemfx-section-analysis.md и xp60-fix-candidate-analysis.md. |
| Вставленный текст(3).txt | Передаточный документ по исследованию регенерации HP: обработчики, адрес 0x49ACE2, исправление ошибочного адреса 0x46BCE2, анализ констант и список гипотез/следующих проверок. | Содержимое прочитано. Исторический контекст исследования; содержащиеся в нём адреса и интерпретации не становятся подтверждёнными без проверки первичного EXE. Сверять с текущей документацией анализа механик/EXE. |
| Zanzarah_v3_primary_present_trace.patch | Diff исходников проекта v3: добавление PresentTrace, hooks Blt/Flip primary surface, диагностические поля и изменения TESTING.md. | Содержимое прочитано. Исторический патч конкретного этапа; не эквивалент текущей реализации. Сверять с текущими Launcher/DLL и журналами AspectMode/PresentTrace. |

### Важные ограничения интерпретации

- Лог Zanzarah.log содержит наблюдения одного запуска. В частности, строка о фактическом режиме 1366×768×32 относится к этому запуску и не доказывает, что все режимы/драйверы ведут себя так же.
- Hook_surface_trace.cpp и patch-файл — разные уровни происхождения: первый является сохранённым исходником, второй — diff изменений другого набора исходников. Их нельзя объединять в один «текущий исходный код».
- zanthp_itemfx_candidate_notes.txt фиксирует статическую валидацию и прямо оставляет игровые проверки невыполненными.
- Текстовый отчёт и CSV сравнения EXE — производные артефакты. Для подтверждения байтовых фактов следует сверять указанные SHA-256 и сами бинарники, а для семантических выводов — дизассемблирование и контекст вызовов.
- Файл передачи контекста о регенерации содержит как исправления прежних ошибок, так и гипотезы. В архиве сохраняется его историческая роль; его нельзя без проверки переносить в профильную документацию как набор фактов.

Этот первый проход не является полной проверкой всех 80 вложений. Он подтверждает содержимое семи перечисленных файлов и задаёт приоритеты дальнейшей сверки. Для остальных файлов статус «не проверен» сохраняется, пока не выполнено чтение содержимого или надёжная проверка дубликата.


## 4. Повторяющиеся payload и диагностические логи — второй проход

### 4.1. Точные дубликаты по Git blob SHA

Сопоставление всех 80 строк инвентаря по Git blob SHA выявило 9 групп точных совпадений. Всего это 12 повторных записей сверх 68 уникальных payload. Это не означает, что исходные сообщения или attachment references дублирующие: один и тот же байтовый файл прикладывался повторно в разных сообщениях/беседах.

| Группа одинакового содержимого | Число записей | Интерпретация |
|---|---:|---|
| _fb0x01(1).fbs, _fb0x01(2).fbs, _fb0x01(3).fbs, _fb0x01(4).fbs, Modded fbs01.fbs | 5 | Пять имён/прикреплений, один и тот же payload размером 128 851 байт. Нельзя считать их пятью разными версиями FBS. |
| Два ZIP с именем, начинающимся на 2b3cc9aa… | 2 | Один и тот же архив 13 989 962 байта прикреплён дважды. |
| zanthp_itemfx_candidate_notes.txt | 2 | Повторная загрузка идентичного текста. |
| zanthp.1366x768_resurrection_candidate.exe и (1) | 2 | Один и тот же бинарный payload; суффикс (1) не обозначает другую сборку. |
| zanthp.1366x768.exe и zanthp.1366x768(1).exe | 2 | Один и тот же бинарный payload. |
| zanthp 2026-12-11 11-42-52-84.bmp и (1) | 2 | Идентичный скриншот. |
| zanthp 2026-12-11 11-44-03-77.bmp и (1) | 2 | Идентичный скриншот. |
| Zanzarah(5).log и Zanzarah(6).log | 2 | Идентичный лог размером 185 096 байт. |
| Zanzarah(20261228-123652).log и Zanzarah(20261228-124024).log | 2 | Идентичный лог размером 119 013 байт, несмотря на разные временные метки в исходных именах. |

SHA здесь — Git blob SHA, а не SHA-256 файла. Сопоставление одинаковых Git blob SHA надёжно доказывает побайтовое равенство содержимого внутри этого репозитория.

### 4.2. Логи запуска: содержательные различия

Проверены заголовки и конфигурационные строки ряда логов. Они отражают несколько разных этапов диагностики DirectDraw/AspectMode, а не один повторяющийся набор трассировки:

- Zanzarah.log (41 033 байта, файл file_00000000f324822faaa9ec6f1db76b1e.dat) — ранний лог с Graphics.Enabled=1, Width=1366, Height=768, BPP=32, Gameplay.Enabled=0; присутствуют DirectDrawCreateEx, SetDisplayMode и CreateSurface. Это один конкретный запуск.
- Zanzarah(1).log (901 252 байта, file_00000000bef4820aa9c73fb5a7286348.dat) — расширенная SurfaceTrace-трассировка Blt/BltFast/Flip/Lock/Unlock/GetAttachedSurface. В самом логе заявлено, что трассировка read-only и не меняет аргументы/результаты; это описание диагностического кода, не независимая проверка отсутствия побочных эффектов.
- Zanzarah(10).log (128 708 байт, file_000000008fb091f4acb5d5fa6ba639d7.dat) — AspectMode=2, ScaleUI raw=1, но effective ScaleUI=0; PresentTrace=1, TraceUIBlt=1. Лог фиксирует ветку, где UI scaling не включён в эффективной конфигурации.
- Zanzarah(20261228-123652).log и Zanzarah(20261228-124024).log — точные копии одного лога: AspectMode=2, ScaleUI=1, Graphics.Enabled=1, PresentTrace=0, UI scaling allowed at callsite 0x00507B42, viewport 1366×768. Это не два независимых запуска, несмотря на разные имена/время в названии.
- Zanzarah(20261228-125418).log — отдельный лог с AspectMode=0 и ScaleUI=0; он представляет другую конфигурационную ветку.
- Zanzarah(2).log и Zanzarah(3).log — разные логи с PresentTrace=0 и PresentTrace=1 соответственно; их нельзя сводить к дубликатам или использовать как один эксперимент.
- Zanzarah(4).log — использует старый ключ KeepAspect=1; Zanzarah(5).log и Zanzarah(6).log — идентичные логи с KeepAspect=1 и KeepAspectDiagnosticBars=1. Их следует читать как исторические стадии до/во время перехода к AspectMode, не смешивая с более поздними конфигурациями.
- Zanzarah(7).log — короткий ранний запуск с 1280×720 и более старым форматом конфигурации; Zanzarah(8).log и Zanzarah(9).log — более поздние трассировки AspectMode=2/ScaleUI=1 с различающимися размерами/содержимым.

В этом проходе зафиксированы начальные конфигурационные строки и отдельные маркеры. Полная семантическая разметка всех строк, ошибок, результатов Blt/Flip и итогов каждого запуска ещё не выполнена. Не следует делать вывод о стабильности AspectMode только по наличию строки VIEWPORT или успешной установке hook.

### 4.3. Конфигурационные вложения с ограничением чтения

- Zanzarah.ini (file_000000006540822f9f398f90c70b8fe3.dat) прочитан полностью: Launcher Mode=0, Graphics.Enabled=1, 1366×768×32, Gameplay.Enabled=0, Logging=1, LogSurfaces=1, PresentTrace=1. Комментарии файла описывают предполагаемую конфигурацию и назначение ключей; это не подтверждает, что все функции были реализованы или реально активны в конкретном запуске.
- ZaznarahPreset.ini (file_00000000f2d081f4a4ef594c36209962.dat) прочитан как конфигурация ReShade: содержит список эффектов/техник и параметры шейдеров. Это вспомогательная графическая конфигурация, не конфигурация Launcher/DLL.
- wizform.cfg и game.cfg не являются обычными UTF-8-файлами. Первичная проверка бинарных сигнатур и читаемых строк добавлена в §4.5; полного разбора структур CFG пока нет.

### 4.4. Статус FBS и таблиц

- Пять прикреплений _fb0x01(1..4).fbs и Modded fbs01.fbs имеют одинаковый Git blob SHA и являются одним содержимым. Исходное имя Modded fbs01.fbs не подтверждает наличие отдельной модифицированной версии.
- Вложение _fb0x01.fbs (126 591 байт) имеет другой blob SHA и не должно объединяться с группой 128 851 байт.
- FBS/XLSX payload требуют бинарного разбора; первичная проверка сигнатур и заголовков добавлена в §4.5. При повторном полном обходе Git tree ветки main (411 entries, truncated=false) не найдено ни одного файла с расширениями .fbs, .xlsx или .csv вне самих вложений .dat. Следовательно, упомянутая ранее папка research-temp/fbs и производные таблицы в текущем дереве main отсутствуют; для содержательного сравнения нужно найти другой подтверждённый источник/ветку или восстановить файлы из исходных вложений.



### 4.5. Дополнительная проверка бинарных сигнатур

Выполнено чтение бинарных payload через base64-представление GitHub и проверка декодированных байтов для двух CFG, двух FBS и двух XLSX. Это проверка фактического содержимого на уровне сигнатур/строк, но не полный разбор форматов.

- `game.cfg` (576 байт; blob `ff60ca6ccdf2841f0bc96748397cd27ecec7a8b1`) — не произвольный бинарный массив и не UTF-8-файл целиком. Внутри обнаружены читаемые маркеры секций `[ConfigInput]`, `[ConfigInputOptions]`, `[ConfigInputBindings]`, `[ConfigInputEnd]`, а также текстовый хвост с полями User/Date/Time/Computer. Между маркерами находятся бинарные поля и числовые значения. Это подтверждает структурированный смешанный бинарно-текстовый формат; назначение отдельных полей пока не установлено.
- `wizform.cfg` (2 235 байт; blob `3fe5f61a3ffab4b49b65caf72d4da5b13f293c7a`) — начинается с 24-байтового участка, который не выглядит как обычный текст; далее присутствуют повторяющиеся группы байтов с ограниченным набором печатных ASCII-последовательностей. Прямое чтение как UTF-8 не даёт осмысленного текста. Пока нельзя утверждать, является ли это шифрованием, кодированием, сжатием или специфической сериализацией. Для вывода нужен разбор структуры/сопоставление с кодом или известным форматом.
- `_fb0x01.fbs` (126 591 байт) и представитель группы `_fb0x01(1).fbs` (128 851 байт) имеют одинаковое начальное расположение полей и видимый ASCII-идентификатор `f052s21` по смещению 24, но различаются первыми 4 байтами и общим размером. Это подтверждает, что первый файл нельзя считать копией второго; само по себе совпадение префикса не доказывает версию формата или семантику различий. Остальные четыре файла в группе 128 851 байт уже подтверждены как точные дубликаты по blob SHA.
- `fb0x003_rasshifrovka(1).xlsx` (57 320 байт) и `fb0x004_rasshifrovka.xlsx` (29 768 байт) начинаются с сигнатуры ZIP `PK 03 04`, то есть являются XLSX-контейнерами Office Open XML, а не переименованными CSV/текстовыми таблицами. Содержимое листов, формулы, скрытые листы и связи с FBS в этом проходе не извлечены.

**Ограничение:** обнаруженные маркеры и сигнатуры не заменяют полноценный разбор CFG/FBS/XLSX. Не переносить предположения о назначении полей в профильную документацию до сопоставления с парсером, исходниками/реализацией или независимым экспериментом.
