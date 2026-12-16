# -*- coding: utf-8 -*-
"""Build the MediaPortal 1.39 package template for Clickfinder ProgramGuide 1.6.4.1004.

The upstream repository has no .xmp2 manifest, so this generator creates a
full MpeCore manifest using the proven sections.xml and group/file layout of the
WorldWeather 1.39 package. Output: packaging/template.xml (index with MpeIndex ->
packaging/indexed.xml, then package with tools/package.py).
"""
from __future__ import annotations

import copy
import os
import uuid
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "packaging")
SECTIONS = os.path.join(PKG, "sections.xml")
OUT = os.path.join(PKG, "template.xml")
NS = uuid.UUID("c46a4f62-1f8f-4e0d-9d5f-3d0f6a1c2b77")
VERSION = (1, 6, 4, 1004)
PROJECT = next(
    os.path.join(ROOT, name) for name in os.listdir(ROOT)
    if os.path.isdir(os.path.join(ROOT, name))
    and any(f.endswith(".vbproj") for f in os.listdir(os.path.join(ROOT, name)))
)


def rel(path: str) -> str:
    return os.path.relpath(path, PKG).replace(os.sep, "\\")


def version(parent, major, minor, build, revision):
    for tag, value in (("Major", major), ("Minor", minor), ("Build", build), ("Revision", revision)):
        ET.SubElement(parent, tag).text = str(value)
    return parent


def dependency(items, kind, minimum, maximum, warn_only, message):
    item = ET.SubElement(items, "DependencyItem")
    ET.SubElement(item, "Type").text = kind
    ET.SubElement(item, "Id")
    version(ET.SubElement(item, "MinVersion"), *minimum)
    version(ET.SubElement(item, "MaxVersion"), *maximum)
    ET.SubElement(item, "WarnOnly").text = "true" if warn_only else "false"
    ET.SubElement(item, "Message").text = message
    ET.SubElement(item, "Name").text = kind
    ET.SubElement(item, "Condition").text = "None"


def add_group(items, name, display, checked, description, files):
    group = ET.SubElement(items, "GroupItem", Name=name)
    ET.SubElement(group, "ParentGroup")
    ET.SubElement(group, "DisplayName").text = display
    ET.SubElement(group, "DefaulChecked").text = "true" if checked else "false"
    ET.SubElement(group, "Description").text = description
    file_items = ET.SubElement(ET.SubElement(group, "Files"), "Items")
    for local, destination, update in files:
        item = ET.SubElement(file_items, "FileItem", InstallType="CopyFile",
                             SystemFile="false", Modified="true")
        ET.SubElement(item, "Param1")
        ET.SubElement(item, "UpdateOption").text = update
        ET.SubElement(item, "LocalFileName").text = local
        uid = uuid.uuid5(NS, local + "|" + destination)
        ET.SubElement(item, "ZipFileName").text = "Installer{CopyFile}\\{%s}-%s" % (uid, os.path.basename(local))
        ET.SubElement(item, "DestinationFilename").text = destination
    return group


