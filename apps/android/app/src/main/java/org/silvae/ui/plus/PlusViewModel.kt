package org.silvae.ui.plus

import android.app.Activity
import androidx.lifecycle.ViewModel
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.StateFlow
import org.silvae.data.billing.PlusRepository
import org.silvae.data.billing.PlusState
import javax.inject.Inject

@HiltViewModel
class PlusViewModel @Inject constructor(
    private val repo: PlusRepository,
) : ViewModel() {
    val state: StateFlow<PlusState> = repo.state

    fun open() = repo.open()
    fun restore() = repo.restore()
    fun buy(activity: Activity, option: String) = repo.buy(activity, option)
    fun clearMessage() = repo.clearMessage()
}
