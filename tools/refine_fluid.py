"""Prisma: second structural UI pass, run after the baseline adapter."""
from pathlib import Path
import re
import sys
import json

root = Path(sys.argv[1])
base = root / "app/src/main/java/com/promptbox"

def one(s, a, b):
    if s.count(a) != 1:
        raise RuntimeError(f"Expected single source anchor ({s.count(a)}): {a[:160]}")
    return s.replace(a, b, 1)

def imp(s, name):
    return s if f"import {name}\n" in s else one(s, "package com.promptbox\n", f"package com.promptbox\n\nimport {name}\n")

p = base / "InvestmentsUi.kt"
s = p.read_text(encoding="utf-8")
for name in ("androidx.compose.foundation.layout.heightIn",
             "androidx.compose.foundation.layout.widthIn",
             "androidx.compose.foundation.layout.fillMaxHeight",
             "androidx.compose.foundation.clickable",
             "androidx.compose.runtime.saveable.rememberSaveable",
             "com.mdovideo.fluid.FluidEngine"):
    s = imp(s, name)

s = one(s, 'title = { Text("Investimenti") },\n                actions = {',
    'title = { Text("Investimenti", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) },\n                actions = {')
s = one(s, 'Modifier.padding(pad).fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),',
    'Modifier.padding(pad).fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),') # retain scroll behavior
s = one(s, '    var sortMode by remember { mutableStateOf(InvestSort.fromKey(store.investSort)) }',
    '    var sortMode by remember { mutableStateOf(InvestSort.fromKey(store.investSort)) }\n    var portfolioDetails by rememberSaveable { mutableStateOf(false) }')
s = one(s, '''Modifier.fillMaxWidth().prismaFluid(20.dp, cs.surfaceContainerHigh).padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp),''',
    '''Modifier.fillMaxWidth().prismaFluid(22.dp, cs.surfaceContainerHigh, hero = true).padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),''')
s = one(s, '''Text("Portafoglio", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)''',
    '''Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("Portafoglio", Modifier.weight(1f), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                    Text(items.size.toString() + " titoli", style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant)
                }''')
s = one(s, '''Text(InvestCalc.money(totalEur.valoreLordo, "EUR"), style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    Text("valore totale al prezzo attuale", style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant)
                    Spacer(Modifier.height(4.dp))''',
    '''Text("Valore attuale", style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant)
                    Text(InvestCalc.money(totalEur.valoreLordo, "EUR"), style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
                    Column(Modifier.fillMaxWidth().prismaFluid(16.dp, cs.surfaceContainer, hero = false).padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)) {''')
s = one(s, '''Line("Totale netto in tasca", InvestCalc.money(totalEur.totaleInTasca, "EUR"), bold = true)
                    if (totalEur.inPlusvalenza)''',
    '''Line("Totale netto in tasca", InvestCalc.money(totalEur.totaleInTasca, "EUR"), bold = true)
                    }
                    TextButton(onClick = { portfolioDetails = !portfolioDetails }, modifier = Modifier.fillMaxWidth()) {
                        Text(if (portfolioDetails) "Nascondi dettagli fiscali e valutari" else "Dettagli fiscali e valutari")
                    }
                    if (portfolioDetails) {
                    if (totalEur.inPlusvalenza)''')
s = one(s, '''"Netto già dopo commissioni di vendita e tassa; se vendi tutto insieme le minusvalenze compensano le plusvalenze.",
                        style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant,
                    )
                } else if (priced.isNotEmpty())''',
    '''"Netto già dopo commissioni di vendita e tassa; se vendi tutto insieme le minusvalenze compensano le plusvalenze.",
                        style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant,
                    )
                    }
                } else if (priced.isNotEmpty())''')
s = one(s, '''Line("Cambio EUR/USD", eurUsd?.let { String.format(java.util.Locale.ITALY, "1 € = %.4f $", it) } ?: "non disponibile")
                Line("Ultimo aggiornamento", if (market.aggiornatoAl > 0L) stamp(market.aggiornatoAl) else "mai")''',
    '''if (portfolioDetails || totalEur == null) {
                    Line("Cambio EUR/USD", eurUsd?.let { String.format(java.util.Locale.ITALY, "1 € = %.4f $", it) } ?: "non disponibile")
                }
                Text("Aggiornato: " + if (market.aggiornatoAl > 0L) stamp(market.aggiornatoAl) else "mai",
                    style = MaterialTheme.typography.labelSmall, color = cs.onSurfaceVariant)''')
# Keep the add callback, make the main action visible before the chart.
a = s.index('            Button(onClick = { choosing = true }, modifier = Modifier.fillMaxWidth().height(52.dp))')
b = s.index('            // ---- Ordinamento ----', a)
action = s[a:b].replace('.height(52.dp)', '.heightIn(min = 52.dp)').replace('modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp))', 'modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp), shape = RoundedCornerShape(16.dp))')
s = s[:a] + s[b:]
anchor = "            // ---- Grafico dell'andamento"
s = one(s, anchor, action + anchor)
s = one(s, 'Modifier.fillMaxWidth().prismaFluid(20.dp, cs.surfaceContainerHigh).padding(start = 16.dp, top = 12.dp, end = 8.dp, bottom = 14.dp),',
    'Modifier.fillMaxWidth().prismaFluid(22.dp, cs.surfaceContainerHigh).padding(start = 16.dp, top = 12.dp, end = 8.dp, bottom = 14.dp),')
