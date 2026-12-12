"""MDO Fluid 1.0: visual-only adapter, applied to the archived Prisma project."""
from pathlib import Path
import sys
import shutil

base = Path(sys.argv[1]) / "app/src/main/java/com/promptbox"
shared = base.parent / "mdovideo/fluid/FluidEngine.kt"
shared.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(Path(__file__).resolve().parents[1] / "design-system/FluidEngine.kt", shared)

def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected single source anchor: {old}")
    return source.replace(old, new, 1)

theme = base / "Theme.kt"
source = theme.read_text(encoding="utf-8")
source = replace_once(source, "large = RoundedCornerShape(24.dp),", "large = RoundedCornerShape(20.dp),")
source = replace_once(source, "extraLarge = RoundedCornerShape(32.dp),", "extraLarge = RoundedCornerShape(28.dp),")
source = replace_once(source, "headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.Bold),", "headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.Bold, letterSpacing = (-0.5).sp),")
# Keep the six existing palettes and AMOLED/dynamic scheme selection. Only
# increase separation between the background and ordinary surfaces.
source = replace_once(source, "surfaceContainer = Color(0xFF1B211D),", "surfaceContainer = Color(0xFF192A23),")
source = replace_once(source, "surfaceContainer = Color(0xFF1A2126),", "surfaceContainer = Color(0xFF172A3C),")
source = replace_once(source, "surfaceContainer = Color(0xFF1F1B25),", "surfaceContainer = Color(0xFF252035),")
source = replace_once(source, "surfaceContainer = Color(0xFF251F1B),", "surfaceContainer = Color(0xFF2C211C),")
source = replace_once(source, "surfaceContainer = Color(0xFF241B1D),", "surfaceContainer = Color(0xFF2D1D24),")
source = replace_once(source, "surfaceContainer = Color(0xFF1E2021),", "surfaceContainer = Color(0xFF22262C),")
theme.write_text(source, encoding="utf-8")

nav = base / "NavBar.kt"
source = nav.read_text(encoding="utf-8")
for imp in ("androidx.compose.foundation.border", "androidx.compose.ui.draw.clip"):
    if f"import {imp}\n" not in source:
        source = replace_once(source, "package com.promptbox\n", f"package com.promptbox\n\nimport {imp}\n")
for imp in ("com.mdovideo.fluid.FluidEngine", "androidx.compose.foundation.layout.RowScope", "androidx.compose.foundation.layout.fillMaxWidth", "androidx.compose.ui.graphics.Color"):
    if f"import {imp}\n" not in source:
        source = replace_once(source, "package com.promptbox\n", f"package com.promptbox\n\nimport {imp}\n")
source = replace_once(source, "    NavigationBar {", "    FluidNavigationBar {")
source += """

@Composable
private fun FluidNavigationBar(content: @Composable RowScope.() -> Unit) {
    FluidEngine.Panel(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
        radius = 26.dp
    ) {
        NavigationBar(
            modifier = Modifier.fillMaxWidth(),
            containerColor = Color.Transparent,
            contentColor = MaterialTheme.colorScheme.onSurface,
            tonalElevation = 0.dp,
            content = content
        )
    }
}
"""
nav.write_text(source, encoding="utf-8")
print("MDO Fluid applied; existing palettes, AMOLED, navigation destinations and callbacks preserved.")


# Prisma branding: preserve the package, persistent settings and update endpoint.
# All six existing palettes and the selected index remain untouched.
root = Path(sys.argv[1])
strings = root / "app/src/main/res/values/strings.xml"
s = strings.read_text(encoding="utf-8")
assert '<string name="app_name">Prisma</string>' in s
updater = base / "Updater.kt"
s = updater.read_text(encoding="utf-8")
s = replace_once(s, '"PromptBox-${info.versionCode}.apk"', '"Prisma-${info.versionCode}.apk"')
s = replace_once(s, 'setRequestProperty("User-Agent", "PromptBox")', 'setRequestProperty("User-Agent", "Prisma")')
assert 'mdo-video/PromptBox' in s
updater.write_text(s, encoding="utf-8")

