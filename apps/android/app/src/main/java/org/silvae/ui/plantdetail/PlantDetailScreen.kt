package org.silvae.ui.plantdetail

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.hilt.navigation.compose.hiltViewModel
import org.silvae.data.local.entity.CareEventEntity
import org.silvae.data.local.entity.PlantEntity
import org.silvae.domain.care.MODIFIER_LABELS
import org.silvae.domain.care.MOIST_CHECK
import org.silvae.domain.care.ScheduleResult
import org.silvae.domain.care.careEventLabel
import org.silvae.domain.care.potWaterMl
import org.silvae.domain.care.isCheckNext
import org.silvae.domain.care.waterStatusLabel
import org.silvae.domain.care.waterVerb
import java.time.Instant
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

private val CARE_TYPES = listOf("water", "mist", "fertilize", "prune", "rotate", "clean")
private val POT_TYPES = listOf("plastic", "terracotta", "ceramic", "self-watering", "glass")
private val SOIL_TYPES = listOf("well-draining", "standard", "retentive")

private fun careIcon(type: String) = when (type) {
    "water" -> "💧"; "moist_check" -> "✔"; "mist" -> "💦"; "fertilize" -> "🌱"; "prune" -> "✂"; "rotate" -> "↻"; "clean" -> "✨"; "repot" -> "🪴"; else -> "•"
}

private fun dateLabel(at: String): String {
    val formatter = DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM)
    return runCatching { Instant.parse(at).atZone(java.time.ZoneId.systemDefault()).toLocalDate().format(formatter) }.getOrDefault(at)
}

