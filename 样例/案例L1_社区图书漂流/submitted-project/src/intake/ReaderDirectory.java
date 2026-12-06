package intake;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Public orientation groups for community members. */
public final class ReaderDirectory {
    private static final String DIRECTORY = """
        GRP-001|walk-in readers at Maple Court; orientation every Monday, subject to desk opening hours.
        GRP-002|registered volunteers at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-003|after-school readers at Linden Market; orientation every Friday, subject to desk opening hours.
        GRP-004|returning borrowers at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-005|weekend visitors at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-006|family groups at Linden Market; orientation every Friday, subject to desk opening hours.
        GRP-007|new members at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-008|reading-circle members at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-009|walk-in readers at Linden Market; orientation every Friday, subject to desk opening hours.
        GRP-010|registered volunteers at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-011|after-school readers at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-012|returning borrowers at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-013|weekend visitors at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-014|family groups at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-015|new members at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-016|reading-circle members at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-017|walk-in readers at River Gate; orientation every Wednesday, subject to desk opening hours.
        GRP-018|registered volunteers at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-019|after-school readers at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-020|returning borrowers at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-021|weekend visitors at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-022|family groups at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-023|new members at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-024|reading-circle members at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-025|walk-in readers at Canal Steps; orientation every Sunday, subject to desk opening hours.
        GRP-026|registered volunteers at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-027|after-school readers at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-028|returning borrowers at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-029|weekend visitors at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-030|family groups at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-031|new members at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-032|reading-circle members at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-033|walk-in readers at Cedar Walk; orientation every Friday, subject to desk opening hours.
        GRP-034|registered volunteers at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-035|after-school readers at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-036|returning borrowers at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-037|weekend visitors at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-038|family groups at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-039|new members at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-040|reading-circle members at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-041|walk-in readers at West Arcade; orientation every Wednesday, subject to desk opening hours.
        GRP-042|registered volunteers at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-043|after-school readers at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-044|returning borrowers at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-045|weekend visitors at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-046|family groups at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-047|new members at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-048|reading-circle members at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-049|walk-in readers at Elm House; orientation every Sunday, subject to desk opening hours.
        GRP-050|registered volunteers at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-051|after-school readers at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-052|returning borrowers at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-053|weekend visitors at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-054|family groups at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-055|new members at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-056|reading-circle members at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-057|walk-in readers at Alder Hall; orientation every Friday, subject to desk opening hours.
        GRP-058|registered volunteers at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-059|after-school readers at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-060|returning borrowers at Pine Square; orientation every Friday, subject to desk opening hours.
        GRP-061|weekend visitors at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-062|family groups at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-063|new members at Pine Square; orientation every Friday, subject to desk opening hours.
        GRP-064|reading-circle members at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-065|walk-in readers at Willow Lane; orientation every Wednesday, subject to desk opening hours.
        GRP-066|registered volunteers at Pine Square; orientation every Friday, subject to desk opening hours.
        GRP-067|after-school readers at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-068|returning borrowers at Maple Court; orientation every Wednesday, subject to desk opening hours.
        GRP-069|weekend visitors at Pine Square; orientation every Friday, subject to desk opening hours.
        GRP-070|family groups at East Terrace; orientation every Sunday, subject to desk opening hours.
        GRP-071|new members at Maple Court; orientation every Wednesday, subject to desk opening hours.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ReaderDirectory() {
    }

    public static Optional<String> findReaderGroup(String code) {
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
