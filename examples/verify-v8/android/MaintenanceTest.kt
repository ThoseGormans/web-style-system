package example.maintenance

import android.content.Context
import android.graphics.Bitmap
import android.view.WindowInsets
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import java.io.ByteArrayOutputStream
import java.io.File
import java.security.MessageDigest
import java.time.Instant

class MaintenanceTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    private val views = JSONArray()
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val output get() = File(context.filesDir, "capture")

    private fun reset() {
        check(context.packageName == "example.maintenance")
        check(context.getSharedPreferences("fixture", Context.MODE_PRIVATE).edit().clear().commit())
        ui.activityRule.scenario.recreate()
        tag("records").assertTextEquals("Records: 0")
    }

    private fun tag(id: String) = ui.onNodeWithTag(id)
    private fun click(label: String) = ui.onNodeWithText(label).performScrollTo().performClick()
    private fun text(id: String) = tag(id).fetchSemanticsNode()
        .config[SemanticsProperties.Text].first().text
    private fun notes() = tag("notes").fetchSemanticsNode().config[SemanticsProperties.EditableText].text
    private fun records() = text("records").substringAfter(": ").toInt()
    private fun ids() = ui.onAllNodes(SemanticsMatcher("document identifier") { node ->
        node.config.getOrNull(SemanticsProperties.TestTag)?.startsWith("doc-") == true
    }).fetchSemanticsNodes().map { it.config[SemanticsProperties.TestTag] }

    private fun valid() {
        tag("title").performTextInput("Repair shelf")
        tag("Location (required)").performScrollTo().performClick()
        ui.onNodeWithText("North workshop").performClick()
    }

    private fun capture(task: String, id: String, actions: JSONObject) {
        ui.waitForIdle()
        val node = tag(id).assertIsDisplayed().fetchSemanticsNode()
        val bounds = node.boundsInRoot
        val density = ui.activity.resources.displayMetrics.density
        val label = if (id == "title") {
            ui.onNodeWithText("Title (required)", useUnmergedTree = true)
                .fetchSemanticsNode().config[SemanticsProperties.Text].first().text
        } else text(id)
        val view = ui.activity.window.decorView
        ui.waitUntil(5000) {
            ui.runOnUiThread {
                val insets = view.rootWindowInsets
                insets != null && !insets.isVisible(WindowInsets.Type.ime())
            }
        }
        val buffer = ByteArrayOutputStream()
        check(ui.onRoot().captureToImage().asAndroidBitmap().compress(Bitmap.CompressFormat.PNG, 100, buffer))
        val bytes = buffer.toByteArray()
        File(output, "$task.png").writeBytes(bytes)
        val hash = MessageDigest.getInstance("SHA-256").digest(bytes)
            .joinToString("") { "%02x".format(it) }
        views.put(JSONObject().put("task", task).put("sha256", hash)
            .put("measurements", JSONObject().put("width", bounds.width / density)
                .put("height", bounds.height / density).put("unit", "dp")
                .put("x", bounds.left / density).put("y", bounds.top / density))
            .put("accessibility", JSONObject().put("name", label).put("element", id)
                .put("error", node.config.getOrNull(SemanticsProperties.Error).orEmpty())
                .put("editable", node.config.contains(SemanticsProperties.EditableText)))
            .put("actions", actions))
    }

    @Test fun captureThree() {
        reset()
        check(output.mkdir()) { "Export the previous fictional run and use a fresh emulator" }
        val draft = notes()
        assertEquals("Replace the damaged shelf bracket.", draft)
        click("Attach fictional file")
        tag("save").performScrollTo().performClick()
        tag("title").assertIsFocused()
        ui.onNodeWithText("Enter a title.").assertExists()
        ui.onNodeWithText("Choose a location.").assertExists()
        val actions = JSONObject().put("invalid", records())
        click("Done")
        tag("title").performScrollTo().performTextInput("Repair shelf")
        ui.onNodeWithText("Enter a title.").assertDoesNotExist()
        ui.onNodeWithText("Choose a location.").assertExists()
        actions.put("lost", if (draft == notes()) 0 else 1)
        assertEquals(0, records())
        click("Done")
        tag("Location (required)").performScrollTo().performClick()
        ui.onNodeWithText("North workshop").performClick()
        tag("title").performScrollTo().performTextClearance()
        tag("save").performScrollTo().performClick()
        tag("title").assertIsFocused()
        ui.onNodeWithText("Enter a title.").assertExists()
        ui.onNodeWithText("Choose a location.").assertDoesNotExist()
        ui.onNodeWithText("Remove Bracket.pdf").assertExists()
        assertEquals(0, records())
        click("Done")
        tag("request-top").performScrollTo()
        capture("request", "title", actions)
        tag("title").performTextInput("Repair shelf")
        click("Done")
        tag("save").performScrollTo().performTouchInput { doubleClick() }
        tag("presses").assertTextEquals("Valid presses: 2")
        val saved = records()
        actions.put("saved", saved).put("duplicates", maxOf(0, saved - 1))
            .put("presses", text("presses").substringAfter(": ").toInt())
        click("Documents")
        val documents = ids()
        capture("list", "doc-01", JSONObject().put("ids", JSONArray(documents)))
        tag("doc-01").performClick()
        val before = text("record")
        click("Remove")
        ui.onNodeWithText("Cancel").performClick()
        val kept = text("record") == before
        capture("cards", "document-name", JSONObject().put("cancelPreserved", kept))
        click("Change sample length")
        File(output, "long.png").outputStream().use {
            check(ui.onRoot().captureToImage().asAndroidBitmap().compress(Bitmap.CompressFormat.PNG, 100, it))
        }
        File(output, "run.json").writeText(JSONObject().put("identity", wssIdentity)
            .put("captured", Instant.now().toString()).put("views", views).toString())
        assertEquals(0, actions.getInt("invalid"))
        assertEquals(0, actions.getInt("lost"))
        assertEquals(1, saved)
        assertEquals((1..9).map { "doc-0$it" }, documents)
        assertTrue(kept)
    }

    private fun mode(name: String) {
        tag("Fixture mode").performScrollTo().performClick()
        ui.onNodeWithText(name).performClick()
    }

    // Run these two methods separately with a process stop between them.
    @Test fun queue() {
        reset()
        mode("Offline")
        valid()
        click("Save")
        tag("status").assertTextEquals("Queued offline")
        assertEquals(0, records())
    }

    @Test fun reconnect() {
        tag("status").assertTextEquals("Queued offline")
        assertTrue(text("pending").contains("Repair shelf"))
        click("Reconnect")
        tag("status").assertTextEquals("Synchronized with fixture")
        assertEquals(1, records())
        ui.activityRule.scenario.recreate()
        assertEquals(1, records())
        ui.onNodeWithText("Reconnect").assertDoesNotExist()
    }

    @Test fun refusal() {
        reset()
        val fault = requireNotNull(InstrumentationRegistry.getArguments().getString("fixtureMode"))
        check(fault in listOf("Denied", "Rejected", "Interrupted", "Uncertain"))
        mode(fault)
        valid()
        click("Save")
        assertTrue(text("status").startsWith(fault))
        assertEquals(0, records())
        tag("title").assertTextContains("Repair shelf")
    }

    @Test fun searchAndBack() {
        reset()
        click("Documents")
        for (n in listOf(0, 1, 5, 6, 9)) {
            tag("Sample count").performScrollTo().performClick()
            ui.onNodeWithText(n.toString()).performClick()
            assertEquals(n, ids().size)
        }
        click("Refresh")
        assertTrue(text("total").endsWith("Refresh 1"))
        click("Sort by name")
        tag("search").performScrollTo().performTextInput("Inspection")
        assertEquals(listOf("doc-01", "doc-07"), ids())
        tag("doc-01").performScrollTo().performClick()
        ui.runOnIdle { ui.activity.onBackPressedDispatcher.onBackPressed() }
        assertEquals(listOf("doc-01", "doc-07"), ids())
        tag("search").performTextReplacement("No such item")
        ui.onNodeWithText("No results").assertExists()
    }
}
