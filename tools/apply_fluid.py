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
# Preserve the regular geometry, but give larger accessibility fonts room.
s = replace_once(s, ".height(if (compact) 76.dp else 172.dp)",
                 ".height((if (compact) 76.dp else 172.dp) * maxOf(1f, androidx.compose.ui.platform.LocalDensity.current.fontScale))")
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


# Phase 4: actual shopping screen structure, not merely a palette change.
f = base / "ShoppingParts.kt"
s = f.read_text(encoding="utf-8")
for imp in ("androidx.compose.foundation.layout.heightIn", "androidx.compose.foundation.layout.size", "androidx.compose.material.icons.outlined.Delete", "androidx.compose.ui.text.font.FontWeight"):
    s = ensure_import(s, imp)
s = replace_once(s, '''                .clip(RoundedCornerShape(16.dp))
                .background(if (highlight) cs.primary.copy(alpha = 0.16f) else cs.background)
                .clickable(onClick = onEdit),''', '''                .prismaFluid(
                    radius = 16.dp,
                    base = if (highlight) cs.primaryContainer else cs.surfaceContainerHigh
                )
                .clickable(onClick = onEdit)
                .heightIn(min = 52.dp)
                .padding(start = 4.dp, end = 4.dp),''')
s = replace_once(s, '''                style = MaterialTheme.typography.bodyLarge,
                textDecoration = if (item.done) TextDecoration.LineThrough else null,''', '''                style = MaterialTheme.typography.bodyLarge,
                fontWeight = if (item.done) FontWeight.Normal else FontWeight.Medium,
                textDecoration = if (item.done) TextDecoration.LineThrough else null,''')
s = replace_once(s, 'Icon(Icons.Filled.Delete, "Elimina " + item.text, tint = cs.onSurfaceVariant)', 'Icon(Icons.Outlined.Delete, "Elimina " + item.text, modifier = Modifier.size(20.dp), tint = cs.onSurfaceVariant)')
f.write_text(s, encoding="utf-8")

f = base / "ShoppingUi.kt"
s = f.read_text(encoding="utf-8")
s = ensure_import(s, "com.mdovideo.fluid.FluidEngine")
s = ensure_import(s, "androidx.compose.foundation.layout.heightIn")
s = replace_once(s, '''title = { Text("Lista della spesa", fontWeight = FontWeight.Bold) },''', '''title = {
                    Column {
                        Text("Lista della spesa", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                        val pending = list.count { !it.done }
                        Text(pending.toString() + " da acquistare · " + (list.size - pending) + " presi", style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant)
                    }
                },''')
s = replace_once(s, '''                Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = input,''', '''                Modifier.padding(horizontal = 16.dp, vertical = 8.dp)
                    .prismaFluid(22.dp).padding(horizontal = 8.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = input,''')
s = replace_once(s, '''                    shape = RoundedCornerShape(28.dp),
                    singleLine = true,
                    placeholder = { Text("Aggiungi (anche più, con la virgola)") },''', '''                    shape = RoundedCornerShape(16.dp),
                    colors = androidx.compose.material3.OutlinedTextFieldDefaults.colors(
                        focusedContainerColor = Color.Transparent,
                        unfocusedContainerColor = Color.Transparent,
                        focusedBorderColor = Color.Transparent,
                        unfocusedBorderColor = Color.Transparent,
                        disabledBorderColor = Color.Transparent
                    ),
                    singleLine = true,
                    placeholder = { Text("Aggiungi prodotti", maxLines = 1) },''')
s = replace_once(s, '''                FilledIconButton(onClick = { add() }, enabled = input.isNotBlank()) {
                    Icon(Icons.Filled.Add, "Aggiungi")
                }''', '''                FilledIconButton(onClick = { add() }, enabled = input.isNotBlank(), shape = RoundedCornerShape(14.dp)) {
                    Icon(Icons.Filled.Add, "Aggiungi")
                }''')