def ensure_import(s, imp):
    if f"import {imp}\n" not in s:
        s = replace_once(s, "package com.promptbox\n", f"package com.promptbox\n\nimport {imp}\n")
    return s

# Real Fluid panels in the dashboard and chooser, not only in the navigation.
home = base / "HomeParts.kt"
s = home.read_text(encoding="utf-8")
s = ensure_import(s, "com.mdovideo.fluid.FluidEngine")
s = replace_once(s, '''    Card(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(24.dp),
        colors = CardDefaults.cardColors(
            containerColor = cs.surfaceContainerHigh,
            contentColor = cs.onSurface,
        ),
    ) {''', '''    FluidEngine.Panel(
        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(22.dp)).clickable(onClick = onClick),
        radius = 22.dp,
        hero = primary
    ) {''')
s = replace_once(s, "Modifier.size(48.dp).clip(CircleShape).background(cs.primary.copy(alpha = if (primary) 0.28f else 0.16f))", "Modifier.size(46.dp).clip(RoundedCornerShape(14.dp)).background(cs.primaryContainer)")
s = replace_once(s, "modifier = Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(Color(0xFF14201B)),", "modifier = Modifier.size(52.dp).clip(RoundedCornerShape(16.dp)).background(Color(0xFF14201B)),")
s = replace_once(s, "modifier = Modifier.requiredSize(64.dp),", "modifier = Modifier.requiredSize(72.dp),")
s = replace_once(s, 'Text("Prisma", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.weight(1f))', '''Column(Modifier.weight(1f)) {
                Text("Prisma", style = MaterialTheme.typography.headlineMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text("Le tue schede", style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }''')
s = replace_once(s, "shape = RoundedCornerShape(28.dp),\n            colors = TextFieldDefaults.colors(", "shape = RoundedCornerShape(22.dp),\n            colors = TextFieldDefaults.colors(")
s = replace_once(s, "modifier = Modifier.fillMaxWidth().padding(end = 8.dp),", "modifier = Modifier.fillMaxWidth().padding(end = 8.dp).border(1.dp, cs.outlineVariant, RoundedCornerShape(22.dp)),")
s = ensure_import(s, "androidx.compose.foundation.border")
s = replace_once(s, '''            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(if (compact) 76.dp else 172.dp)
                    .clip(RoundedCornerShape(28.dp))''', '''            FluidEngine.Panel(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(if (compact) 76.dp else 172.dp)
                    .clip(RoundedCornerShape(22.dp))''')
s = replace_once(s, '''                colors = CardDefaults.cardColors(containerColor = bg, contentColor = fg),
                shape = RoundedCornerShape(28.dp),
            ) {''', '''                radius = 22.dp,
            ) {''')
s = replace_once(s, "modifier = Modifier.size(44.dp).clip(CircleShape).background(iconBg),", "modifier = Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(iconBg),")
s = replace_once(s, '''                            .size(48.dp)
                            .clip(CircleShape)
                            .background(iconBg)''', '''                            .size(48.dp)
                            .clip(RoundedCornerShape(15.dp))
                            .background(iconBg)''')
# Keep drag, tap, pin and user category preferences. Replace only the drawing surface.
home.write_text(s, encoding="utf-8")

dashboard = base / "HomeScreen.kt"
s = dashboard.read_text(encoding="utf-8")
s = ensure_import(s, "com.mdovideo.fluid.FluidEngine")
s = replace_once(s, '''                    Card(
                        onClick = onSettings,
                        colors = CardDefaults.cardColors(
                            containerColor = cs.surfaceContainerHigh,
                            contentColor = cs.onSurface,
                        ),
                        shape = RoundedCornerShape(20.dp),
                    ) {''', '''                    FluidEngine.Panel(
                        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp)).clickable(onClick = onSettings),
                        radius = 20.dp
                    ) {''')
dashboard.write_text(s, encoding="utf-8")

