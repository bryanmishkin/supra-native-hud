# HU named-resource delivery investigation — 2026-12-02

## Result

The recovered `HmiGen_FilesRemoteService.xml` defines a File Browser UI, not a filesystem RPC server. The same stock HU package contains a real DataExchange service, but the traced adapters handle PIA, navigation KMZ files and VRS. This does **not** establish external artwork admission into the receiver TestBmp named provider.

## Evidence and provenance

Private fixture directory: `outputs/v3-external-named-producers-2026-12-02` in the parent workspace. Sources were read from the already extracted HU SWFL `swfl_00002720.bin.007_095_001`; this is the HU image, not a claim of receiver 008 execution. The original archive and firmware were unchanged.

- `HmiGen_FilesRemoteService.xml`: FIL record offset `0x27b4fa81`, length 711; SHA-256 `010e07d2be471bca693e9d99791cac20f8d837ffae0b5c509e2280972dbc169e`.
- `libhmiremoting.so`: FIL record offset `0x27054d90`, length 7,183,340; SHA-256 `cf4b7685a563b69b0626ab75493e3adf3782b29be75d161e7def801ed4d7c1b6`.
- XML contains list model 1, execute action 2, state 3, Root list component 4. It contains no receiver mount, package provider, or network service endpoint.

## Native selector execution

`tools/v3_named_admission/verify_dxs_adapters.py` loads the original ELF segments into Unicorn and executes `CDataExchangeService::getDxsAdapter` at `0x2700ac`.

| Functionality | Adapter slot | Native initialization call |
| --- | --- | --- |
| 1 | this+0x7c | CPiaDxsAdapter, 0x2770b4 |
| 2 | this+0x80 | CMapDxsAdapter, 0x27c10c |
| 4 | this+0x84 | CVrsDxsAdapter, 0x27ecac |

Selectors 0, 3, 5, 6, 7 stop at the assertion boundary. Valid selector execution uses no intercepted calls. A separate initializer segment verifies calls and pointer stores, but substitutes allocation and constructor bodies explicitly; it does not establish plugin startup or live transport. Reproduction requires private image and Python packages pyelftools/unicorn:

```sh
python tools/v3_named_admission/verify_dxs_adapters.py --image /private/path/libhmiremoting.so --output /private/path/dxs-native-adapters.json
```

## Actual file destination and ownership

Map adapter global initialization at `0x27b998` constructs prefix `/mnt/share/nav/` from string `0x5bc68b` and suffix `.kmz`. The prefix lives at `0x6dbf3c`. `initDownload` formats `%s%d%s` using prefix, session ID, suffix at `0x27a96c`; it opens the resulting file at `0x27ab4c`. `downloadNextChunk` calls `COSFile::write2` at `0x27a8a4`. Finalization closes the file at `0x27a2fc`, then writes its filename and terminator to the result stream. It does not call the receiver named provider here.

The existing capture `outputs/car-session-consolidated-2026-11-16/nav-mounts.txt` maps `/mnt/share` to `/net/hu-omap.nbtevo/dev/hd0t178` as QNX6. This establishes the observed HU filesystem backing; the word “share” is not evidence that the receiver mounts it. Existing process captures show NavigationBasic and NavNBTEvoController reading `/mnt/share/nav` configurations.

`onEvent_MapImportRequest` at `0x279640` obtains its service object from adapter+0x28 then offset `0x74f4`; it calls sender-handle allocation at `0x30a2cc` and a serialized request builder at `0x44e718`, which uses operation 6 through `0x3088f8`. The constructor queries `IPlatformService` through `0x27bcc0` (literal at `0x597ed7`), obtains its navigation proxy via vtable+0x1c with argument 0, and stores it at adapter+0x28. Assertion literals explicitly name `m_pPxyNavigation` and “Failed to get Navi proxy!”. The separate adapter+0x2c proxy obtained via vtable+0x5c with argument 2 is `m_pPxyMapControl`. Thus this request is nested in the HU navigation proxy. Its final transport endpoint is not established by this trace. Do not label it receiver named-resource admission.

Other adapter ownership evidence:

- PIA constructors register a `CPxySystemFunctionPIA::EPIARequestReturnCode` delegate; transfer data is copied into a local buffer stream.
- VRS upload opens a COSFile at `0x27e7d8`, reads at `0x27e95c`, and deletes its current file during finalize. Its download handler asserts.
- Map upload handler asserts. Named exports include `download_Datachunk_KMLMapWidgets`; this is not a generic Candera resource registration contract.

PLT-resolved direct calls are preserved in private `dxs-adapter-calls-resolved.json` and `dxs-producer-calls.json`. Unsupported directions were not forced past assertions.

## Remaining bounded question

The nested object is now resolved to the HU navigation proxy. A further route would need evidence that its registered producer forwards named asset packages to the receiver; the traced KMZ destination and navigation import do not supply that evidence. A working HU file transfer by itself is insufficient. No network transaction, receiver package admission, full-area rendering, or continuous update acceptance is claimed by this test.

No physical vehicle, installed V1/V2, or firmware was modified. OEM binaries/XML remain private and are excluded from Git.

## Follow-through to logical registration and transport boundary

The stock proxy constructor at `0x461d74` passes FBlock `0x52` through `0x4aa19c` and `0x310de4` into `0x3132f0`; instruction `0x313364` stores it at proxy+0x36. The native binding routine at `0x45c7b8` registers object+0x74f4 as function `0x0cb3` through `0x308738`. Together with the request builder this identifies the logical navigation request as FBlock 0x52, function 0x0cb3, operation 6.

The header builder at `0x3088f8` reads target address from proxy+0x34, FBlock from +0x36, instance from +0x37, and function from child+0x18. It requires a live transport object at proxy+0x30. The constructor initializes that transport to null and the target to 0xffff. Consequently the static original image supplies a concrete logical registration, but **not the subsequently selected runtime transport endpoint**. Establishing that endpoint requires the platform binding/registration state for this specific proxy, not a guessed network address or an arbitrary request.

The captured navigation startup configuration independently assigns the HU navigation processes a DSI address and requires `/mnt/share/nav`; it does not map this FBlock request to that endpoint. The archive HU library and captured filesystem evidence have separate provenance, with no matching-version assertion. `map-import-logical-endpoint.json` records exact private-source hashes and the unresolved dynamic fields. The mount investigation also retains private evidence at `outputs/v3-vfs-stock-service-2026-12-02/hu-share-mount.json`; the authoritative source for this report is the captured mount table named above.

This bounds the investigated DXS branch to navigation KMZ delivery/import. It does not establish that every external named-resource path is impossible.
