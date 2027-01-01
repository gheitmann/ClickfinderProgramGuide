# Clickfinder ProgramGuide — MediaPortal 1.39 port

## Original project

- Original repository: https://github.com/Scrounger/clickfinder-programguide
- Original author(s): Scrounger
- Licence: See the upstream repository (no separate licence file in the imported tree).
- This repository is an unofficial MediaPortal 1.39 port maintained by the
  Mediaportal-Plugin-Team. All credit for the original work remains with its authors.

Unofficial MediaPortal 1.39 port of **Clickfinder ProgramGuide** by Scrounger
(upstream: <https://github.com/Scrounger/clickfinder-programguide>, HEAD of 12 February 2014,
version 1.6.4.0).

| Item | Value |
|---|---|
| Port version | 1.6.4.1006 (AnyCPU, .NET Framework 4.7.2, built against MediaPortal 1.39.0.0) |
| Package | `dist/ClickfinderProgramGuide-1.6.4.1006-MP139.mpe1` — 4 payload entries, 490,997 B, SHA-256 `63e6744525ba400f7e095d3279aae40ffc50bd6d80d0162a23ac72f6e24324a8` |
| Plugin DLL | `bin/Release/ClickfinderProgramGuide.dll` — 673,280 B, AssemblyVersion 1.6.4.1004, `CompatibleVersion("1.39.0.0", "1.1.6.27644")` |
| Main payload | `%Plugins%\Windows\ClickfinderProgramGuide.dll`, `%Plugins%\Windows\enrichEPG.dll` (1.6.4.1, `NeverOverwrite`), `%Base%\TvdbLib.dll` (0.8.8.0, AnyCPU, `AlwaysOverwrite`), `%Language%\ClickfinderPG\de.xml` |
| Skin files | None: the window layouts are maintained by the MediaPortal 1.39 skin projects |
| Requirements | MediaPortal 1.39 (x86 or x64); TV Movie EPG Import++ must have imported TV Movie programme data (`TvMovieProgram` table in the TV database). The Clickfinder database path (`tvdaten.mdb`) is only used for poster images. |

## What was changed for 1.39

- `Clickfinder ProgramGuide.vbproj`: target framework v4.0 → v4.7.2, MP references reduced to the 1.39
  assemblies (`Core`, `Dialogs`, `Utils`, `Common.Utils`, `Databases`, `TVDatabase`, `TvBusinessLayer`,
  `TvControl`, `TvLibrary.Interfaces`, `TvPlugin` 1.39.0.0, Gentle 1.5.0.29113), removed the obsolete
  `WindowPlugins` and `Configuration.exe` references, reference to `External\enrichEPG.dll` (1.6.4.1).
- `My Project/AssemblyInfo.vb`: `CompatibleVersion("1.4.0.0", …)` → `"1.39.0.0"`, version 1.6.4.999.
- `Class/CPGsettings.vb`: all `Setting` getters are null-safe (return type defaults when a setting was not
  loaded, e.g. TV server/database unavailable) so `PreInit()` no longer throws `NullReferenceException`.
  This does not change behaviour when the settings load normally.
- The old `ClickfinderDB.vb` (Microsoft Jet OLEDB 4.0) is **already fully commented out upstream**; the
  current plugin reads the guide from MediaPortal's TV database via `enrichEPG`/TvBusinessLayer, so there
  is no 32-bit Jet native dependency left. The former "blocked by 32-bit Jet" classification was based
  on the old code and is obsolete.
- No source changes were needed in the GUI windows; the VB code compiles against 1.39 as-is after the
  reference/compat update.
- 1.6.4.1001: `GuiHighlights.vb` (`FillMovieList`) no longer throws `ArgumentException` from
  `List.GetRange` when fewer highlight movies are available than list slots (5 with TagesTipp, 6
  without) or when no TagesTipp (`TVMovieBewertung = 4`) exists.
- 1.6.4.1004: Clickfinder 5.x leaves the detailed rating string
  (`Sendungen.Bewertungen`) empty, so TV Movie EPG Import++ stores `program.starRating = -1`
  for imported programmes and the Movies views/categories filtering on `starRating >= 1`
  returned 0 rows. The filter now also accepts the editorial rating in
  `TvMovieProgram.Kurzkritik` ("N von 5 Sterne"); legacy category SQL stored in the database is
  rewritten when loaded.
