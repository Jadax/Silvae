package org.silvae.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.google.firebase.FirebaseException
import com.google.firebase.FirebaseNetworkException
import com.google.firebase.auth.AuthCredential
import com.google.firebase.auth.FirebaseAuthInvalidCredentialsException
import com.google.firebase.auth.FirebaseAuthInvalidUserException
import com.google.firebase.auth.FirebaseAuthUserCollisionException
import com.google.firebase.auth.FirebaseAuthWeakPasswordException
import com.google.firebase.auth.FirebaseUser
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import org.silvae.data.sync.CloudSync
import javax.inject.Inject

sealed interface AuthStatus {
    data object Loading : AuthStatus
    data object SignedOut : AuthStatus
    data class SignedIn(val user: FirebaseUser) : AuthStatus
}

enum class AuthMode { SIGN_UP, SIGN_IN }

data class AuthFormState(
    val mode: AuthMode = AuthMode.SIGN_UP,
    val name: String = "",
    val email: String = "",
    val password: String = "",
    val busy: Boolean = false,
    val error: String? = null,
)

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val repo: AuthRepository,
    private val cloudSync: CloudSync,
) : ViewModel() {

    val status: StateFlow<AuthStatus> = repo.authState()
        .map { user -> if (user != null) AuthStatus.SignedIn(user) else AuthStatus.SignedOut }
        .stateIn(viewModelScope, SharingStarted.Eagerly, AuthStatus.Loading)

    private val _form = MutableStateFlow(AuthFormState())
    val form: StateFlow<AuthFormState> = _form

    /** Google credential waiting to be linked after the person signs in with their password. */
    private var pendingGoogleCredential: AuthCredential? = null

    fun setMode(mode: AuthMode) = _form.update { it.copy(mode = mode, error = null) }
    fun setName(value: String) = _form.update { it.copy(name = value) }
    fun setEmail(value: String) = _form.update { it.copy(email = value) }
    fun setPassword(value: String) = _form.update { it.copy(password = value) }

    fun submit() {
        val state = _form.value
        _form.update { it.copy(busy = true, error = null) }
        viewModelScope.launch {
            try {
                if (state.mode == AuthMode.SIGN_UP) {
                    repo.signUp(state.email, state.password, state.name)
                } else {
                    repo.signIn(state.email, state.password)
                    // If a Google sign-in was blocked because this email already
                    // had a password account, link Google now that we've proven
                    // ownership, so Continue with Google works next time.
                    pendingGoogleCredential?.let { credential ->
                        runCatching { repo.linkGoogle(credential) }
                        pendingGoogleCredential = null
                    }
                }
                _form.update { it.copy(busy = false) }
            } catch (e: Exception) {
                _form.update { it.copy(busy = false, error = friendlyError(e)) }
            }
        }
    }

    fun onGoogleIdToken(idToken: String, googleEmail: String? = null) {
        _form.update { it.copy(busy = true, error = null) }
        viewModelScope.launch {
            val credential = repo.googleCredential(idToken)
            try {
                repo.signInWithGoogle(credential)
                pendingGoogleCredential = null
                _form.update { it.copy(busy = false) }
            } catch (e: FirebaseAuthUserCollisionException) {
                // Firebase allows one account per email. This email already has
                // a password account: switch to sign-in and link Google to it
                // once they enter their password.
                pendingGoogleCredential = credential
                _form.update {
                    it.copy(
                        busy = false,
                        mode = AuthMode.SIGN_IN,
                        email = it.email.ifBlank { googleEmail.orEmpty() },
                        error = "You already have an account with this email. Sign in with your password below and we'll link Google to it, so Continue with Google works next time.",
                    )
                }
            } catch (e: Exception) {
                _form.update { it.copy(busy = false, error = friendlyError(e)) }
            }
        }
    }

    fun onGoogleError(message: String) = _form.update { it.copy(busy = false, error = message) }

    /** Edits made on this device that haven't reached the cloud yet (tries to send them first). */
    suspend fun unsyncedChanges(): Int = cloudSync.unsyncedCount()

    /** Signs out and clears this device, so the next person to sign in starts clean. */
    fun signOut() {
        viewModelScope.launch { cloudSync.signOutAndWipe() }
    }

    private fun friendlyError(e: Exception): String = when (e) {
        is FirebaseAuthUserCollisionException -> "That email already has an account — try signing in instead."
        is FirebaseAuthInvalidCredentialsException -> "That email and password don't match."
        is FirebaseAuthInvalidUserException -> "No account found for that email."
        is FirebaseAuthWeakPasswordException -> "Choose a password with at least 6 characters."
        is FirebaseNetworkException -> "Network error. Check your connection and try again."
        is FirebaseException -> e.localizedMessage ?: "Something went wrong. Please try again."
        else -> e.localizedMessage ?: "Something went wrong. Please try again."
    }
}
