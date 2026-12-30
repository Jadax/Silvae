package org.silvae.ui.account

import android.Manifest
import android.content.Intent
import android.net.Uri
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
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
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import org.silvae.BuildConfig
import org.silvae.auth.AuthStatus
import org.silvae.auth.AuthViewModel
import org.silvae.ui.plus.PlusViewModel
import kotlinx.coroutines.launch

@Composable
fun AccountScreen(
    padding: PaddingValues,
    onOpenPlus: () -> Unit,
    authViewModel: AuthViewModel = hiltViewModel(),
    settingsViewModel: SettingsViewModel = hiltViewModel(),
    deleteAccountViewModel: DeleteAccountViewModel = hiltViewModel(),
    plusViewModel: PlusViewModel = hiltViewModel(),
) {
    val status by authViewModel.status.collectAsState()
    val settings by settingsViewModel.settings.collectAsState()
    val location by settingsViewModel.location.collectAsState()
    val deleteState by deleteAccountViewModel.state.collectAsState()
    val plusState by plusViewModel.state.collectAsState()
    val context = LocalContext.current
    var confirmingDelete by remember { mutableStateOf(false) }
    var pendingSignOut by remember { mutableStateOf(0) }
    val scope = rememberCoroutineScope()

    if (pendingSignOut > 0) {
        AlertDialog(
            onDismissRequest = { pendingSignOut = 0 },
            title = { Text("Some changes haven't synced") },
            text = { Text("$pendingSignOut change${if (pendingSignOut == 1) "" else "s"} made on this phone haven't reached the cloud yet (you may be offline). Signing out now removes them from this phone.") },
            confirmButton = { TextButton(onClick = { pendingSignOut = 0; authViewModel.signOut() }) { Text("Sign out anyway") } },
            dismissButton = { TextButton(onClick = { pendingSignOut = 0 }) { Text("Stay signed in") } },
        )
    }

    LaunchedEffect(deleteState.done) {
        if (deleteState.done) authViewModel.signOut()
    }

    val permissionLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { granted ->
        if (granted.values.any { it }) settingsViewModel.detectLocation()
    }

    Column(modifier = Modifier.fillMaxSize().padding(padding).padding(18.dp).verticalScroll(rememberScrollState()).imePadding()) {
        Text("You", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.ExtraBold)

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 16.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp)) {
                val signedIn = status as? AuthStatus.SignedIn
                Text(signedIn?.user?.displayName ?: signedIn?.user?.email ?: "", fontWeight = FontWeight.Bold)
                Text(
                    "Your plants, care history, journal photos and pets setting sync to every device you sign in on. Your location stays on this phone.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Button(
                    onClick = {
                        scope.launch {
                            val unsynced = authViewModel.unsyncedChanges()
                            if (unsynced > 0) pendingSignOut = unsynced else authViewModel.signOut()
                        }
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary),
                    modifier = Modifier.padding(top = 12.dp),
                ) { Text("Sign out") }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
        ) {
            Column(Modifier.padding(18.dp)) {
                Text("Silvae Plus", fontWeight = FontWeight.Bold)
                Text(
                    if (plusState.plus) "You're a supporter. Unlimited photo IDs are active."
                    else "Unlimited plant photo IDs and health checks. The free plan includes 5 photo IDs a month.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Button(
                    onClick = onOpenPlus,
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary),
                    modifier = Modifier.padding(top = 10.dp),
                ) { Text(if (plusState.plus) "Manage Silvae Plus" else "Get Silvae Plus") }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp)) {
                Text("Where are your plants?", fontWeight = FontWeight.Bold)
                Text(
                    settings?.locationLabel?.let { "Using weather for $it." }
                        ?: "Set your location for real weather, seasons, and outdoor warnings.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Button(
                    onClick = {
                        permissionLauncher.launch(arrayOf(Manifest.permission.ACCESS_COARSE_LOCATION))
                    },
                    enabled = !location.detecting,
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary),
                    modifier = Modifier.padding(top = 10.dp),
                ) { Text(if (location.detecting) "Finding you…" else "📍 Use my current location") }

                OutlinedTextField(
                    value = location.query,
                    onValueChange = settingsViewModel::setQuery,
                    label = { Text("Or search for a city") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 6.dp),
                )
                OutlinedButton(onClick = settingsViewModel::search, enabled = !location.searching && location.query.isNotBlank()) {
                    Text(if (location.searching) "…" else "Search")
                }
                location.results.forEach { place ->
                    Text(
                        place.label,
                        modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp)
                            .clickable { settingsViewModel.choosePlace(place) },
                        color = MaterialTheme.colorScheme.primary,
                        fontWeight = FontWeight.Bold,
                    )
                }
                location.message?.let { Text(it, modifier = Modifier.padding(top = 8.dp)) }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp)) {
                Text("Do pets live here?", fontWeight = FontWeight.Bold)
                Text("We'll flag risky plants for your cat or dog and add a pet-safe filter to Discover.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 8.dp)) {
                    Checkbox(checked = settings?.petCat == true, onCheckedChange = { settingsViewModel.setPets(it, settings?.petDog == true) })
                    Text("🐱 Cat")
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = settings?.petDog == true, onCheckedChange = { settingsViewModel.setPets(settings?.petCat == true, it) })
                    Text("🐶 Dog")
                }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp)) {
                Text("Something not right?", fontWeight = FontWeight.Bold)
                Text(
                    "Tell me what happened and I'll look into it. The button opens your email app with the phone details already filled in.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                OutlinedButton(
                    onClick = {
                        val subject = "Silvae ${BuildConfig.VERSION_NAME} feedback"
                        val body = "\n\nWhat happened:\n\n\nWhat I expected:\n\n\n" +
                            "Device: ${Build.MODEL}, Android ${Build.VERSION.RELEASE}, Silvae ${BuildConfig.VERSION_NAME}"
                        val mail = Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:astraiva.apps@gmail.com")).apply {
                            putExtra(Intent.EXTRA_SUBJECT, subject)
                            putExtra(Intent.EXTRA_TEXT, body)
                        }
                        runCatching { context.startActivity(mail) }
                    },
                    modifier = Modifier.padding(top = 10.dp),
                ) { Text("Send feedback") }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 24.dp),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        ) {
            Column(Modifier.padding(18.dp)) {
                Text("Delete account", fontWeight = FontWeight.Bold)
                Text(
                    "Permanently deletes your account and every plant, photo, and care record tied to it. This can't be undone.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                deleteState.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(top = 8.dp)) }
                OutlinedButton(
                    onClick = { confirmingDelete = true },
                    enabled = !deleteState.busy,
                    modifier = Modifier.padding(top = 10.dp),
                ) { Text(if (deleteState.busy) "Deleting…" else "Delete account and data", color = MaterialTheme.colorScheme.error) }
            }
        }
    }

    if (confirmingDelete) {
        AlertDialog(
            onDismissRequest = { confirmingDelete = false },
            title = { Text("Delete your account?") },
            text = { Text("This permanently deletes your account, plants, photos, and care history. This can't be undone.") },
            confirmButton = {
                TextButton(onClick = { confirmingDelete = false; deleteAccountViewModel.deleteAccount() }) {
                    Text("Delete everything", color = MaterialTheme.colorScheme.error)
                }
            },
            dismissButton = { TextButton(onClick = { confirmingDelete = false }) { Text("Cancel") } },
        )
    }
}
