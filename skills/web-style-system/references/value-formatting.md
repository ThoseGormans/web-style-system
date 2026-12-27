# Dates, times, money and text across pages

Give each field a meaning before choosing its display. An invoice can have an issue date, a time it was sent, an amount owed and an invoice number. Each needs its own rule even when all four use the same body-text style.

<a id="decisions-for-step-1"></a>

## Decisions for Phase 1

For each applicable field family, give the owner a raw synthetic value and its proposed appearance in a table, detail view and other relevant surfaces. Show the value in context at the intended viewport. Record the field meaning, rule ID, preference source and precedence, fallback, display options, shared formatter/component, consumers and any named exception. Link the approved version and decisions to the stylesheet. CSS governs typography and alignment. The value rules govern how the application interprets and formats data.

| Field family | Decision to approve |
| --- | --- |
| Event instant, such as a payment received | Persist each instant in UTC using the project's instant-aware type, epoch with documented units, or canonical UTC text. For a text interchange contract, specify precision and a UTC representation such as `2025-01-01T00:30:00Z`. Display in the effective IANA zone with the approved date order, time precision, hour cycle and zone label. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339) · [IANA time zones](https://www.iana.org/time-zones) |
| Calendar date, such as a birthday or a date-only deadline | Store the calendar date with its date semantics. A January 1 date stays January 1 in every viewer zone. Record whether each deadline is a date or an actual instant. |
| Future local schedule or recurrence | When the promise is “09:00 at this venue,” preserve the local time, named zone and applicable recurrence rule, and store each resolved occurrence instant in UTC as appropriate. Approve how entry handles a nonexistent or twice-occurring clock time. [Time zone ambiguity](https://tc39.es/proposal-temporal/docs/timezone.html) |
| Money | Identify amount units, precision and authoritative currency code from the transaction or documented field contract. Choose grouping, symbol/code, sign, fractional digits, rounding policy and representation of unknown amounts. Approve when ambiguous symbols need a code. Use currency-specific minor units. If cash rounding applies, record the increment and where it applies. [ISO 4217 maintenance agency](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html) |
| Numbers, quantities and text | Specify percent units (fraction versus whole percent), measurement units, decimal precision, negative and missing states. Define label capitalization and the treatment of long values. Preserve business identifiers such as `00042`, exact user-entered names and meaningful case. Approve any truncation and how a user can read the full value. |

Resolve locale, time zone and currency independently. Have the project specify what wins when a saved preference, account setting, browser setting and fallback disagree. A viewer may use German number formatting while viewing a USD invoice in New York time. Currency selection for new records may have a project default. Existing money retains the recorded denomination unless the product explicitly offers conversion. Record any conversion policy, rate source, effective time, rounding and original amount as separate behavior. Keep missing currency unresolved when neither the record nor a documented field contract supplies it.

## Worked review fixture

These synthetic examples illustrate decisions an owner can review. For event times below, use `en-US`, Gregorian calendar, Latin digits, two-digit month/day/hour/minute, numeric year, `h23` hour cycle and `longOffset` zone name. For money use the stated locale, Latin digits, grouping, `currencyDisplay: "code"`, standard sign and the currency's default fractional digits. Amounts in this table are decimal major units. The example pack uses an em dash for unknown amounts. [ECMAScript internationalization API](https://tc39.es/ecma402/)

| Raw fixture | Expected result to inspect |
| --- | --- |
| `2025-01-01T00:30:00Z` | In `America/New_York`, December 31, 2024 at `19:30` (UTC−05:00). In `UTC`, January 1, 2025 at `00:30`. Both represent one stored instant. |
| Date-only `2025-01-01` | The localized date still means January 1, 2025 in both zones. |
| `2025-03-09T06:59:00Z`, then `07:00:00Z` on the same day | New York advances from `01:59` (UTC−05:00) to `03:00` (UTC−04:00). A local scheduling form should apply its approved policy to `02:30` that day. |
| `2025-11-02T05:30:00Z`, then `06:30:00Z` on the same day | Both show `01:30` in New York. Their offsets are UTC−04:00 and UTC−05:00 respectively. Check that chronological sorting preserves the hour between events and that any approved disambiguation is visible. |
| `1234.50 USD` in `en-US`, then `de-DE` | `USD 1,234.50` and `1.234,50 USD`. The currency and amount stay the same. |
| `0 USD`, `-12.50 USD`, unknown amount | `USD 0.00`, `-USD 12.50`, `—` under the example policy. Keep an unreadable/error response distinct from a known zero. |
| `1200 JPY`, `1.234 KWD` in `en-US` | `JPY 1,200` and `KWD 1.234`. For records stored in minor units, verify the service's exact scale before formatting. |

Check the expected year/month/day, hour, offset, sign, currency, grouping, decimal separator and fraction against independent fixture expectations. Where supported, inspect locale-aware format parts. Localized punctuation, spacing, direction marks or zone names can vary across locale data versions. Assert the exact approved literals where the product specifies them. Inspect the rendered text for readability, clipping and alignment in each supported script and direction.

## Evidence during audit, build and Verify

For a read-only comparison use existing authorized profiles or an ephemeral browser locale/zone override. Record what the application actually resolved, including any saved preference that took precedence. Changing a persisted preference or creating a new test record belongs in an isolated build fixture.

Use read-only observation during an audit or page verification. Execute the write and recovery cases below as authorized build tests against isolated local data. During read-only work, cite existing test evidence for the candidate or record the missing check.

1. **Trace one synthetic record.** Compare the same instant, amount and identifier on its applicable list, detail, form preview, report, and print/export surfaces. Name intentional differences in precision, date pattern, code or machine-readable export format. Check that edits to one shared formatter reach its other consumers.
2. **Exercise preferences and boundaries.** Vary locale and time zone separately, including a saved user preference that conflicts with the browser. Change the display preference and reopen the record. Check the approved fallback for a missing or unsupported setting. For “Today,” “Yesterday” and local-day filters, freeze the clock around local midnight and evaluate the start of each local day in its named zone. DST transition days can span 23 or 25 hours.
3. **Check operations on the underlying values.** Sort dates chronologically, amounts numerically within a currency, and identifiers by the project's declared rule. Test numeric ordering across page boundaries. Group totals by currency or use the approved conversion policy before aggregation. Exercise a rounding boundary using the project's exact decimal or minor-unit arithmetic and approved rounding stage. Enter a localized value, save it in a disposable fixture and reopen it. Check that valid input keeps its value and that an ambiguous entry receives the feedback required by the field contract.
4. **Distinguish what was proved.** Capture the sanitized fixture, effective locale/zone/currency sources, frozen clock if applicable, expected and observed values, and evidence for each surface. To verify persistence, inspect the actual persistence mapping and an authorized local write/read-back of a disposable record, or equivalent current integration-test evidence. Confirm the stored instant survives a new read and a second display zone. A browser screenshot supports a display observation. An API response supports a transport observation. Mark persistence Unverified if storage evidence is unavailable.
5. **Carry each outcome forward.** Phase 2 identifies affected surfaces and missing approved rules. Phase 3 runs applicable positive and negative cases with disposable fixtures. Read-only Verify measures the current page and can cite relevant tests bound to its candidate. Record Match, Adjust or Unverified per rule and evidence layer. A storage, migration, conversion or validation defect gets its own engineering finding and repair scope. Keep the tested revision and outstanding coverage through independent checking where required and into the release record.
