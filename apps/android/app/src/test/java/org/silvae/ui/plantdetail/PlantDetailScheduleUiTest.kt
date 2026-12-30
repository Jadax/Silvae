package org.silvae.ui.plantdetail

import android.app.Application
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import org.silvae.domain.care.Env
import org.silvae.domain.care.Modifier
import org.silvae.domain.care.Npk
import org.silvae.domain.care.ScheduleResult
import org.silvae.domain.care.Species
import org.silvae.domain.care.SpeciesGrowth
import org.silvae.domain.care.SpeciesIdeal
import org.silvae.domain.care.SpeciesTolerance
import org.silvae.domain.care.SpeciesToxicity
import org.silvae.domain.care.nextWaterAt
import org.silvae.ui.theme.SilvaeTheme
import java.time.Instant

/** "Why this schedule?" card in 0.6.2 PlantDetailScreen. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class PlantDetailScheduleUiTest {
    @get:Rule
    val compose = createComposeRule()

    private val species = Species(
        slug = "monstera-deliciosa",
        commonNames = listOf("Swiss cheese plant"),
        scientificName = "Monstera deliciosa",
        family = "Araceae",
        toxicity = SpeciesToxicity(pets = true),
        ideal = SpeciesIdeal(
            luxMin = 1500.0, luxIdeal = 2500.0, luxMax = 20000.0,
            tempMinC = 18.0, tempMaxC = 30.0, humidityMin = 50.0, humidityMax = 80.0,
            phMin = 5.5, phMax = 7.0, npk = Npk(3.0, 1.0, 2.0),
            waterIntervalDays = 7.0, waterAmountMl = 500.0,
            fertIntervalDays = 14.0, mistIntervalDays = 7.0,
            repotIntervalMonths = 18.0, rotateIntervalDays = 30.0,
        ),
        tolerance = SpeciesTolerance(drought = "LOW", shade = "MED", cold = "LOW"),
        growth = SpeciesGrowth(rate = "FAST", maxHeightCm = 300.0),
    )

    @Test
    fun `schedule card shows interval and labelled modifier percentages`() {
        val schedule = ScheduleResult(
            nextAt = Instant.parse("2026-12-30T00:00:00Z"),
            intervalDays = 5.0,
            modifiers = listOf(
                Modifier("terracottaPot", -0.15),
                Modifier("smallPot", -0.2),
                Modifier("selfWateringPot", 0.5),
            ),
        )

        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                WhyThisScheduleCard(schedule = schedule, typicalIntervalDays = 7.0)
            }
        }

        compose.onNodeWithText("Why this schedule?").assertIsDisplayed()
        compose.onNodeWithText("Every 5 days for this plant (typical for the species: 7 days)").assertExists()
        compose.onNodeWithText("Terracotta wicks water away: -15%").assertExists()
        compose.onNodeWithText("Small pot dries out quickly: -20%").assertExists()
        compose.onNodeWithText("Self-watering pot holds a reserve: +50%").assertExists()
        compose.onNodeWithText("Check with a finger first", substring = true).assertExists()
    }

    @Test
    fun `schedule card renders a real terracotta schedule`() {
        val env = Env(tempC = 22.0, rh = 55.0, uvIndex = 2.0, season = "spring")
        val schedule = nextWaterAt(
            species = species,
            potType = "terracotta",
            potSizeCm = 20.0,
            soilType = "standard",
            locationType = "indoor",
            env = env,
            last = Instant.parse("2026-12-30T00:00:00Z"),
        )
        assertTrue(schedule.modifiers.any { it.name == "terracottaPot" && it.delta == -0.15 })

        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                WhyThisScheduleCard(schedule = schedule, typicalIntervalDays = species.ideal.waterIntervalDays)
            }
        }

        compose.onNodeWithText("Why this schedule?").assertIsDisplayed()
        compose.onNodeWithText("Every ${Math.round(schedule.intervalDays)} days for this plant (typical for the species: 7 days)").assertExists()
        compose.onNodeWithText("Terracotta wicks water away: -15%").assertExists()
        compose.onNodeWithText("Growing fast this season: -10%").assertExists()
    }
}
