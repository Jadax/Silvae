package org.silvae.ui

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.FileProvider
import java.io.File
import java.util.UUID

/** Camera + gallery choices for any screen that needs a plant photo. */
class PhotoPickerActions(val takePhoto: () -> Unit, val chooseFromAlbum: () -> Unit)

/** A fresh app-private FileProvider Uri for the camera to write a full-size photo into. */
fun newCameraUri(context: Context): Uri {
    val dir = File(context.cacheDir, "camera").apply { mkdirs() }
    val file = File(dir, "photo-${UUID.randomUUID()}.jpg")
    return FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
}

/**
 * Shared "Take photo" / "Choose from album" launchers, matching the web app's
 * two photo buttons. The camera writes into our cache via FileProvider so the
 * rest of the app reads it exactly like a gallery Uri.
 */
@Composable
fun rememberPhotoPicker(onPicked: (Uri) -> Unit): PhotoPickerActions {
    val context = LocalContext.current
    var cameraUri by remember { mutableStateOf<Uri?>(null) }

    val takePicture = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { ok ->
        val uri = cameraUri
        if (ok && uri != null) onPicked(uri)
    }
    val chooseFromAlbum = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) onPicked(uri)
    }

    return PhotoPickerActions(
        takePhoto = {
            val uri = newCameraUri(context)
            cameraUri = uri
            takePicture.launch(uri)
        },
        chooseFromAlbum = { chooseFromAlbum.launch("image/*") },
    )
}