def main():
    root = ET.Element("PackageClass")
    ET.SubElement(root, "Version").text = "2.0"

    deps = ET.SubElement(ET.SubElement(root, "Dependencies"), "Items")
    msg = "Clickfinder Program Guide 1.6.4.1004 targets MediaPortal 1.39. Other MP1 releases are unverified."
    dependency(deps, "MediaPortal", (1, 4, 0, 0), (1, 999, 999, 999), True, msg)
    dependency(deps, "Installer", (1, 4, 0, 0), (1, 999, 999, 999), True, msg)

    root.append(copy.deepcopy(ET.parse(SECTIONS).getroot()))

    general = ET.SubElement(root, "GeneralInfo")
    ET.SubElement(general, "Name").text = "Clickfinder ProgramGuide 1.6.4.1004 (MP 1.39)"
    ET.SubElement(general, "Id").text = str(NS)
    ET.SubElement(general, "Author").text = "Scrounger; MediaPortal 1.39 port by gheitmann"
    ET.SubElement(general, "HomePage").text = "https://github.com/gheitmann/ClickfinderProgramGuide"
    ET.SubElement(general, "ForumPage").text = "https://forum.team-mediaportal.com/threads/clickfinder-programguide-1-0-0-0-beta.108586/"
    ET.SubElement(general, "UpdateUrl")
    version(ET.SubElement(general, "Version"), *VERSION)
    ET.SubElement(general, "ExtensionDescription").text = (
        "Clickfinder ProgramGuide shows the TV Movie/Clickfinder programme guide inside MediaPortal 1.39 "
        "(AnyCPU, x86 + x64) with highlights, genre categories, details, episode previews and BasicHome "
        "overlay properties. Port of github.com/Scrounger/clickfinder-programguide 1.6.4.0 to the 1.39 "
        "assemblies (Core/TVDatabase/TvBusinessLayer/TvPlugin 1.39, enrichEPG 1.6.4.1, .NET 4.7.2, "
        "CompatibleVersion 1.39.0.0). The guide data is read from MediaPortal's TV database, so TV Movie "
        "EPG Import++ must have imported the TV Movie programme data (table TvMovieProgram); the old "
        "Clickfinder database path is only needed for the poster images. Language: German (upstream file); "
        "optional group with the legacy 2014 skin files for Titan, StreamedMP and DefaultWide.")
    ET.SubElement(general, "VersionDescription").text = (
        "1.6.4.1004: Clickfinder 5.x leaves the detailed rating string (Sendungen.Bewertungen) empty, "
        "so TV Movie EPG Import++ stores program.starRating = -1 for imported programmes and the "
        "Movies views/categories that filter on starRating >= 1 returned 0 rows. The filter now also "
        "accepts the editorial rating in TvMovieProgram.Kurzkritik (\"N von 5 Sterne\"), and the "
        "legacy category SQL stored in the database is rewritten when loaded. "
        "1.6.4.1003: the in-memory TV group filters in HighlightsGuiWindow.FillMovieList, "
        "HighlightsGuiWindow.FillHighlightsList and the BasicHome overlay compared channel GroupNames "
        "with the configured group name; an empty value or \"All Channels\" matched no channel, so "
        "Highlights and overlay stayed empty. Both now mean no group filter (same rule as the SQL filter "
        "in 1.6.4.1002). The filter menus in Items and Categories include \"All Channels\" again. "
        "1.6.4.1002: an empty TV group setting or \"All Channels\" no longer filters out all programmes; "
        "the SQL group filter was built with an empty group name before, so Items and Categories views "
        "returned 0 rows. The channel group lists in Setup and the category editor now include "
        "\"All Channels\". "
        "1.6.4.1001: fixed an ArgumentException in HighlightsGuiWindow.FillMovieList (List.GetRange) "
        "when fewer highlight movies are available than list slots (5 with TagesTipp, 6 without) or "
        "when no TagesTipp (TVMovieBewertung = 4) exists. "
        "1.6.4.1000: MediaPortal 1.39 port of upstream 1.6.4.0. Built AnyCPU against the 1.39 assemblies: "
        "ClickfinderProgramGuide.dll 1.6.4.1000 (671,744 B), references Core/TVDatabase/TvBusinessLayer/"
        "TvPlugin/Utils/Common.Utils/Dialogs 1.39.0.0, Gentle 1.5.0.29113, enrichEPG 1.6.4.1; "
        "CompatibleVersion changed from 1.4.0.0 to 1.39.0.0. The old ClickfinderDB.vb (Jet OLEDB) was "
        "already fully commented out upstream and is not used; no native 32-bit dependency remains. "
        "Settings getters are null-safe so the plugin no longer crashes at startup when the TV server "
        "settings/database are unavailable. Runtime tests: x64 client loads the plugin (file version "
        "1.6.4.1000, compatible) and initializes StartGuiWindow/HighlightsGuiWindow; x86 client loads it as "
        "well. Test clients have no TV Movie programme table, so the BasicHome overlay query logs "
        "'no such table'/SQL error until TV Movie EPG Import++ has imported data; full functionality needs "
        "TV Movie EPG Import++ data and Clickfinder images. Bundles enrichEPG 1.6.4.1 (NeverOverwrite) so "
        "the plugin also loads without a separate TV Movie EPG Import++ installation of that library. Includes TvdbLib 0.8.8.0 rebuilt as AnyCPU in the MediaPortal base folder; the upstream copy was x86-only.")
    ET.SubElement(general, "DevelopmentStatus").text = "Stable"
    ET.SubElement(general, "OnlineLocation")
    ET.SubElement(general, "ReleaseDate").text = "2026-12-16T00:00:00"
    ET.SubElement(general, "Tags").text = "epg,clickfinder,tvmovie,guide,programguide"
    ET.SubElement(general, "Location")
    ET.SubElement(general, "PlatformCompatibility").text = "AnyCPU"

    params = ET.SubElement(ET.SubElement(general, "Params"), "Items")
    for name, value, kind in (("Icon", "", "File"),
                              ("Online Icon", "", "String"),
                              ("Configuration file", "", "Template"),
                              ("Online Screenshots", "", "String"),
                              ("Force to uninstall on update", "no", "Bool")):
        param = ET.SubElement(params, "SectionParam", Name=name)
        ET.SubElement(param, "Value").text = value
        ET.SubElement(param, "ValueType").text = kind

    items = ET.SubElement(ET.SubElement(root, "Groups"), "Items")
    add_group(items, "Default", "Main", True, "Clickfinder ProgramGuide plugin files", [
        (rel(os.path.join(PROJECT, "bin", "Release", "ClickfinderProgramGuide.dll")),
         "%Plugins%\\Windows\\ClickfinderProgramGuide.dll", "AlwaysOverwrite"),
        (rel(os.path.join(ROOT, "External", "enrichEPG.dll")),
         "%Plugins%\\Windows\\enrichEPG.dll", "NeverOverwrite"),
        (rel(os.path.join(ROOT, "External", "TvdbLib.dll")),
         "%Base%\\TvdbLib.dll", "AlwaysOverwrite"),
        (rel(os.path.join(PROJECT, "MediaPortal", "language", "ClickfinderPG", "de.xml")),
         "%Language%\\ClickfinderPG\\de.xml", "AlwaysOverwrite"),
    ])

    skin_files = []
    skin_root = os.path.join(PROJECT, "MediaPortal", "Skin")
    for skin in ("Titan", "StreamedMP", "DefaultWide"):
        base = os.path.join(skin_root, skin)
        if not os.path.isdir(base):
            continue
        for dirpath, _, names in os.walk(base):
            for name in sorted(names):
                full = os.path.join(dirpath, name)
                sub = os.path.relpath(full, base)
                skin_files.append((
                    rel(full),
                    "%%Skin%%\\%s\\%s" % (skin, sub.replace(os.sep, "\\")),
                    "AlwaysOverwrite",
                ))
    if skin_files:
        add_group(items, "Skins", "Legacy skin files", False,
                  "Old 2014 skin files for Titan, StreamedMP and DefaultWide (not the 1.39 default skin DefaultWideHD; "
                  "enable only if the active skin has no ClickfinderProgramGuide.xml)", skin_files)

    total = sum(len(g.findall("Files/Items/FileItem")) for g in items)
    ET.indent(ET.ElementTree(root), space="  ")
    os.makedirs(PKG, exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print("%d payload entries -> %s" % (total, OUT))


if __name__ == "__main__":
    main()
