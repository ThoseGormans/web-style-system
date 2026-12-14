package example.maintenance

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.error
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

private val names = listOf(
    "Inspection report", "Repair estimate", "Warranty", "Invoice", "Service notes",
    "Material quote", "Inspection report", "Site plan", "Work order"
)

private fun workshop(index: Int) = if (index % 2 == 0) "North workshop" else "South workshop"

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme(colorScheme = if (androidx.compose.foundation.isSystemInDarkTheme())
                darkColorScheme() else lightColorScheme()) {
                Surface(Modifier.fillMaxSize()) { Maintenance(this) }
            }
        }
    }
}

@Composable
private fun Maintenance(activity: MainActivity) {
    val prefs = remember { activity.getSharedPreferences("fixture", Context.MODE_PRIVATE) }
    var queue by remember { mutableStateOf(prefs.getString("pending", "").orEmpty()) }
    var records by remember { mutableIntStateOf(prefs.getInt("records", 0)) }
    var title by rememberSaveable { mutableStateOf("") }
    var location by rememberSaveable { mutableStateOf("") }
    var notes by rememberSaveable { mutableStateOf("Replace the damaged shelf bracket.") }
    var attempted by rememberSaveable { mutableStateOf(false) }
    var presses by rememberSaveable { mutableIntStateOf(0) }
    var failure by rememberSaveable { mutableStateOf("") }
    var mode by rememberSaveable { mutableStateOf("Online") }
    var screen by rememberSaveable { mutableStateOf("request") }
    var query by rememberSaveable { mutableStateOf("") }
    var filter by rememberSaveable { mutableStateOf("All") }
    var count by rememberSaveable { mutableIntStateOf(9) }
    var refreshed by rememberSaveable { mutableIntStateOf(0) }
    var sort by rememberSaveable { mutableStateOf(false) }
    var selected by rememberSaveable { mutableIntStateOf(0) }
    var attachment by rememberSaveable { mutableStateOf(false) }
    val removed = remember { mutableStateListOf<Int>() }
    val requestScroll = rememberScrollState()
    val listScroll = rememberScrollState()
    val detailScroll = rememberScrollState()
    val focus = LocalFocusManager.current
    val titleFocus = remember { FocusRequester() }
    val locationFocus = remember { FocusRequester() }
    fun back() { screen = if (screen == "cards") "list" else "request" }
    fun synchronize() {
        if (records != 0) return
        val next = records + 1
        if (prefs.edit().putInt("records", next).remove("pending").commit()) {
            records = next
            queue = ""
            failure = ""
        } else failure = "Local write uncertain. Check the fixture."
    }
    BackHandler(enabled = screen != "request") { back() }
    val scroll = when (screen) {
        "list" -> listScroll
        "cards" -> detailScroll
        else -> requestScroll
    }
    Column(Modifier.fillMaxSize().safeDrawingPadding().imePadding()
        .verticalScroll(scroll).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        if (screen != "request") TextButton(onClick = { back() }) { Text("Back") }
        when (screen) {
            "request" -> {
                Text("New request", Modifier.testTag("request-top"),
                    style = MaterialTheme.typography.headlineSmall)
                val missingTitle = attempted && title.isBlank()
                val missingLocation = attempted && location.isEmpty()
                OutlinedTextField(title, { title = it }, label = { Text("Title (required)") },
                    singleLine = true, isError = missingTitle,
                    modifier = Modifier.fillMaxWidth().testTag("title").focusRequester(titleFocus)
                        .semantics { if (missingTitle) error("Enter a title.") })
                if (missingTitle) Text("Enter a title.", color = MaterialTheme.colorScheme.error)
                Choice("Location (required)", location.ifEmpty { "Choose a location" },
                    listOf("North workshop", "South workshop"),
                    Modifier.focusRequester(locationFocus).semantics {
                        if (missingLocation) error("Choose a location.")
                    }) { location = it }
                if (missingLocation) Text("Choose a location.", color = MaterialTheme.colorScheme.error)
                OutlinedTextField(notes, { notes = it }, label = { Text("Description") },
                    modifier = Modifier.fillMaxWidth().testTag("notes"))
                Button(modifier = Modifier.fillMaxWidth().testTag("save"), onClick = {
                    if (failure.isEmpty() && queue.isEmpty()) {
                        attempted = true
                        when {
                            title.isBlank() -> titleFocus.requestFocus()
                            location.isEmpty() -> locationFocus.requestFocus()
                            else -> {
                                focus.clearFocus()
                                presses++
                                if (records == 0) when (mode) {
                                    "Online" -> synchronize()
                                    "Offline" -> {
                                        val pending = listOf(title, location, notes,
                                            if (attachment) "Bracket.pdf" else "").joinToString("\n")
                                        if (prefs.edit().putString("pending", pending).commit()) queue = pending
                                        else failure = "Local write uncertain. Check the fixture."
                                    }
                                    else -> failure = "$mode — check the request before resubmitting."
                                }
                            }
                        }
                    }
                }) { Text("Save") }
                if (attempted) TextButton(onClick = { focus.clearFocus() }) { Text("Done") }
                Text(when {
                    failure.isNotEmpty() -> failure
                    records > 0 -> "Synchronized with fixture"
                    queue.isNotEmpty() -> "Queued offline"
                    else -> "Draft"
                }, Modifier.testTag("status"))
                Text("Records: $records", Modifier.testTag("records"))
                Text("Valid presses: $presses", Modifier.testTag("presses"))
                if (queue.isNotEmpty()) {
                    Text(queue, Modifier.testTag("pending"))
                    Button(onClick = { synchronize() }) { Text("Reconnect") }
                }
                TextButton(onClick = {
                    focus.clearFocus()
                    screen = "list"
                }) { Text("Documents") }
                TextButton(onClick = { attachment = !attachment }) {
                    Text(if (attachment) "Remove Bracket.pdf" else "Attach fictional file")
                }
                Choice("Fixture mode", mode,
                    listOf("Online", "Offline", "Denied", "Rejected", "Interrupted", "Uncertain")) {
                    mode = it
                }
            }
            "list" -> {
                Text("Documents", style = MaterialTheme.typography.headlineSmall)
                OutlinedTextField(query, { query = it }, label = { Text("Search documents") },
                    singleLine = true, modifier = Modifier.fillMaxWidth().testTag("search"))
                Row {
                    TextButton(onClick = { sort = !sort }) {
                        Text(if (sort) "Sort by ID" else "Sort by name")
                    }
                    TextButton(onClick = { refreshed++ }) { Text("Refresh") }
                }
                Choice("Location filter", filter, listOf("All", "North workshop", "South workshop")) {
                    filter = it
                }
                val ids = (0 until count).filter {
                    it !in removed && names[it].contains(query, ignoreCase = true)
                        && (filter == "All" || filter == workshop(it))
                }.sortedWith(compareBy({ if (sort) names[it] else "" }, { it }))
                Text("${ids.size} records · Refresh $refreshed", Modifier.testTag("total"))
                if (ids.isEmpty()) Text("No results")
                ids.forEach { i ->
                    val id = "doc-0${i + 1}"
                    TextButton(modifier = Modifier.fillMaxWidth().testTag(id), onClick = {
                        focus.clearFocus()
                        selected = i
                        screen = "cards"
                    }) {
                        Column(Modifier.weight(1f)) {
                            Text(names[i])
                            Text(workshop(i), style = MaterialTheme.typography.bodySmall)
                        }
                        Text(id)
                    }
                }
                Choice("Sample count", count.toString(), listOf("0", "1", "5", "6", "9")) {
                    count = it.toInt()
                }
            }
            "cards" -> {
                Text(names[selected], Modifier.testTag("document-name"),
                    style = MaterialTheme.typography.headlineSmall)
                Text("doc-0${selected + 1}", Modifier.testTag("record"))
                Text(workshop(selected))
                var long by remember { mutableStateOf(false) }
                val kind = if (long) "Inspection certificate" else "PDF"
                Text("12 Dec 2026 · $kind")
                var confirm by remember { mutableStateOf(false) }
                OutlinedButton(onClick = { confirm = true }) { Text("Remove") }
                TextButton(onClick = { long = !long }) { Text("Change sample length") }
                if (confirm) AlertDialog(
                    onDismissRequest = { confirm = false },
                    title = { Text("Remove document?") },
                    dismissButton = { TextButton(onClick = { confirm = false }) { Text("Cancel") } },
                    confirmButton = {
                        Button(onClick = { removed.add(selected); back() }) { Text("Remove") }
                    })
            }
        }
    }
}

@Composable
private fun Choice(label: String, current: String, choices: List<String>,
                   modifier: Modifier = Modifier, choose: (String) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Box {
        OutlinedButton(modifier = modifier.testTag(label), onClick = { open = true }) {
            Text("$label · $current")
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            choices.forEach { value ->
                DropdownMenuItem(text = { Text(value) }, onClick = { open = false; choose(value) })
            }
        }
    }
}
