import SwiftUI

// Disposable fixture. UserDefaults is the local queue and an isolated service substitute.
struct ContentView: View {
    private let arguments = ProcessInfo.processInfo.arguments
    @AppStorage("fixture.queue") private var queue = ""
    @AppStorage("fixture.records") private var records = 0
    @State private var title = ""
    @State private var location = ""
    @State private var notes = "Replace the damaged shelf bracket."
    @State private var attempted = false
    @State private var validAttempts = 0
    @State private var failure = ""
    @State private var attachment = ""
    @FocusState private var field: Field?
    private enum Field { case title, location, notes }

    private var missingTitle: Bool {
        title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    private var status: String {
        if !failure.isEmpty { return failure }
        if records > 0 { return "Synchronized with fixture" }
        if !queue.isEmpty { return "Queued offline" }
        return "Draft"
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Text("Title (required)").font(.headline)
                    TextField("Title", text: $title)
                        .textFieldStyle(.roundedBorder).focused($field, equals: .title)
                        .accessibilityLabel("Title (required)")
                        .accessibilityHint(attempted && missingTitle ? "Enter a title." : "")
                        .accessibilityIdentifier("title")
                    if attempted && missingTitle {
                        Text("Enter a title.").foregroundStyle(.red).accessibilityIdentifier("title-error")
                    }
                    if !title.isEmpty {
                        Button("Clear title") { title = "" }
                    }
                    Text("Location (required)").font(.headline)
                    Menu {
                        ForEach(["North workshop", "South workshop"], id: \.self) { name in
                            Button(name) { location = name }
                        }
                    } label: {
                        Label(location.isEmpty ? "Choose location" : location, systemImage: "chevron.down")
                            .frame(minHeight: 44)
                    }
                    .focused($field, equals: .location)
                    .accessibilityHint(attempted && location.isEmpty ? "Choose a location." : "")
                    .accessibilityIdentifier("location")
                    if attempted && location.isEmpty {
                        Text("Choose a location.").foregroundStyle(.red).accessibilityIdentifier("location-error")
                    }
                    Text("Description").font(.headline)
                    TextField("Description", text: $notes, axis: .vertical)
                        .focused($field, equals: .notes).textFieldStyle(.roundedBorder)
                        .accessibilityIdentifier("notes")
                    Text(status).accessibilityIdentifier("status")
                    Text("Records: \(records)").accessibilityIdentifier("records")
                    Text("Valid presses: \(validAttempts)").accessibilityIdentifier("presses")
                    if !queue.isEmpty {
                        Text(queue).accessibilityIdentifier("pending")
                        Button("Reconnect") {
                            if records == 0 { records += 1 }
                            queue = ""
                        }.accessibilityIdentifier("reconnect")
                    }
                    Divider()
                    Button(attachment.isEmpty ? "Attach fictional file" : "Remove fictional file") {
                        attachment = attachment.isEmpty ? "Bracket.pdf" : ""
                    }
                    if !attachment.isEmpty { Text(attachment) }
                    NavigationLink("Documents") { Documents() }.accessibilityIdentifier("documents")
                    if arguments.contains("fixture-test") {
                        Text(wssIdentity).font(.caption2).accessibilityIdentifier("identity")
                    }
                }.padding().frame(maxWidth: .infinity, alignment: .leading)
            }
            .navigationTitle("New request")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    if field != nil {
                        Button("Done") { field = nil }.accessibilityIdentifier("done")
                    }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save", action: save).accessibilityIdentifier("save")
                }
            }
            .onAppear {
                if arguments.contains("fixture-reset") && !initialized {
                    initialized = true
                    queue = ""
                    records = 0
                }
            }
        }
    }

    @State private var initialized = false

    private func save() {
        guard queue.isEmpty && failure.isEmpty else { return }
        attempted = true
        if missingTitle { field = .title; return }
        if location.isEmpty { field = .location; return }
        field = nil
        validAttempts += 1
        guard records == 0 else { return }
        if let fault = ["Denied", "Rejected", "Interrupted", "Uncertain"].first(where: arguments.contains) {
            failure = fault + " — check the request before resubmitting."
            return
        }
        if arguments.contains("offline") {
            queue = [title, location, notes, attachment].joined(separator: "\n")
        } else {
            records += 1
        }
    }
}

