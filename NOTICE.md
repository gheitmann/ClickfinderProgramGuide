# NOTICE

This repository is a fork of **clickfinder-programguide** by Scrounger:

- Upstream: https://github.com/Scrounger/clickfinder-programguide
- Imported commit: db56dc8 ("Version 1.6.4.0", upstream repository had no later commits at import)
- License: see the upstream repository (no separate license file was present in the imported tree)

Changes made by the MediaPortal 1.39 port (gheitmann, 15 December 2026):

- Target framework changed to .NET Framework 4.7.2, MediaPortal references switched to 1.39.0.0
  assemblies, obsolete `WindowPlugins`/`Configuration.exe` references removed, `enrichEPG` reference
  pointed to `External/enrichEPG.dll` 1.6.4.1.
- `CompatibleVersion` changed from 1.4.0.0 to 1.39.0.0, version 1.6.4.999.
- `CPGsettings` getters made null-safe for missing TV server settings.
- Added packaging scripts, bundle manifest, documentation and the English port worksheet.
- Added `External/enrichEPG.dll` 1.6.4.1 from the official TV Movie EPG Import++ repository
  (https://github.com/Mediaportal-Plugin-Team/TV-Movie-EPG-Import-PP); it is installed only with
  `NeverOverwrite` in the optional dependency set and remains the property of its authors.