print("Prisma identity and canonical Fluid dashboard applied; release keeps existing package and signer.")


# Phase 2: replace legacy Material cards in actual conversation, history and
# settings screens with the shared Fluid surfaces. Keep click/long-press
# callbacks, category accents, data and settings storage unchanged.
parts = base / "SectionParts.kt"
s = ensure_import(parts.read_text(encoding="utf-8"), "com.mdovideo.fluid.FluidEngine")
s = replace_once(s, '''        Card(
            modifier = Modifier.pointerInput(raw) { detectTapGestures(onLongPress = { onLongPress() }) },
            colors = CardDefaults.cardColors(containerColor = cs.surfaceContainerHigh),
            shape = RoundedCornerShape(6.dp, 28.dp, 28.dp, 28.dp),
        ) {''', '''        FluidEngine.Panel(
            modifier = Modifier.fillMaxWidth().pointerInput(raw) { detectTapGestures(onLongPress = { onLongPress() }) },
            radius = 22.dp
        ) {''')
s = replace_once(s, '''    Card(
        modifier = modifier.pointerInput(text) { detectTapGestures(onLongPress = { onLongPress() }) },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh),
        shape = RoundedCornerShape(24.dp),
    ) {''', '''    FluidEngine.Panel(
        modifier = modifier.pointerInput(text) { detectTapGestures(onLongPress = { onLongPress() }) },
        radius = 22.dp
    ) {''')
s = replace_once(s, '''    Card(
        colors = CardDefaults.cardColors(containerColor = cs.surfaceContainerHigh, contentColor = cs.onSurface),
        shape = RoundedCornerShape(24.dp),
    ) {''', '''    FluidEngine.Panel(
        modifier = Modifier.fillMaxWidth(),
        radius = 20.dp
    ) {''')
parts.write_text(s, encoding="utf-8")

section = base / "SectionScreen.kt"
s = ensure_import(section.read_text(encoding="utf-8"), "com.mdovideo.fluid.FluidEngine")
s = ensure_import(s, "androidx.compose.foundation.clickable")
s = ensure_import(s, "androidx.compose.ui.draw.clip")
s = replace_once(s, '''                                    Card(
                                        onClick = { appendText(c.text) },
                                        modifier = Modifier.weight(1f).height(72.dp),
                                        colors = CardDefaults.cardColors(containerColor = cs.surfaceContainerHigh),
                                        shape = RoundedCornerShape(22.dp),
                                    ) {''', '''                                    FluidEngine.Panel(
                                        modifier = Modifier.weight(1f).height(72.dp)
                                            .clip(RoundedCornerShape(20.dp)).clickable { appendText(c.text) },
                                        radius = 20.dp
                                    ) {''')
s = replace_once(s, '''                            Card(
                                colors = CardDefaults.cardColors(containerColor = cs.surfaceContainerHigh),
                                shape = RoundedCornerShape(24.dp),
                            ) {''', '''                            FluidEngine.Panel(
                                modifier = Modifier.fillMaxWidth(),
                                radius = 20.dp
                            ) {''')
section.write_text(s, encoding="utf-8")

history = base / "HistoryUi.kt"
s = ensure_import(history.read_text(encoding="utf-8"), "com.mdovideo.fluid.FluidEngine")
s = ensure_import(s, "androidx.compose.foundation.clickable")
s = ensure_import(s, "androidx.compose.ui.draw.clip")
s = replace_once(s, '''                                Card(
                                    onClick = {
                                        val a = e.archived
                                        if (a == null) onOpenCurrent(e.section) else onRestore(a)
                                    },
                                    colors = CardDefaults.cardColors(containerColor = cs.surfaceContainerHigh),
                                    shape = RoundedCornerShape(20.dp),
                                    modifier = Modifier.fillMaxWidth(),
                                ) {''', '''                                FluidEngine.Panel(
                                    modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp)).clickable {
                                        val a = e.archived
                                        if (a == null) onOpenCurrent(e.section) else onRestore(a)
                                    },
                                    radius = 20.dp
                                ) {''')
