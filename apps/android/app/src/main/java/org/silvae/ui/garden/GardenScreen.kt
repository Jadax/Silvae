package org.silvae.ui.garden

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.TextButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import org.silvae.data.local.entity.CareEventEntity
import org.silvae.data.local.entity.PlantEntity
import org.silvae.domain.care.MOIST_CHECK
import org.silvae.domain.care.todayCareNote
import org.silvae.domain.care.waterStatusLabel
import org.silvae.domain.care.waterVerb
import java.time.Instant

@Composable
fun GardenScreen(
    padding: PaddingValues,
    onAddPlant: () -> Unit,
    onOpenPlant: (String) -> Unit,
    viewModel: GardenViewModel = hiltViewModel(),
) {
    val plants by viewModel.plants.collectAsState()
    val recentCare by viewModel.recentCare.collectAsState()

    Column(modifier = Modifier.fillMaxSize().padding(padding).padding(horizontal = 18.dp)) {
        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
            shape = RoundedCornerShape(28.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
        ) {
            Column(Modifier.padding(24.dp)) {
                Text("YOUR GARDEN", color = MaterialTheme.colorScheme.primary, fontSize = 11.sp, fontWeight = FontWeight.ExtraBold)
                Spacer(Modifier.height(8.dp))
                Text(
                    if (plants.isEmpty()) "Let's get growing" else "Good to see you!",
                    style = MaterialTheme.typography.headlineMedium,
                    fontWeight = FontWeight.ExtraBold,
                )
                Spacer(Modifier.height(8.dp))
                Text("Plant care is mostly remembering to water. We'll do the remembering.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                Spacer(Modifier.height(18.dp))
                Button(onClick = onAddPlant, colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary)) {
                    Text(if (plants.isEmpty()) "Add your first plant  →" else "Add a plant  →", fontWeight = FontWeight.Bold)
                }
            }
        }

        if (plants.isEmpty()) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(top = 28.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text("🪴", fontSize = 72.sp)
                Spacer(Modifier.height(10.dp))
                Text("Your plants will live here", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold)
                Text(
                    "Give your plant a name and we'll help with the rest.",
                    modifier = Modifier.padding(top = 6.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center,
                )
            }
        } else {
            val notes = remember(plants, recentCare) { recentCareNotes(plants, recentCare) }
            val checkPending = remember(recentCare) { checkPendingIds(recentCare) }
            LazyColumn(modifier = Modifier.weight(1f).padding(top = 14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                item {
                    Text(
                        "Still damp? Still moist gives the next watering one more day, then says check soil.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontSize = 13.sp,
                        modifier = Modifier.padding(horizontal = 4.dp),
                    )
                }
                items(plants, key = { it.id }) { plant ->
                    PlantRow(
                        plant = plant,
                        note = notes[plant.id],
                        checkPending = plant.id in checkPending,
                        onOpen = onOpenPlant,
                        onWaterNow = { viewModel.waterNow(plant) },
                        onStillMoist = { viewModel.stillMoist(plant) },
                    )
                }
            }
        }
    }
}

@Composable
internal fun PlantRow(
    plant: PlantEntity,
    note: String?,
    checkPending: Boolean = false,
    onOpen: (String) -> Unit,
    onWaterNow: () -> Unit,
    onStillMoist: () -> Unit,
) {
    val status = waterStatusLabel(
        plant.nextWaterAt?.let { runCatching { Instant.parse(it) }.getOrNull() },
        waterVerb(plant.potType),
        check = checkPending,
    )
    val due = status.days != null && status.days <= 0
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(
                modifier = Modifier.weight(1f).padding(end = 8.dp).clickable { onOpen(plant.id) },
            ) {
                Text(plant.name, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                Text(status.label, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
                note?.let {
                    Text(it, color = MaterialTheme.colorScheme.primary, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                }
            }
            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                OutlinedButton(onClick = onWaterNow) {
                    Text(if (plant.potType == "glass") "💧 Refresh" else "💧 Water")
                }
                if (due && plant.potType != "glass") {
                    TextButton(onClick = onStillMoist) {
                        Text("Still moist", maxLines = 1, softWrap = false)
                    }
                }
            }
        }
    }
}

private fun latestCareByPlant(events: List<CareEventEntity>): Map<String, CareEventEntity> {
    val latest = mutableMapOf<String, CareEventEntity>()
    for (e in events) {
        if (e.type != "water" && e.type != MOIST_CHECK) continue
        val cur = latest[e.plantId]
        if (cur == null || e.at > cur.at) latest[e.plantId] = e
    }
    return latest
}

/** Plants whose latest care was a still-moist check, so the next reminder says check soil. */
internal fun checkPendingIds(events: List<CareEventEntity>): Set<String> =
    latestCareByPlant(events).filterValues { it.type == MOIST_CHECK }.keys

/** Latest watering or still-moist check per plant, shown only when it happened today. */
internal fun recentCareNotes(plants: List<PlantEntity>, events: List<CareEventEntity>): Map<String, String> {
    val potTypes = plants.associate { it.id to it.potType }
    return latestCareByPlant(events).mapNotNull { (id, e) ->
        val note = todayCareNote(e.type, e.at, potTypes[id] ?: "plastic")
        if (note != null) id to note else null
    }.toMap()
}
