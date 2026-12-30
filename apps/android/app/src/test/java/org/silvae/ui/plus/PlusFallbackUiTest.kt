package org.silvae.ui.plus

import android.app.Application
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import org.silvae.data.billing.PlusState
import org.silvae.ui.theme.SilvaeTheme

/** Plus screen copy when Google Play billing is unavailable. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class PlusFallbackUiTest {
    @get:Rule
    val compose = createComposeRule()

    private val fallback =
        "Google Play isn't available on this device, so Silvae Plus can't be bought here. The free app still works."

    @Test
    fun `unavailable Play Store message is shown with a retry action`() {
        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                PlusContent(
                    state = PlusState(storeAvailable = false, message = fallback),
                    onBack = {},
                    onOpenUrl = {},
                    onBuy = {},
                    onRestore = {},
                    onClearMessage = {},
                )
            }
        }

        compose.onNodeWithText(fallback).assertExists()
        compose.onNodeWithText("Retry / Restore purchases").assertExists()
        compose.onNodeWithText("Silvae Plus").assertIsDisplayed()
    }

    @Test
    fun `dismissing the unavailable message calls clear`() {
        var cleared = false
        compose.setContent {
            SilvaeTheme(darkTheme = false) {
                PlusContent(
                    state = PlusState(storeAvailable = false, message = fallback),
                    onBack = {},
                    onOpenUrl = {},
                    onBuy = {},
                    onRestore = {},
                    onClearMessage = { cleared = true },
                )
            }
        }

        compose.onNodeWithText("Dismiss").performScrollTo().performClick()
        assertTrue(cleared)
    }
}