s = one(s, 'Column(Modifier.padding(end = 8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {',
    'Column(Modifier.padding(end = 8.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {')
p.write_text(s, encoding="utf-8")

# A compact, signed, zero-centered row chart. Every number stays visible at
# large fonts; exact values and comparison period are text, not color alone.
p = base / "InvestChart.kt"
s = p.read_text(encoding="utf-8")
s = imp(s, "androidx.compose.ui.graphics.Brush")
s = imp(s, "androidx.compose.ui.graphics.lerp")
s = imp(s, "androidx.compose.foundation.layout.heightIn")
s = imp(s, "androidx.compose.foundation.layout.fillMaxHeight")
s = s[:s.index("/** Grafico a barre Material 3:")] + '''/** Compact MDO Fluid comparison: same values and periods, explicit signed labels. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun InvestChart(bars: List<ChartBar>, modifier: Modifier = Modifier) {
    val cs = MaterialTheme.colorScheme
    var vista by rememberSaveable { mutableStateOf(0) }
    val oggi = vista == 1
    val values = bars.map { if (oggi) it.oggi else it.totale }
    val scale = (values.filterNotNull().maxOfOrNull { abs(it) } ?: 0.0).coerceAtLeast(0.0001)
    Column(
        modifier.fillMaxWidth().prismaFluid(22.dp, cs.surfaceContainerHigh).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Andamento", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                Text(if (oggi) "Rispetto a ieri" else "Dall'acquisto",
                    style = MaterialTheme.typography.labelSmall, color = cs.onSurfaceVariant)
            }
            Text(bars.size.toString() + " titoli", style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant)
        }
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
            listOf("Dall'acquisto", "Oggi vs ieri").forEachIndexed { i, label ->
                SegmentedButton(
                    selected = vista == i,
                    onClick = { vista = i },
                    shape = SegmentedButtonDefaults.itemShape(i, 2),
                    colors = SegmentedButtonDefaults.colors(inactiveContainerColor = Color.Transparent),
                ) { Text(label) }
            }
        }
        bars.forEachIndexed { i, b ->
            val v = values[i]
            val other = if (oggi) b.totale else b.oggi
            val tint = if (v == null) cs.onSurfaceVariant else amountColor(v)
            val fraction = ((abs(v ?: 0.0) / scale).toFloat()).coerceIn(0f, 1f)
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(b.ticker, Modifier.weight(1f), style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold)
                    Text(InvestChartMath.pct(v), style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.SemiBold, color = tint)
                }
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                    Box(Modifier.weight(1f).height(8.dp).clip(RoundedCornerShape(6.dp))
                        .background(cs.onSurfaceVariant.copy(alpha = .10f)), contentAlignment = Alignment.CenterEnd) {
                        if (v != null && v < 0.0) Box(Modifier.fillMaxWidth(fraction).fillMaxHeight()
                            .clip(RoundedCornerShape(6.dp)).background(Brush.horizontalGradient(listOf(tint, lerp(tint, cs.surface, .18f)))))
                    }
                    Box(Modifier.width(1.dp).height(12.dp).background(cs.outline))
                    Box(Modifier.weight(1f).height(8.dp).clip(RoundedCornerShape(6.dp))
                        .background(cs.onSurfaceVariant.copy(alpha = .10f)), contentAlignment = Alignment.CenterStart) {
                        if (v != null && v > 0.0) Box(Modifier.fillMaxWidth(fraction).fillMaxHeight()
                            .clip(RoundedCornerShape(6.dp)).background(Brush.horizontalGradient(listOf(lerp(tint, cs.surface, .18f), tint))))
                    }
                }
                Text((if (oggi) "Dall'acquisto: " else "Oggi: ") + InvestChartMath.pct(other),
                    style = MaterialTheme.typography.labelSmall,
                    color = if (other == null) cs.onSurfaceVariant else amountColor(other))
            }
        }
        Text("Le barre condividono la stessa scala. n/d = dato non disponibile.",
            style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant)
    }
}
'''
p.write_text(s, encoding="utf-8")

# Inventory all Compose sources after both adapters, including secondary routes.
# This is an audit, not a claim that every route has been visually tested.
report = []
for p in sorted(base.glob("*.kt")):
    s = p.read_text(encoding="utf-8")
    if "@Composable" not in s:
        continue
    report.append({
        "file": p.name,
        "composables": len(re.findall(r"@Composable", s)),
        "fluid_calls": len(re.findall(r"(?:\.prismaFluid\(|FluidEngine\.(?:Panel|ActionTile|Ring|Meter)\(|PrismaHeroPanel\()", s)),
        "remaining_material_surfaces": len(re.findall(r"\b(?:Card|ElevatedCard|OutlinedCard|Surface)\(", s)),
        "remaining_flat_neutral": len(re.findall(r"\.background\(cs\.surfaceContainer(?:High|Highest|Low|Lowest)?\)", s)),
        "visual_status": "not instrumented"
    })
(root / "mdo-ui-inventory.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("Prisma: structural portfolio and chart update; Compose inventory:", len(report), "files")
