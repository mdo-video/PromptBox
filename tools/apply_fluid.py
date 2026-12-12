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