start = s.index('            if (list.isNotEmpty() || frequent.isNotEmpty()) {', s.index('    Scaffold(\n        containerColor = cs.background,'))
end = s.index('            syncMessage?.let {', start)
s = s[:start] + '''            if (list.any { !it.done }) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    if (canCook) {
                        PrismaHeroPanel(
                            modifier = Modifier.weight(1f).clip(RoundedCornerShape(20.dp))
                                .clickable(enabled = !bringBusy) { cook() },
                            radius = 20.dp
                        ) {
                            Column(Modifier.fillMaxWidth().heightIn(min = 86.dp).padding(12.dp)) {
                                Icon(Icons.Filled.Restaurant, null, Modifier.size(24.dp), tint = cs.primary)
                                Spacer(Modifier.height(6.dp))
                                Text("Cosa ci cucino?", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                                Text("Idee dalla lista", style = MaterialTheme.typography.labelSmall, color = cs.onSurfaceVariant)
                            }
                        }
                    }
                    PrismaHeroPanel(
                        modifier = Modifier.weight(1f).clip(RoundedCornerShape(20.dp))
                            .clickable(enabled = !bringBusy) { sendToBring() },
                        radius = 20.dp, hero = false
                    ) {
                        Column(Modifier.fillMaxWidth().heightIn(min = 86.dp).padding(12.dp)) {
                            if (bringBusy) CircularProgressIndicator(Modifier.size(24.dp), strokeWidth = 2.dp)
                            else Icon(Icons.AutoMirrored.Filled.Send, null, Modifier.size(24.dp), tint = cs.primary)
                            Spacer(Modifier.height(6.dp))
                            Text("Bring", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                            Text("Invia la lista", style = MaterialTheme.typography.labelSmall, color = cs.onSurfaceVariant)
                        }
                    }
                }
            }
            if (frequent.isNotEmpty()) {
                Row(
                    Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 2.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    frequent.forEach { name ->
                        AssistChip(
                            onClick = { addItem(name) },
                            label = { Text("+ $name") },
                            shape = RoundedCornerShape(16.dp),
                            border = null,
                            colors = AssistChipDefaults.assistChipColors(containerColor = cs.surfaceContainerHigh),
                        )
                    }
                }
            }

''' + s[end:]
s = replace_once(s, '''                    contentPadding = PaddingValues(start = 8.dp, end = 8.dp, bottom = 24.dp),''', '''                    contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 6.dp, bottom = 20.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp),''')
s = replace_once(s, '''                                Modifier.fillMaxWidth().padding(start = 12.dp, end = 12.dp, top = 14.dp, bottom = 2.dp),''', '''                                Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 2.dp)
                                    .prismaFluid(16.dp).padding(horizontal = 12.dp, vertical = 10.dp),''')
s = replace_once(s, '''                                Text(dept, style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                                Spacer(Modifier.width(8.dp))''', '''                                Text(dept, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold,
                                    color = cs.onSurface, modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
                                Spacer(Modifier.width(8.dp))''')
s = replace_once(s, '''                                targets[dept]?.let {
                                    Spacer(Modifier.weight(1f))
                                    Text(''', '''                                targets[dept]?.let {
                                    Spacer(Modifier.width(4.dp))
                                    Text(''')
s = replace_once(s, '''                                    .clickable { takenOpen = !takenOpen }
                                    .padding(start = 12.dp, end = 12.dp, top = 18.dp, bottom = 2.dp),''', '''                                    .padding(top = 12.dp)
                                    .prismaFluid(16.dp)
                                    .clickable { takenOpen = !takenOpen }
                                    .padding(horizontal = 12.dp, vertical = 12.dp),''')
f.write_text(s, encoding="utf-8")

f = base / "NavBar.kt"
s = f.read_text(encoding="utf-8")
for imp in ("androidx.compose.foundation.layout.height", "androidx.compose.material.icons.filled.KeyboardArrowDown", "androidx.compose.material3.IconButton", "androidx.compose.foundation.layout.navigationBarsPadding"):
    s = ensure_import(s, imp)
