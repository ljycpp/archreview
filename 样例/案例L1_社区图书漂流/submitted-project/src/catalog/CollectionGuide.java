package catalog;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Branch collections and circulation guidance. */
public final class CollectionGuide {
    private static final String DIRECTORY = """
        COL-001|Local History at Maple Court; browse during staffed hours; guide for walk-in readers.
        COL-002|Maker Corner at Linden Market; browse during staffed hours; guide for after-school readers.
        COL-003|Short Fiction at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-004|Poetry Circle at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-005|Young Readers at Linden Market; browse during staffed hours; guide for after-school readers.
        COL-006|City Guides at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-007|Field Reference at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-008|Nature Notes at Linden Market; browse during staffed hours; guide for after-school readers.
        COL-009|Family Reading at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-010|Memoir at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-011|Local History at Linden Market; browse during staffed hours; guide for after-school readers.
        COL-012|Maker Corner at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-013|Short Fiction at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-014|Poetry Circle at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-015|Young Readers at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-016|City Guides at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-017|Field Reference at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-018|Nature Notes at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-019|Family Reading at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-020|Memoir at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-021|Local History at River Gate; browse during staffed hours; guide for registered volunteers.
        COL-022|Maker Corner at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-023|Short Fiction at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-024|Poetry Circle at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-025|Young Readers at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-026|City Guides at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-027|Field Reference at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-028|Nature Notes at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-029|Family Reading at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-030|Memoir at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-031|Local History at Canal Steps; browse during staffed hours; guide for returning borrowers.
        COL-032|Maker Corner at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-033|Short Fiction at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-034|Poetry Circle at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-035|Young Readers at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-036|City Guides at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-037|Field Reference at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-038|Nature Notes at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-039|Family Reading at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-040|Memoir at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-041|Local History at Cedar Walk; browse during staffed hours; guide for after-school readers.
        COL-042|Maker Corner at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-043|Short Fiction at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-044|Poetry Circle at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-045|Young Readers at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-046|City Guides at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-047|Field Reference at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-048|Nature Notes at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-049|Family Reading at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-050|Memoir at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-051|Local History at West Arcade; browse during staffed hours; guide for registered volunteers.
        COL-052|Maker Corner at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-053|Short Fiction at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-054|Poetry Circle at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-055|Young Readers at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-056|City Guides at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-057|Field Reference at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-058|Nature Notes at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-059|Family Reading at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-060|Memoir at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-061|Local History at Elm House; browse during staffed hours; guide for returning borrowers.
        COL-062|Maker Corner at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-063|Short Fiction at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-064|Poetry Circle at East Terrace; browse during staffed hours; guide for returning borrowers.
        COL-065|Young Readers at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-066|City Guides at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-067|Field Reference at East Terrace; browse during staffed hours; guide for returning borrowers.
        COL-068|Nature Notes at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-069|Family Reading at Willow Lane; browse during staffed hours; guide for registered volunteers.
        COL-070|Memoir at East Terrace; browse during staffed hours; guide for returning borrowers.
        COL-071|Local History at Alder Hall; browse during staffed hours; guide for after-school readers.
        COL-072|Maker Corner at Willow Lane; browse during staffed hours; guide for registered volunteers.
        """;
    private static final Map<String, String> BY_CODE = load();

    private CollectionGuide() {
    }

    public static Optional<String> describeCollection(String code) {
        return Optional.ofNullable(BY_CODE.get(code));
    }

    private static Map<String, String> load() {
        Map<String, String> entries = new LinkedHashMap<>();
        for (String line : DIRECTORY.lines().toList()) {
            int separator = line.indexOf('|');
            String code = line.substring(0, separator);
            String description = line.substring(separator + 1);
            if (entries.putIfAbsent(code, description) != null) {
                throw new IllegalStateException("Duplicate directory code: " + code);
            }
        }
        return Map.copyOf(entries);
    }
}
