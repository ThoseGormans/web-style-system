import XCTest
import CryptoKit

// UI-test target only. Every artifact belongs to one isolated test invocation.
final class MaintenanceTests: XCTestCase {
    private var views = [[String: Any]]()

    @MainActor
    private func launch(_ options: [String] = [], reset: Bool = true) -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launchArguments = ["fixture-test"] + (reset ? ["fixture-reset"] : []) + options
        app.launch()
        XCTAssertTrue(app.buttons["save"].waitForExistence(timeout: 8))
        return app
    }

    private func attach(_ name: String, _ bytes: Data, _ type: String) {
        let record = XCTAttachment(data: bytes, uniformTypeIdentifier: type)
        record.name = name
        record.lifetime = .keepAlways
        add(record)
    }

    @MainActor
    private func dismissEntry(_ app: XCUIApplication) {
        if app.buttons["done"].exists { app.buttons["done"].tap() }
        XCTAssertTrue(app.keyboards.count == 0 || app.keyboards.firstMatch.waitForNonExistence(timeout: 3))
    }

    @MainActor
    private func capture(_ task: String, _ app: XCUIApplication, _ control: XCUIElement,
                         _ actions: [String: Any]) {
        XCTAssertEqual(app.keyboards.count, 0)
        XCTAssertTrue(control.isHittable)
        let frame = control.frame
        let data = app.screenshot().pngRepresentation
        attach(task + ".png", data, "public.png")
        let hash = SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        views.append([
            "task": task, "sha256": hash, "actions": actions,
            "measurements": ["width": frame.width, "height": frame.height, "unit": "pt",
                             "x": frame.minX, "y": frame.minY] as [String: Any],
            "accessibility": ["name": control.label, "enabled": control.isEnabled,
                              "element": control.identifier,
                              "roleCode": control.elementType.rawValue] as [String: Any]
        ])
    }

    @MainActor
    private func enterValid(_ app: XCUIApplication) {
        enterTitle(app)
        app.buttons["location"].tap()
        app.buttons["North workshop"].tap()
    }

    @MainActor
    private func integer(_ app: XCUIApplication, _ name: String) throws -> Int {
        let suffix = try XCTUnwrap(app.staticTexts[name].label.split(separator: " ").last)
        return try XCTUnwrap(Int(suffix))
    }

    @MainActor
    func testCapture() throws {
        let app = launch()
        let identity = app.staticTexts["identity"].label
        let notes = app.descendants(matching: .any)["notes"]
        let original = try XCTUnwrap(notes.value as? String)
        XCTAssertEqual(original, "Replace the damaged shelf bracket.")
        if !app.buttons["Attach fictional file"].isHittable { app.swipeUp() }
        app.buttons["Attach fictional file"].tap()
        app.swipeDown()
        app.buttons["save"].tap()
        XCTAssertTrue(app.staticTexts["title-error"].waitForExistence(timeout: 3))
        XCTAssertTrue(app.staticTexts["location-error"].exists)
        let invalid = try integer(app, "records")
        dismissEntry(app)
        enterTitle(app)
        XCTAssertFalse(app.staticTexts["title-error"].exists)
        XCTAssertTrue(app.staticTexts["location-error"].exists)
        let retained = (notes.value as? String) == original
        XCTAssertEqual(try integer(app, "records"), 0)
        app.buttons["location"].tap()
        app.buttons["North workshop"].tap()
        app.buttons["Clear title"].tap()
        app.buttons["save"].tap()
        XCTAssertTrue(app.staticTexts["title-error"].exists)
        XCTAssertFalse(app.staticTexts["location-error"].exists)
        XCTAssertTrue(app.staticTexts["Bracket.pdf"].exists)
        XCTAssertEqual(try integer(app, "records"), 0)
        dismissEntry(app)
        capture("request", app, app.textFields["title"], [:])
        enterTitle(app)
        app.buttons["save"].doubleTap()
        let presses = try integer(app, "presses")
        XCTAssertEqual(presses, 2)
        let saved = try integer(app, "records")
        views[0]["actions"] = ["invalid": invalid, "saved": saved, "lost": retained ? 0 : 1,
                               "duplicates": max(0, saved - 1), "presses": presses]
        if !app.buttons["documents"].isHittable { app.swipeUp() }
        app.buttons["documents"].tap()
        XCTAssertTrue(app.buttons["doc-01"].waitForExistence(timeout: 3))
        let ids = app.buttons.allElementsBoundByAccessibilityElement
            .map(\.identifier).filter { $0.hasPrefix("doc-") }
        capture("list", app, app.buttons["doc-01"], ["ids": ids])
        app.buttons["doc-01"].tap()
        let before = app.staticTexts["record"].label
        app.buttons["Remove"].tap()
        app.alerts.buttons["Cancel"].tap()
        XCTAssertTrue(app.alerts.count == 0 || app.alerts.firstMatch.waitForNonExistence(timeout: 3))
        let kept = app.staticTexts["record"].label == before
        capture("cards", app, app.staticTexts["document-name"], ["cancelPreserved": kept])
        app.buttons["Change sample length"].tap()
        attach("long.png", app.screenshot().pngRepresentation, "public.png")
        let report: [String: Any] = ["identity": identity, "views": views,
                                     "captured": ISO8601DateFormatter().string(from: Date())]
        attach("run.json", try JSONSerialization.data(withJSONObject: report), "public.json")
        XCTAssertEqual(invalid, 0)
        XCTAssertTrue(retained)
        XCTAssertEqual(saved, 1)
        XCTAssertEqual(ids, (1...9).map { String(format: "doc-%02d", $0) })
        XCTAssertTrue(kept)
    }

    @MainActor
    private func enterTitle(_ app: XCUIApplication) {
        app.textFields["title"].tap()
        app.textFields["title"].typeText("Repair shelf")
        dismissEntry(app)
    }

    @MainActor
    func testQueueAndRecovery() throws {
        var app = launch(["offline"])
        enterValid(app)
        app.buttons["save"].tap()
        XCTAssertEqual(app.staticTexts["status"].label, "Queued offline")
        XCTAssertEqual(try integer(app, "records"), 0)
        app.terminate()
        app = launch(reset: false)
        XCTAssertEqual(app.staticTexts["status"].label, "Queued offline")
        XCTAssertTrue(app.staticTexts["pending"].label.contains("Repair shelf"))
        if !app.buttons["reconnect"].isHittable { app.swipeUp() }
        app.buttons["reconnect"].tap()
        XCTAssertEqual(try integer(app, "records"), 1)
        XCTAssertEqual(app.staticTexts["status"].label, "Synchronized with fixture")
        app.terminate()
        app = launch(reset: false)
        XCTAssertEqual(try integer(app, "records"), 1)
        XCTAssertFalse(app.buttons["reconnect"].exists)
    }

    @MainActor
    func testRefusals() throws {
        for mode in ["Denied", "Rejected", "Interrupted", "Uncertain"] {
            let app = launch([mode])
            enterValid(app)
            app.buttons["save"].tap()
            XCTAssertTrue(app.staticTexts["status"].label.hasPrefix(mode))
            XCTAssertEqual(try integer(app, "records"), 0)
            XCTAssertEqual(app.textFields["title"].value as? String, "Repair shelf")
            app.terminate()
        }
    }

    @MainActor
    func testCountsAndBack() {
        for n in [0, 1, 5, 6, 9] {
            let app = launch(["rows=\(n)"])
            if !app.buttons["documents"].isHittable { app.swipeUp() }
            app.buttons["documents"].tap()
            let total = app.staticTexts["total"]
            XCTAssertTrue(total.label.hasPrefix("\(n) records"))
            app.buttons["Refresh"].tap()
            XCTAssertTrue(total.label.hasSuffix("Refresh 1"))
            if n == 9 {
                app.buttons["Sort by name"].tap()
                let search = app.textFields["search"]
                search.tap()
                search.typeText("Inspection")
                XCTAssertTrue(total.label.hasPrefix("2 records"))
                app.buttons["doc-01"].tap()
                app.navigationBars.buttons.element(boundBy: 0).tap()
                XCTAssertTrue(app.buttons["doc-07"].exists)
                search.tap()
                search.typeText(" none")
                XCTAssertTrue(app.staticTexts["No results"].exists)
            }
            app.terminate()
        }
    }
}