s = replace_once(s, '''    var showingPlan by remember { mutableStateOf<String?>(null) }''', '''    var showingPlan by remember { mutableStateOf<String?>(null) }
    var allTabs by remember { mutableStateOf(false) }''')
s = replace_once(s, '''    Column(Modifier.fillMaxSize()) {
        Row(
            Modifier
                .fillMaxWidth()
                .onSizeChanged { rowWidth = it.width }
                .background(cs.background)
                .windowInsetsPadding(WindowInsets.statusBars)
                .horizontalScroll(rowScroll)
                .padding(horizontal = 16.dp, vertical = 8.dp),''', '''    Column(Modifier.fillMaxSize()) {
        Row(
            Modifier.fillMaxWidth().windowInsetsPadding(WindowInsets.statusBars)
                .padding(horizontal = 16.dp, vertical = 6.dp).prismaFluid(22.dp)
                .padding(start = 4.dp, end = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
        Row(
            Modifier
                .weight(1f)
                .onSizeChanged { rowWidth = it.width }
                .horizontalScroll(rowScroll)
                .padding(horizontal = 4.dp, vertical = 4.dp),''')
s = replace_once(s, '''            AddTabChip(hasHidden = tabs.hiddenTabs().isNotEmpty(), onClick = { adding = true })
        }
        Column(Modifier.weight(1f).fillMaxWidth().consumeWindowInsets(WindowInsets.statusBars))''', '''            AddTabChip(hasHidden = tabs.hiddenTabs().isNotEmpty(), onClick = { adding = true })
        }
        Box {
            IconButton(onClick = { allTabs = true }) {
                Icon(Icons.Filled.KeyboardArrowDown, "Tutte le sezioni", tint = cs.primary)
            }
            DropdownMenu(expanded = allTabs, onDismissRequest = { allTabs = false }) {
                tabs.shown(screen).forEach { id ->
                    DropdownMenuItem(
                        text = { Text(tabs.label(id)) },
                        leadingIcon = { Icon(tabIcon(id, selected = screen == id, kind = tabs.kindOf(id)), null) },
                        onClick = { allTabs = false; if (id != screen) onTab(id) }
                    )
                }
                HorizontalDivider()
                DropdownMenuItem(text = { Text("Gestisci o aggiungi schede") },
                    onClick = { allTabs = false; adding = true })
            }
        }
        }
        Column(Modifier.weight(1f).fillMaxWidth().consumeWindowInsets(WindowInsets.statusBars))''')
s = replace_once(s, '''Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
        radius = 26.dp''', '''Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 16.dp, vertical = 4.dp),
        radius = 24.dp''')
s = replace_once(s, '''            modifier = Modifier.fillMaxWidth(),
            containerColor = Color.Transparent,
            contentColor = MaterialTheme.colorScheme.onSurface,
            tonalElevation = 0.dp,
            content = content''', '''            modifier = Modifier.fillMaxWidth().height(64.dp * maxOf(1f, LocalDensity.current.fontScale)),
            containerColor = Color.Transparent,
            contentColor = MaterialTheme.colorScheme.onSurface,
            tonalElevation = 0.dp,
            windowInsets = WindowInsets(0, 0, 0, 0),
            content = content''')
f.write_text(s, encoding="utf-8")

f = base / "KitchenTabsUi.kt"
s = f.read_text(encoding="utf-8")
s = replace_once(s, '''        Row(Modifier.padding(horizontal = 14.dp), verticalAlignment = Alignment.CenterVertically) {''', '''        Row(Modifier.padding(horizontal = 10.dp), verticalAlignment = Alignment.CenterVertically) {''')
s = replace_once(s, '''            Spacer(Modifier.width(8.dp))
            Text(
                label,''', '''            Spacer(Modifier.width(5.dp))
            Text(
                label,''')
f.write_text(s, encoding="utf-8")
print("Prisma: redesigned shopping structure, item surfaces, action tiles, category hierarchy, section selector and compact floating navigation.")
