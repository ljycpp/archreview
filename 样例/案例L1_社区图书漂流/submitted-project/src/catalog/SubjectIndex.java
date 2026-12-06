package catalog;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Subject headings for browsing displays. */
public final class SubjectIndex {
    private static final String DIRECTORY = """
        SUB-001|Local History; see the entry wall; recommended orientation for walk-in readers.
        SUB-002|Nature Notes; see the courtyard alcove; recommended orientation for after-school readers.
        SUB-003|Young Readers; see the window shelf; recommended orientation for registered volunteers.
        SUB-004|Maker Corner; see the entry wall; recommended orientation for walk-in readers.
        SUB-005|Family Reading; see the courtyard alcove; recommended orientation for after-school readers.
        SUB-006|City Guides; see the window shelf; recommended orientation for registered volunteers.
        SUB-007|Short Fiction; see the entry wall; recommended orientation for walk-in readers.
        SUB-008|Memoir; see the courtyard alcove; recommended orientation for after-school readers.
        SUB-009|Field Reference; see the window shelf; recommended orientation for registered volunteers.
        SUB-010|Poetry Circle; see the entry wall; recommended orientation for walk-in readers.
        SUB-011|Local History; see the corner cabinet; recommended orientation for after-school readers.
        SUB-012|Nature Notes; see the reading island; recommended orientation for registered volunteers.
        SUB-013|Young Readers; see the north bay; recommended orientation for walk-in readers.
        SUB-014|Maker Corner; see the corner cabinet; recommended orientation for after-school readers.
        SUB-015|Family Reading; see the reading island; recommended orientation for registered volunteers.
        SUB-016|City Guides; see the north bay; recommended orientation for walk-in readers.
        SUB-017|Short Fiction; see the corner cabinet; recommended orientation for after-school readers.
        SUB-018|Memoir; see the reading island; recommended orientation for registered volunteers.
        SUB-019|Field Reference; see the north bay; recommended orientation for walk-in readers.
        SUB-020|Poetry Circle; see the corner cabinet; recommended orientation for after-school readers.
        SUB-021|Local History; see the courtyard alcove; recommended orientation for registered volunteers.
        SUB-022|Nature Notes; see the window shelf; recommended orientation for walk-in readers.
        SUB-023|Young Readers; see the entry wall; recommended orientation for reading-circle members.
        SUB-024|Maker Corner; see the courtyard alcove; recommended orientation for registered volunteers.
        SUB-025|Family Reading; see the window shelf; recommended orientation for walk-in readers.
        SUB-026|City Guides; see the entry wall; recommended orientation for reading-circle members.
        SUB-027|Short Fiction; see the courtyard alcove; recommended orientation for registered volunteers.
        SUB-028|Memoir; see the window shelf; recommended orientation for walk-in readers.
        SUB-029|Field Reference; see the entry wall; recommended orientation for reading-circle members.
        SUB-030|Poetry Circle; see the courtyard alcove; recommended orientation for registered volunteers.
        SUB-031|Local History; see the reading island; recommended orientation for walk-in readers.
        SUB-032|Nature Notes; see the north bay; recommended orientation for reading-circle members.
        SUB-033|Young Readers; see the corner cabinet; recommended orientation for registered volunteers.
        SUB-034|Maker Corner; see the reading island; recommended orientation for walk-in readers.
        SUB-035|Family Reading; see the north bay; recommended orientation for reading-circle members.
        SUB-036|City Guides; see the corner cabinet; recommended orientation for registered volunteers.
        SUB-037|Short Fiction; see the reading island; recommended orientation for walk-in readers.
        SUB-038|Memoir; see the north bay; recommended orientation for reading-circle members.
        SUB-039|Field Reference; see the corner cabinet; recommended orientation for registered volunteers.
        SUB-040|Poetry Circle; see the reading island; recommended orientation for walk-in readers.
        SUB-041|Local History; see the window shelf; recommended orientation for reading-circle members.
        SUB-042|Nature Notes; see the entry wall; recommended orientation for new members.
        SUB-043|Young Readers; see the courtyard alcove; recommended orientation for walk-in readers.
        SUB-044|Maker Corner; see the window shelf; recommended orientation for reading-circle members.
        SUB-045|Family Reading; see the entry wall; recommended orientation for new members.
        SUB-046|City Guides; see the courtyard alcove; recommended orientation for walk-in readers.
        SUB-047|Short Fiction; see the window shelf; recommended orientation for reading-circle members.
        SUB-048|Memoir; see the entry wall; recommended orientation for new members.
        SUB-049|Field Reference; see the courtyard alcove; recommended orientation for walk-in readers.
        SUB-050|Poetry Circle; see the window shelf; recommended orientation for reading-circle members.
        SUB-051|Local History; see the north bay; recommended orientation for new members.
        SUB-052|Nature Notes; see the corner cabinet; recommended orientation for walk-in readers.
        SUB-053|Young Readers; see the reading island; recommended orientation for reading-circle members.
        SUB-054|Maker Corner; see the north bay; recommended orientation for new members.
        SUB-055|Family Reading; see the corner cabinet; recommended orientation for walk-in readers.
        SUB-056|City Guides; see the reading island; recommended orientation for reading-circle members.
        SUB-057|Short Fiction; see the north bay; recommended orientation for new members.
        SUB-058|Memoir; see the corner cabinet; recommended orientation for walk-in readers.
        SUB-059|Field Reference; see the reading island; recommended orientation for reading-circle members.
        SUB-060|Poetry Circle; see the north bay; recommended orientation for new members.
        SUB-061|Local History; see the entry wall; recommended orientation for family groups.
        SUB-062|Nature Notes; see the courtyard alcove; recommended orientation for reading-circle members.
        SUB-063|Young Readers; see the window shelf; recommended orientation for new members.
        SUB-064|Maker Corner; see the entry wall; recommended orientation for family groups.
        SUB-065|Family Reading; see the courtyard alcove; recommended orientation for reading-circle members.
        SUB-066|City Guides; see the window shelf; recommended orientation for new members.
        SUB-067|Short Fiction; see the entry wall; recommended orientation for family groups.
        SUB-068|Memoir; see the courtyard alcove; recommended orientation for reading-circle members.
        SUB-069|Field Reference; see the window shelf; recommended orientation for new members.
        SUB-070|Poetry Circle; see the entry wall; recommended orientation for family groups.
        SUB-071|Local History; see the corner cabinet; recommended orientation for reading-circle members.
        SUB-072|Nature Notes; see the reading island; recommended orientation for new members.
        SUB-073|Young Readers; see the north bay; recommended orientation for family groups.
        SUB-074|Maker Corner; see the corner cabinet; recommended orientation for reading-circle members.
        SUB-075|Family Reading; see the reading island; recommended orientation for new members.
        SUB-076|City Guides; see the north bay; recommended orientation for family groups.
        """;
    private static final Map<String, String> BY_CODE = load();

    private SubjectIndex() {
    }

    public static Optional<String> lookupSubject(String code) {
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
