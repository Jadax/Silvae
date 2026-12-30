package org.silvae.ui.plantdetail

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import org.silvae.data.PlantRepository
import org.silvae.data.local.entity.CareEventEntity
import org.silvae.data.local.entity.PlantEntity
import org.silvae.domain.care.Env
import org.silvae.domain.care.EnvRepository
import org.silvae.domain.care.MOIST_CHECK
import org.silvae.domain.care.ScheduleResult
import org.silvae.domain.care.Species
import org.silvae.domain.care.SpeciesCatalog
import org.silvae.domain.care.nextWaterAt
import org.silvae.domain.care.stillMoistNextAt
import java.time.Instant
import javax.inject.Inject

data class PlantDetailUi(
    val plant: PlantEntity? = null,
    val species: Species? = null,
    val events: List<CareEventEntity> = emptyList(),
    val loaded: Boolean = false,
    val outdoorTempC: Double? = null,
    val schedule: ScheduleResult? = null,
)

@HiltViewModel
class PlantDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    private val repo: PlantRepository,
    private val catalog: SpeciesCatalog,
    private val envRepository: EnvRepository,
) : ViewModel() {
    private val plantId: String = checkNotNull(savedStateHandle["plantId"])
    private val speciesFlow = MutableStateFlow<Species?>(null)
    private val outdoorTempFlow = MutableStateFlow<Double?>(null)
    private val envFlow = MutableStateFlow(Env())

    val ui: StateFlow<PlantDetailUi> = combine(
        repo.observePlant(plantId),
        repo.observeCareEvents(plantId, 30),
        speciesFlow,
        outdoorTempFlow,
        envFlow,
    ) { plant, events, species, outdoorTemp, env ->
        val lastWaterAt = events.firstOrNull { it.type == "water" }?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
        val lastCheckAt = events.firstOrNull { it.type == MOIST_CHECK }?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
        val base = if (lastCheckAt != null && (lastWaterAt == null || lastCheckAt.isAfter(lastWaterAt))) lastCheckAt
            else lastWaterAt ?: plant?.plantedAt?.let { runCatching { Instant.parse(it) }.getOrNull() } ?: Instant.now()
        val schedule = if (plant != null && species != null) {
            nextWaterAt(species, plant.potType, plant.potSizeCm, plant.soilType, plant.locationType, env, base)
        } else null
        PlantDetailUi(plant = plant, species = species, events = events, loaded = true, outdoorTempC = outdoorTemp, schedule = schedule)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), PlantDetailUi())

    init {
        viewModelScope.launch {
            val plant = repo.getPlantOnce(plantId) ?: return@launch
            speciesFlow.value = catalog.bySlug(plant.speciesSlug)
            if (plant.locationType == "outdoor") {
                outdoorTempFlow.value = envRepository.envFor("outdoor").tempC
            }
            envFlow.value = envRepository.envFor(plant.locationType ?: "indoor")
        }
    }

    fun logCare(type: String) {
        viewModelScope.launch {
            val plant = ui.value.plant ?: return@launch
            repo.logCareEvent(plant.id, type)
            if (type == "water") replanWater(plant)
        }
    }

    /** "Still moist": log a check on this plant only and move its reminder to tomorrow. */
    fun stillMoist() {
        viewModelScope.launch {
            val plant = ui.value.plant ?: return@launch
            val now = Instant.now()
            repo.logCareEventAt(plant.id, MOIST_CHECK, now)
            repo.savePlant(plant.copy(nextWaterAt = stillMoistNextAt(now).toString()))
        }
    }

    /** Remove a care event; deleting a watering re-plans the next one from what's left. */
    fun deleteCareEvent(eventId: String) {
        viewModelScope.launch {
            val event = ui.value.events.find { it.id == eventId } ?: return@launch
            repo.deleteCareEvent(eventId)
            if (event.type == "water" || event.type == MOIST_CHECK) ui.value.plant?.let { replanWater(it) }
        }
    }

    /** Save edited plant details (name, spot, pot, notes) and re-plan watering for the new pot. */
    fun savePlant(updated: PlantEntity) {
        viewModelScope.launch {
            envFlow.value = envRepository.envFor(updated.locationType ?: "indoor")
            replanWater(updated)
        }
    }

    private suspend fun replanWater(plant: PlantEntity) {
        val species = catalog.bySlug(plant.speciesSlug)
        val lastWaterAt = repo.lastCare(plant.id, "water")?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
        val lastCheckAt = repo.lastCare(plant.id, MOIST_CHECK)?.at?.let { runCatching { Instant.parse(it) }.getOrNull() }
        val next = when {
            lastCheckAt != null && (lastWaterAt == null || lastCheckAt.isAfter(lastWaterAt)) -> stillMoistNextAt(lastCheckAt)
            species != null -> {
                val lastAt = lastWaterAt ?: plant.plantedAt?.let { runCatching { Instant.parse(it) }.getOrNull() } ?: Instant.now()
                nextWaterAt(species, plant.potType, plant.potSizeCm, plant.soilType, plant.locationType, envRepository.envFor(plant.locationType), lastAt).nextAt
            }
            else -> (lastWaterAt ?: Instant.now()).plus(7, java.time.temporal.ChronoUnit.DAYS)
        }
        repo.savePlant(plant.copy(nextWaterAt = next.toString()))
    }

    fun deletePlant() {
        viewModelScope.launch {
            repo.deletePlant(plantId)
        }
    }
}