@Composable
fun PlantDetailScreen(
    padding: PaddingValues,
    onBack: () -> Unit,
    viewModel: PlantDetailViewModel = hiltViewModel(),
) {
    val ui by viewModel.ui.collectAsState()
    var editing by remember { mutableStateOf(false) }
    var pendingDeleteEvent by remember { mutableStateOf<CareEventEntity?>(null) }

    LaunchedEffect(ui.loaded, ui.plant) {
        if (ui.loaded && ui.plant == null) onBack()
    }

    val plant = ui.plant ?: return
    val lastWaterAt = ui.events.filter { it.type == "water" }.maxByOrNull { it.at }?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
    val lastCheckAt = ui.events.filter { it.type == MOIST_CHECK }.maxByOrNull { it.at }?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
    val checkPending = isCheckNext(lastWaterAt, lastCheckAt)
    val status = waterStatusLabel(
        plant.nextWaterAt?.let { runCatching { Instant.parse(it) }.getOrNull() },
        waterVerb(plant.potType),
        check = checkPending,
    )

    LazyColumn(modifier = Modifier.fillMaxSize().padding(padding).padding(18.dp).imePadding()) {
        item {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                TextButton(onClick = onBack) { Text("← My garden") }
                OutlinedButton(onClick = { editing = true }) { Text("Edit plant") }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                PlantAvatar(plant.avatarPhotoUrl, modifier = Modifier.padding(end = 12.dp))
                Column {
                    Text(plant.name, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.ExtraBold)
                    Text(ui.species?.scientificName ?: plant.speciesSlug, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    plant.spotName?.takeIf { it.isNotBlank() }?.let {
                        Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }

            Card(
                modifier = Modifier.fillMaxWidth().padding(top = 16.dp),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
            ) {
                Column(Modifier.padding(18.dp)) {
                    Text("NEXT LITTLE TASK", fontSize = 11.sp, fontWeight = FontWeight.ExtraBold, color = MaterialTheme.colorScheme.primary)
                    Text(status.label, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold)
                    if (checkPending) {
                        Text(
                            "Check the soil first. Water only if it's dry.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(top = 4.dp),
                        )
                    } else {
                        val amount = when {
                            plant.potType == "glass" -> "Growing in water: top it up and replace all the water weekly."
                            plant.potSizeCm != null -> "Give about ${potWaterMl(plant.potSizeCm)} ml, enough to soak a ${plant.potSizeCm.toInt()} cm pot until a little drains out."
                            else -> null
                        }
                        amount?.let { Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(top = 4.dp)) }
                    }
                }
            }

            if (plant.potType != "glass") {
                ui.schedule?.let { schedule ->
                    WhyThisScheduleCard(
                        schedule = schedule,
                        typicalIntervalDays = ui.species?.ideal?.waterIntervalDays,
                    )
                }
            }

            ui.outdoorTempC?.let { temp ->
                val warning = when {
                    temp < 3 -> "🥶 Frost risk. ${plant.name} is outdoors and it's under 3°C. Bring it in overnight or cover it."
                    temp > 35 -> "🥵 Heat warning. It's above 35°C today. Shade ${plant.name} and water it in the early morning."
                    else -> null
                }
                warning?.let {
                    Card(
                        modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer),
                    ) { Text(it, modifier = Modifier.padding(14.dp)) }
                }
            }

            Row(
                modifier = Modifier.fillMaxWidth().padding(top = 16.dp).horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                val careActions = buildList {
                    add("water")
                    if (plant.potType != "glass") add(MOIST_CHECK)
                    addAll(CARE_TYPES.drop(1))
                }
                careActions.forEach { type ->
                    val label = when (type) {
                        "water" -> waterVerb(plant.potType).lowercase()
                        MOIST_CHECK -> "still moist (+1 day)"
                        else -> type
                    }
                    OutlinedButton(onClick = { if (type == MOIST_CHECK) viewModel.stillMoist() else viewModel.logCare(type) }) {
                        Text("${careIcon(type)} $label", maxLines = 1, softWrap = false)
                    }
                }
            }
            Text(
                "Still damp? Still moist logs a check and gives the next watering one more day.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 13.sp,
                modifier = Modifier.padding(top = 8.dp),
            )

            Text("Care history", fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 20.dp, bottom = 8.dp))
            if (ui.events.isEmpty()) {
                Text("No care events yet.", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }

        items(ui.events, key = { it.id }) { event ->
            CareEventRow(event, onDelete = { pendingDeleteEvent = event })
        }

        item {
            JournalSection(plantId = plant.id, plantName = plant.name)

            plant.notes?.takeIf { it.isNotBlank() }?.let { notes ->
                Card(
                    modifier = Modifier.fillMaxWidth().padding(top = 16.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                ) { Text(notes, modifier = Modifier.padding(14.dp)) }
            }

            TextButton(onClick = viewModel::deletePlant, modifier = Modifier.padding(top = 16.dp)) {
                Text("Remove ${plant.name} from my garden", color = MaterialTheme.colorScheme.error)
            }
        }
    }

    if (editing) {
        EditPlantDialog(
            plant = plant,
            onDismiss = { editing = false },
            onSave = { updated ->
                viewModel.savePlant(updated)
                editing = false
            },
        )
    }

    pendingDeleteEvent?.let { event ->
        AlertDialog(
            onDismissRequest = { pendingDeleteEvent = null },
            title = { Text("Delete this care entry?") },
            text = { Text("This removes the ${careEventLabel(event.type).lowercase()} logged on ${dateLabel(event.at)} from the history. It can't be undone.") },
            confirmButton = {
                TextButton(onClick = {
                    viewModel.deleteCareEvent(event.id)
                    pendingDeleteEvent = null
                }) { Text("Delete", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = { pendingDeleteEvent = null }) { Text("Cancel") } },
        )
    }
}

@Composable
internal fun WhyThisScheduleCard(schedule: ScheduleResult, typicalIntervalDays: Double?) {
    Card(
        modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    ) {
        Column(Modifier.padding(16.dp)) {
            Text("Why this schedule?", fontWeight = FontWeight.Bold)
            Text(
                "Every ${Math.round(schedule.intervalDays)} days for this plant (typical for the species: ${Math.round(typicalIntervalDays ?: 0.0)} days)",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 13.sp,
                modifier = Modifier.padding(top = 4.dp),
            )
            schedule.modifiers.forEach { m ->
                Text(
                    "${MODIFIER_LABELS[m.name] ?: m.name}: ${if (m.delta > 0) "+" else ""}${Math.round(m.delta * 100)}%",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 13.sp,
                )
            }
            Text(
                "Check with a finger first: if the top 2-3 cm is still damp, tap Still moist. It logs a check and gives the next watering one more day.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 13.sp,
                modifier = Modifier.padding(top = 4.dp),
            )
        }
    }
}

@Composable
private fun CareEventRow(event: CareEventEntity, onDelete: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(vertical = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text("${careIcon(event.type)} ${careEventLabel(event.type)}")
            event.note?.takeIf { it.isNotBlank() }?.let {
                Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
            }
        }
        Text(dateLabel(event.at), color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
        TextButton(onClick = onDelete) { Text("Delete", color = MaterialTheme.colorScheme.error, fontSize = 12.sp) }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun EditPlantDialog(plant: PlantEntity, onDismiss: () -> Unit, onSave: (PlantEntity) -> Unit) {
    var name by remember(plant.id) { mutableStateOf(plant.name) }
    var spotName by remember(plant.id) { mutableStateOf(plant.spotName.orEmpty()) }
    var locationType by remember(plant.id) { mutableStateOf(plant.locationType ?: "indoor") }
    var potType by remember(plant.id) { mutableStateOf(plant.potType) }
    var soilType by remember(plant.id) { mutableStateOf(plant.soilType) }
    var potSize by remember(plant.id) {
        mutableStateOf(
            plant.potSizeCm?.let { if (it % 1.0 == 0.0) it.toInt().toString() else it.toString() } ?: "",
        )
    }
    var notes by remember(plant.id) { mutableStateOf(plant.notes.orEmpty()) }
    val glass = potType == "glass"

    Dialog(onDismissRequest = onDismiss) {
        Card(
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp).verticalScroll(rememberScrollState())) {
                Text("Edit plant", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold)
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    label = { Text("Name") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth().padding(top = 10.dp),
                )
                OutlinedTextField(
                    value = spotName,
                    onValueChange = { spotName = it },
                    label = { Text("Favourite spot") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth().padding(top = 8.dp),
                )
                Text("Where it lives", fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 14.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 6.dp)) {
                    listOf("indoor" to "🏠 Indoor", "outdoor" to "🌿 Outdoor").forEach { (value, label) ->
                        if (locationType == value) {
                            Button(onClick = { locationType = value }) { Text(label) }
                        } else {
                            OutlinedButton(onClick = { locationType = value }) { Text(label) }
                        }
                    }
                }
                Text("Pot type", fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 14.dp))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 6.dp)) {
                    POT_TYPES.forEach { type ->
                        if (potType == type) {
                            Button(onClick = { potType = type }) { Text(type.replaceFirstChar { it.uppercase() }) }
                        } else {
                            OutlinedButton(onClick = { potType = type }) { Text(type.replaceFirstChar { it.uppercase() }) }
                        }
                    }
                }
                if (glass) {
                    Text(
                        "Growing in water: no soil needed. Water is refreshed weekly.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(top = 10.dp),
                    )
                } else {
                    Text("Soil", fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 14.dp))
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 6.dp)) {
                        SOIL_TYPES.forEach { type ->
                            if (soilType == type) {
                                Button(onClick = { soilType = type }) { Text(type.replaceFirstChar { it.uppercase() }) }
                            } else {
                                OutlinedButton(onClick = { soilType = type }) { Text(type.replaceFirstChar { it.uppercase() }) }
                            }
                        }
                    }
                }
                OutlinedTextField(
                    value = potSize,
                    onValueChange = { potSize = it },
                    label = { Text(if (glass) "Glass width (cm)" else "Pot width across the top (cm)") },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                    modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
                )
                OutlinedTextField(
                    value = notes,
                    onValueChange = { notes = it },
                    label = { Text("Notes") },
                    modifier = Modifier.fillMaxWidth().padding(top = 8.dp),
                )
                Row(modifier = Modifier.fillMaxWidth().padding(top = 14.dp), horizontalArrangement = Arrangement.End) {
                    TextButton(onClick = onDismiss) { Text("Cancel") }
                    Button(
                        onClick = {
                            onSave(
                                plant.copy(
                                    name = name.trim(),
                                    spotName = spotName.trim().ifEmpty { null },
                                    locationType = locationType,
                                    potType = potType,
                                    soilType = if (glass) "well-draining" else soilType,
                                    potSizeCm = potSize.replace(',', '.').toDoubleOrNull()?.takeIf { it > 0 },
                                    notes = notes.trim().ifEmpty { null },
                                ),
                            )
                        },
                        enabled = name.isNotBlank(),
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary),
                        modifier = Modifier.padding(start = 8.dp),
                    ) { Text("Save") }
                }
            }
        }
    }
}