- 1.6.4.1003: the in-memory TV group filters in `HighlightsGuiWindow.FillMovieList`,
  `HighlightsGuiWindow.FillHighlightsList` and the BasicHome overlay compared `GroupNames` with the
  configured group name; an empty value or `All Channels` matched no channel, so Highlights and the
  overlay stayed empty. Both now mean no group filter (same rule as the SQL filter in 1.6.4.1002);
  the filter menus in Items and Categories include `All Channels` again.
- 1.6.4.1002: an empty TV group setting or `All Channels` no longer filters out all programmes.
  `GuiItems.GetSqlCPGFilterString` always appended a channel-group subquery, so an empty
  `ClickfinderStandardTvGroup` (or any group name not present in the TV server) produced
  `channelgroup.groupName = ''` and 0 rows in the Items and Categories views. The group filter is now
  omitted (placeholder `1=1`) for an empty value or `All Channels`; the group lists in `Setup.vb` and
  `EditCategorie.vb` include `All Channels` and select it when the stored value is empty.

- 1.6.4.1007: `GuiDetail.vb` no longer assumes the optional CoverFlow control (skin control 10).
  The 1.39 Apollo/Ares detail layouts ship no CoverFlow, so `_Coverflow.Clear()` in
  `DetailGuiWindow.OnPageLoad()` threw a `NullReferenceException`; every `#Detail*` property
  stayed unset and the window showed the raw property tokens. CoverFlow access is now
  skipped when the control is missing, `ShowCPGDetails()` guards a missing programme, and
  the properties are filled again.

## Build and package

```powershell
python tools\build.py            # VS BuildTools MSBuild, refasm path C:\OpenCode\mp-tools\refasm\pkg\build
python tools\build_template.py   # packaging\template.xml
MpeIndex.exe packaging\template.xml packaging\indexed.xml
python tools\package.py          # dist\ClickfinderProgramGuide-1.6.4.1004-MP139.mpe1 + .sha256
```

## Runtime test (MediaPortal 1.39, .NET 4.7.2)

| Client | Result |
|---|---|
| x64 portable client | `PluginManager: '…\Plugins\windows\ClickfinderProgramGuide.dll' file version: 1.6.4.999`; plugin loaded and initialized; `Window: ClickfinderProgramGuide.ClickfinderProgramGuide.StartGuiWindow init` and `HighlightsGuiWindow init` after opening window ID 165654465; no compatibility/type-load errors |
| x86 portable client | `PluginManager: … file version: 1.6.4.999`; plugin loaded, `PreInit` ran without exception |
| Sandbox install/uninstall probe | 98 payload entries installed and removed, 0 leftover files, 0 changed pre-existing files |

Known limits in the test clients: they contain no TV Movie programme table, so the BasicHome overlay
query logs a SQL error (`TvMovieProgram` missing) and the plugin's "Clickfinder database offline" path is
not exercised beyond startup. A full guide test needs a TV database populated by TV Movie EPG Import++
and the Clickfinder image/database folder. TvdbLib 0.8.8.0 is shipped rebuilt as AnyCPU in the MediaPortal base folder (%Base%\TvdbLib.dll); the original upstream copy was x86-only, which failed in the x64 client with `Failed to locate assembly TVdbLib`.

## Credits

Original plugin: Scrounger, <https://github.com/Scrounger/clickfinder-programguide> (see `NOTICE.md`).
`External/enrichEPG.dll` is version 1.6.4.1 from the official TV Movie EPG Import++ repository
(<https://github.com/Mediaportal-Plugin-Team/TV-Movie-EPG-Import-PP>).

<!-- final-verification-screenshots -->
## Screenshots

Curated fullscreen screenshots from the MediaPortal 1.39 end-to-end verification (ClickfinderProgramGuide, x64, 1920x1080, seeded test data):

| Skin | View | Screenshot |
| --- | --- | --- |
| Apollo | Interaction state | ![ClickfinderProgramGuide - Apollo - Interaction state](docs/screenshots/x64-Apollo-interact-02.png) |
| Apollo | Main window | ![ClickfinderProgramGuide - Apollo - Main window](docs/screenshots/x64-Apollo-main-01.png) |
| Ares | Interaction state | ![ClickfinderProgramGuide - Ares - Interaction state](docs/screenshots/x64-Ares-interact-02.png) |
| Ares | Main window | ![ClickfinderProgramGuide - Ares - Main window](docs/screenshots/x64-Ares-main-01.png) |
| Apollo | Detail window | ![ClickfinderProgramGuide - Apollo - Detail window](docs/screenshots/x64-Apollo-detail-03.png) |
| Ares | Detail window | ![ClickfinderProgramGuide - Ares - Detail window](docs/screenshots/x64-Ares-detail-03.png) |
