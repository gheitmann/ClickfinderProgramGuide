# Clickfinder ProgramGuide 1.6.4.999 – Port Worksheet (MediaPortal 1.39)

## Summary

The upstream plugin is a VB.NET project targeting .NET 4.0 / MediaPortal 1.2–1.6 (source last changed
2014). It was classified as blocked for 64-bit because of **Microsoft Jet OLEDB 4.0** (32-bit provider
only). On inspection the Jet code (`Class/ClickfinderDB.vb`) is **entirely commented out** in the current
upstream source; the active plugin reads programme data through `enrichEPG` (TV Movie EPG Import++) and the
MediaPortal TV database. The compiled 1.6.4.0 plugin and `enrichEPG` were already IL-only assemblies; the
only 32-bit file in the old output folder was `TvdbLib.dll` 0.8.8.0, which the plugin does not reference
directly.

## Build result

| Step | Result |
|---|---|
| Compiler | Visual Studio BuildTools 18 MSBuild, VB.NET compiler, `TargetFrameworkRootPath` = extracted net472 reference assemblies |
| Old refs | MP 1.6.0.0 Core/TVDatabase/TvBusinessLayer/TvPlugin/Utils/Common.Utils/Dialogs, Gentle 1.5.0.29113, `enrichEPG` 1.6.3, `WindowPlugins` (removed in 1.39) |
| New refs | MP 1.39.0.0 equivalents from the production x64 installation, `enrichEPG` 1.6.4.1 from TV Movie EPG Import++ |
| Result | **0 compile errors**; warnings only for obsolete `_loadParameter` and 4 × MSB3270 (x64 reference architecture vs AnyCPU build) |
| Output | `ClickfinderProgramGuide.dll` 671,744 B, ILONLY (AnyCPU), AssemblyVersion 1.6.4.999, references MP 1.39.0.0, Gentle 1.5.0.29113, `enrichEPG` 1.6.4.1 |
| Compatibility | `CompatibleVersion("1.39.0.0", "1.1.6.27644")`; `UsesSubsystem("MP.Config")`, `UsesSubsystem("MP.SkinEngine")` unchanged |
| Robustness fix | `CPGsettings` property getters return type defaults if the backing `Setting` is `Nothing` (47 getters + `ClickfinderDataAvailable`), preventing `NullReferenceException` in `PreInit` when TV server settings are unavailable |

## Runtime verification

- **x64 client**: plugin loaded (`file version: 1.6.4.999`), `PreInit` ran without exception, window
  `165654465` opened (`StartGuiWindow init`) and immediately activated `HighlightsGuiWindow init`; a
  `GUIDialogOK` appeared because the test environment has no Clickfinder/ TV Movie data. Skin files were
  copied temporarily from `MediaPortal/Skin/Titan` into the Ares test skin; log noted missing
  `common.overlay.xml` as a skin import of the legacy Titan files, not a plugin failure.
- **x86 client**: plugin loaded (`file version: 1.6.4.999`), `PreInit` ran without exception.
- **Gentle.config**: test clients needed `Gentle.config` in their data folder; in a normal MP installation
  the TV plugin provides/uses the configuration file there.
- **Known environment limits**: test clients have an empty TV database (no `TvMovieProgram` table), so the
  BasicHome overlay SQL query logs an error and no guide entries can be displayed; the Clickfinder database
  file check (`ClickfinderDatabasePath`) and poster images need a real Clickfinder installation. TVDB
  enrichment stays unavailable in x64 because the upstream `TvdbLib` is x86-only and not shipped.
- **Sandbox install/uninstall probe**: 98 payload entries installed and removed, 0 leftovers, 0 changed
  pre-existing files.

## Package

`dist/ClickfinderProgramGuide-1.6.4.999-MP139.mpe1` — 98 entries, 11,247,337 B, SHA-256
`8157003fd68d9f65678b967a98bcdf12c3207653aabea02adefa67f43f344133`.

Main group: `%Plugins%\Windows\ClickfinderProgramGuide.dll` (AlwaysOverwrite),
`%Plugins%\Windows\enrichEPG.dll` (NeverOverwrite), `%Language%\ClickfinderPG\de.xml`.
Optional group (default off): legacy 2014 skin files for Titan, StreamedMP and DefaultWide under
`%Skin%\<Skin>\`.