history.write_text(s, encoding="utf-8")

settings = base / "SettingsScreen.kt"
s = ensure_import(settings.read_text(encoding="utf-8"), "com.mdovideo.fluid.FluidEngine")
s = replace_once(s, '''                        Card(
                            colors = CardDefaults.cardColors(containerColor = cs.surfaceContainer),
                            shape = RoundedCornerShape(24.dp),
                            modifier = Modifier.fillMaxWidth(),
                        ) {''', '''                        FluidEngine.Panel(
                            modifier = Modifier.fillMaxWidth(),
                            radius = 22.dp
                        ) {''')
settings.write_text(s, encoding="utf-8")
print("Prisma Fluid assistant responses, proposals, quick prompts, loading/errors, history and grouped settings migrated.")


# Existing freezer formatter rounds 61 / 30.4 to two months, not one.
# Correct the inconsistent expectation; retain the production calculation
# and explicitly test the transition between week and month labels.
freezer_test = root / "app/src/test/java/com/promptbox/FreezerTest.kt"
s = freezer_test.read_text(encoding="utf-8")
s = replace_once(s, 'assertEquals("1 mese", Freezer.durationText(61))', '''assertEquals("8 sett.", Freezer.durationText(59))
        assertEquals("2 mesi", Freezer.durationText(60))
        assertEquals("2 mesi", Freezer.durationText(61))''')
freezer_test.write_text(s, encoding="utf-8")


# Phase 3: theme-derived gradients and borders across specialized workflows.
# Keep the six existing theme choices, semantic warning colors, and all logic.
shutil.copyfile(Path(__file__).resolve().parents[1] / "design-system/PrismaSurfaces.kt",
                base / "PrismaSurfaces.kt")

home = base / "HomeParts.kt"
s = home.read_text(encoding="utf-8")
s = replace_once(s, '''            FluidEngine.Panel(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(if (compact) 76.dp else 172.dp)''', '''            PrismaHeroPanel(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(if (compact) 76.dp else 172.dp)''')
s = replace_once(s, '''                radius = 22.dp,
            ) {
                if (compact)''', '''                radius = 22.dp,
                hero = !compact,
            ) {
                if (compact)''')
# Header hierarchy and readable captions, analogous to Share's action tiles.
s = replace_once(s, '''                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
            DropdownMenu(expanded = menu''', '''                            overflow = TextOverflow.Ellipsis,
                        )
                        Text(
                            s.hint,
                            style = MaterialTheme.typography.bodySmall,
                            color = subtle,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
            DropdownMenu(expanded = menu''')
home.write_text(s, encoding="utf-8")

def update(name, changes):
    f = base / name
    s = f.read_text(encoding="utf-8")
    for old, new, count in changes:
        if s.count(old) != count:
            raise ValueError(f"{name}: expected {count} matches for {old!r}, found {s.count(old)}")
        s = s.replace(old, new)
    f.write_text(s, encoding="utf-8")

