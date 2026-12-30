package org.silvae.ui.garden

import android.app.Application
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import org.silvae.data.local.entity.CareEventEntity
import org.silvae.data.local.entity.PlantEntity
import org.silvae.domain.care.MOIST_CHECK
import org.silvae.ui.theme.SilvaeTheme
import java.time.Instant
import java.time.temporal.ChronoUnit

/** Garden card today notes for 0.6.2 two-pot behaviour. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class GardenCareNoteUiTest {
    @get:Rule
    val compose = createComposeRule()

    private fun plant(id: String, name: String, potType: String = "plastic") = PlantEntity(
        id = id,
        ownerUid = "u1",
        name = name,
        speciesSlug = "monstera-deliciosa",
        potType = potType,
        nextWaterAt = Instant.now().plus(1, ChronoUnit.DAYS).toString(),
    )

    @Test
    fun `a plant watered today shows Watered today`() {
        val now = Instant.now()
        val plant = plant("p1", "Fern")
        val events = listOf(CareEventEntity(id = "e1", plantId = plant.id, type = "water", at = now.toString()))
        val note = recentCareNotes(listOf(plant), events)[plant.id]
        assertEquals("Watered today", note)

        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                PlantRow(plant = plant, note = note, onOpen = {}, onWaterNow = {}, onStillMoist = {})
            }
        }

        compose.onNodeWithText("Watered today").assertIsDisplayed()
        compose.onNodeWithText("Checked today, still damp").assertDoesNotExist()
    }

    @Test
    fun `a plant checked still moist today shows Checked today still damp`() {
        val now = Instant.now()
        val plant = plant("p2", "Pothos", potType = "terracotta")
        val events = listOf(CareEventEntity(id = "e2", plantId = plant.id, type = MOIST_CHECK, at = now.toString()))
        val note = recentCareNotes(listOf(plant), events)[plant.id]
        assertEquals("Checked today, still damp", note)

        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                PlantRow(plant = plant, note = note, onOpen = {}, onWaterNow = {}, onStillMoist = {})
            }
        }

        compose.onNodeWithText("Checked today, still damp").assertIsDisplayed()
        compose.onNodeWithText("Watered today").assertDoesNotExist()
    }
}
