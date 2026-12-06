package hold;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Pickup sessions listed on branch collection calendars. */
public final class PickupWindow {
    private static final String DIRECTORY = """
        WIN-001|Maple Court pickup desk / Monday / 09:00–12:00; carry the exact copy number when collecting.
        WIN-002|Linden Market pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-003|River Gate pickup desk / Wednesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-004|Canal Steps pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-005|Cedar Walk pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-006|West Arcade pickup desk / Wednesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-007|Elm House pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-008|Alder Hall pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-009|Willow Lane pickup desk / Wednesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-010|East Terrace pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-011|Pine Square pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-012|Maple Court pickup desk / Wednesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-013|Linden Market pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-014|River Gate pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-015|Canal Steps pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-016|Cedar Walk pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-017|West Arcade pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-018|Elm House pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-019|Alder Hall pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-020|Willow Lane pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-021|East Terrace pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-022|Pine Square pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-023|Maple Court pickup desk / Friday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-024|Linden Market pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-025|River Gate pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-026|Canal Steps pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-027|Cedar Walk pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-028|West Arcade pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-029|Elm House pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-030|Alder Hall pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-031|Willow Lane pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-032|East Terrace pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-033|Pine Square pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-034|Maple Court pickup desk / Sunday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-035|Linden Market pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-036|River Gate pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-037|Canal Steps pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-038|Cedar Walk pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-039|West Arcade pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-040|Elm House pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-041|Alder Hall pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-042|Willow Lane pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-043|East Terrace pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-044|Pine Square pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-045|Maple Court pickup desk / Tuesday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-046|Linden Market pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-047|River Gate pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-048|Canal Steps pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-049|Cedar Walk pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-050|West Arcade pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-051|Elm House pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-052|Alder Hall pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-053|Willow Lane pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-054|East Terrace pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-055|Pine Square pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-056|Maple Court pickup desk / Thursday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-057|Linden Market pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-058|River Gate pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-059|Canal Steps pickup desk / Wednesday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-060|Cedar Walk pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-061|West Arcade pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-062|Elm House pickup desk / Wednesday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-063|Alder Hall pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-064|Willow Lane pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-065|East Terrace pickup desk / Wednesday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-066|Pine Square pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-067|Maple Court pickup desk / Saturday / 16:30–19:00; carry the exact copy number when collecting.
        WIN-068|Linden Market pickup desk / Wednesday / 10:00–13:30; carry the exact copy number when collecting.
        WIN-069|River Gate pickup desk / Monday / 13:00–17:00; carry the exact copy number when collecting.
        WIN-070|Canal Steps pickup desk / Friday / 16:30–19:00; carry the exact copy number when collecting.
        """;
    private static final Map<String, String> BY_CODE = load();

    private PickupWindow() {
    }

    public static Optional<String> findPickupWindow(String code) {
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