# Keep existing Column/Row layout scopes, click handlers, scrolling and text.
update("ShoppingUi.kt", [
    (".clip(RoundedCornerShape(20.dp))\n                                .background(cs.surfaceContainerHigh)",
     ".prismaFluid(20.dp, cs.surfaceContainerHigh)", 2),
])
update("ShoppingParts.kt", [
    (".clip(RoundedCornerShape(16.dp)).background(cs.surfaceContainerHigh).padding(horizontal = 18.dp)",
     ".prismaFluid(16.dp, cs.surfaceContainerHigh).padding(horizontal = 18.dp)", 1),
])
update("InvestmentsUi.kt", [
    (".clip(RoundedCornerShape(20.dp)).background(cs.surfaceContainerHigh)",
     ".prismaFluid(20.dp, cs.surfaceContainerHigh)", 3),
    (".clip(RoundedCornerShape(14.dp)).background(cs.surfaceContainerHighest)",
     ".prismaFluid(14.dp, cs.surfaceContainerHighest)", 1),
])
update("ReceiptsUi.kt", [
    (".clip(RoundedCornerShape(16.dp)).background(cs.surfaceContainerHigh)",
     ".prismaFluid(16.dp, cs.surfaceContainerHigh)", 1),
    (".clip(RoundedCornerShape(24.dp)).background(cs.surfaceContainer).padding(16.dp)",
     ".prismaFluid(22.dp, cs.surfaceContainer).padding(16.dp)", 3),
])
update("SectionParts.kt", [
    (".background(cs.surfaceContainerHigh, RoundedCornerShape(34.dp))",
     ".prismaFluid(26.dp, cs.surfaceContainerHigh)", 1),
])
# Keep warning surfaces and selection borders; only replace ordinary containers.
for name, changes in {
    "PantryUi.kt": [
        ("Surface(shape = RoundedCornerShape(32.dp), color = cs.surfaceContainer, modifier = Modifier.fillMaxWidth()) {",
         "FluidEngine.Panel(modifier = Modifier.fillMaxWidth(), radius = 24.dp) {", 1),
        ("Surface(shape = RoundedCornerShape(24.dp), color = cs.surfaceContainerLow, modifier = Modifier.fillMaxWidth()) {",
         "PrismaHeroPanel(modifier = Modifier.fillMaxWidth(), radius = 20.dp, hero = false) {", 2),
    ],
    "KitchenUi.kt": [
        ("Surface(shape = RoundedCornerShape(24.dp), color = cs.surfaceContainer, modifier = Modifier.fillMaxWidth()) {",
         "FluidEngine.Panel(modifier = Modifier.fillMaxWidth(), radius = 22.dp) {", 1),
    ],
}.items():
    f = base / name
    f.write_text(ensure_import(f.read_text(encoding="utf-8"), "com.mdovideo.fluid.FluidEngine"), encoding="utf-8")
    update(name, changes)

# Cards with callbacks retain ColumnScope and Material accessibility semantics.
# Neutral cards receive gradient modifiers and transparent original backgrounds;
# dangerous actions, selected states, disabled content and semantic colors stay unchanged.
import re
for name, expected in {
    "RoutinesUi.kt": 2,
    "PantryUi.kt": 2,
    "ShareUi.kt": 2,
    "UpdateUi.kt": 2,
}.items():
    f = base / name
    s = f.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(?P<indent>^[ \t]*)Card\(\n"
        r"(?P<body>(?:(?!^[ \t]*\) \{).*\n){1,12})"
        r"(?P=indent)\) \{", re.MULTILINE
    )
    changed = [0]
    def neutral_card(m):
        body = m.group("body")
        color = re.search(r"colors = CardDefaults\.cardColors\(containerColor = (cs\.surfaceContainer(?:High)?)(?:, contentColor = cs\.onSurface)?\),", body)
        shape = re.search(r"shape = RoundedCornerShape\((\d+)\.dp\),", body)
        mod = re.search(r"modifier = (Modifier\.fillMaxWidth\(\)|modifier\.fillMaxWidth\(\)),", body)
        if not (color and shape and mod):
            return m.group(0)
        changed[0] += 1
        body = body.replace(color.group(0), color.group(0).replace(color.group(1), "Color.Transparent"))
        body = body.replace(mod.group(0), f"modifier = {mod.group(1)}.prismaFluid({shape.group(1)}.dp, {color.group(1)}),")
        return m.group("indent") + "Card(\n" + body + m.group("indent") + ") {"
    s = pattern.sub(neutral_card, s)
    if changed[0] != expected:
        raise ValueError(f"{name}: expected {expected} neutral cards, found {changed[0]}")
    f.write_text(ensure_import(s, "androidx.compose.ui.graphics.Color"), encoding="utf-8")

print("Prisma: Share-style hero cards, chat composer, shopping, pantry, kitchen, routines, investments, receipts, sharing and update surfaces applied; theme choices unchanged.")