private struct Documents: View {
    private let names = [
        "Inspection report", "Repair estimate", "Warranty", "Invoice", "Service notes",
        "Material quote", "Inspection report", "Site plan", "Work order"
    ]
    @State private var query = ""
    @State private var byName = false
    @State private var removed = Set<Int>()
    @State private var workshop = "All"
    @State private var refreshed = 0
    private var rows: [Int] {
        let count = ProcessInfo.processInfo.arguments.compactMap { item -> Int? in
            item.hasPrefix("rows=") ? Int(item.dropFirst(5)) : nil
        }.first ?? 9
        return names.indices.prefix(min(9, max(0, count))).filter {
            !removed.contains($0) && (query.isEmpty || names[$0].localizedCaseInsensitiveContains(query))
                && (workshop == "All" || workshop == location($0))
        }.sorted { a, b in
            byName && names[a] != names[b] ? names[a] < names[b] : a < b
        }
    }

    private func location(_ index: Int) -> String {
        index.isMultiple(of: 2) ? "North workshop" : "South workshop"
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                TextField("Search documents", text: $query).textFieldStyle(.roundedBorder)
                    .accessibilityIdentifier("search")
                HStack {
                    Button(byName ? "Sort by ID" : "Sort by name") { byName.toggle() }
                    Spacer()
                    Button("Refresh") { refreshed += 1 }
                }
                Menu("Location: \(workshop)") {
                    ForEach(["All", "North workshop", "South workshop"], id: \.self) { place in
                        Button(place) { workshop = place }
                    }
                }.accessibilityIdentifier("filter")
                Text("\(rows.count) records · Refresh \(refreshed)").accessibilityIdentifier("total")
                if rows.isEmpty { Text("No results") }
                ForEach(rows, id: \.self) { n in
                    let id = String(format: "doc-%02d", n + 1)
                    NavigationLink {
                        DocumentCard(id: id, title: names[n], location: location(n)) { removed.insert(n) }
                    } label: {
                        HStack {
                            VStack(alignment: .leading) {
                                Text(names[n])
                                Text(location(n)).font(.caption)
                            }
                            Spacer()
                            Text(id).font(.caption)
                            Image(systemName: "chevron.right")
                        }.frame(minHeight: 44)
                    }.accessibilityIdentifier(id)
                }
            }.padding()
        }.navigationTitle("Documents").navigationBarTitleDisplayMode(.inline)
    }
}

private struct DocumentCard: View {
    let id: String
    let title: String
    let location: String
    let remove: () -> Void
    @State private var confirming = false
    @State private var long = false
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text(title).font(.title2).accessibilityIdentifier("document-name")
                Text(id).accessibilityIdentifier("record")
                Text(location)
                let kind = long ? "Inspection certificate" : "PDF"
                ViewThatFits(in: .horizontal) {
                    Text("12 Dec 2026 · \(kind)").fixedSize(horizontal: true, vertical: false)
                    VStack(alignment: .leading) {
                        Text("12 Dec 2026")
                        Text(kind)
                    }
                }
                Button("Remove", role: .destructive) { confirming = true }
                    .alert("Remove document?", isPresented: $confirming) {
                        Button("Cancel", role: .cancel) {}
                        Button("Remove", role: .destructive) { remove(); dismiss() }
                    }
                Button("Change sample length") { long.toggle() }
            }.padding().frame(maxWidth: .infinity, alignment: .leading)
        }.navigationTitle("Document").navigationBarTitleDisplayMode(.inline)
    }
}
