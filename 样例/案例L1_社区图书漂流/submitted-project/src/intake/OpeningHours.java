package intake;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Staffed service hours for recurring branch sessions. */
public final class OpeningHours {
    private static final String DIRECTORY = """
        HRS-001|Maple Court, Monday, 09:00–12:00; new requests close ten minutes before the desk closes.
        HRS-002|Linden Market, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-003|River Gate, Wednesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-004|Canal Steps, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-005|Cedar Walk, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-006|West Arcade, Wednesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-007|Elm House, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-008|Alder Hall, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-009|Willow Lane, Wednesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-010|East Terrace, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-011|Pine Square, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-012|Maple Court, Wednesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-013|Linden Market, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-014|River Gate, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-015|Canal Steps, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-016|Cedar Walk, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-017|West Arcade, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-018|Elm House, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-019|Alder Hall, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-020|Willow Lane, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-021|East Terrace, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-022|Pine Square, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-023|Maple Court, Friday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-024|Linden Market, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-025|River Gate, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-026|Canal Steps, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-027|Cedar Walk, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-028|West Arcade, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-029|Elm House, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-030|Alder Hall, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-031|Willow Lane, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-032|East Terrace, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-033|Pine Square, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-034|Maple Court, Sunday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-035|Linden Market, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-036|River Gate, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-037|Canal Steps, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-038|Cedar Walk, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-039|West Arcade, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-040|Elm House, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-041|Alder Hall, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-042|Willow Lane, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-043|East Terrace, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-044|Pine Square, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-045|Maple Court, Tuesday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-046|Linden Market, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-047|River Gate, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-048|Canal Steps, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-049|Cedar Walk, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-050|West Arcade, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-051|Elm House, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-052|Alder Hall, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-053|Willow Lane, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-054|East Terrace, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-055|Pine Square, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-056|Maple Court, Thursday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-057|Linden Market, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-058|River Gate, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-059|Canal Steps, Wednesday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-060|Cedar Walk, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-061|West Arcade, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-062|Elm House, Wednesday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-063|Alder Hall, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-064|Willow Lane, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-065|East Terrace, Wednesday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-066|Pine Square, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-067|Maple Court, Saturday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-068|Linden Market, Wednesday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-069|River Gate, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        HRS-070|Canal Steps, Friday, 16:30–19:00; new requests close ten minutes before the desk closes.
        HRS-071|Cedar Walk, Wednesday, 10:00–13:30; new requests close ten minutes before the desk closes.
        HRS-072|West Arcade, Monday, 13:00–17:00; new requests close ten minutes before the desk closes.
        """;
    private static final Map<String, String> BY_CODE = load();

    private OpeningHours() {
    }

    public static Optional<String> lookupOpeningHours(String code) {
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
