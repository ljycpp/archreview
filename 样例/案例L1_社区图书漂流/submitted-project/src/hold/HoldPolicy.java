package hold;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Reference rules for collecting reserved copies. */
public final class HoldPolicy {
    private static final String DIRECTORY = """
        POL-001|Maple Court / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-002|Pine Square / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-003|East Terrace / after-school readers; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-004|Willow Lane / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-005|Alder Hall / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-006|Elm House / after-school readers; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-007|West Arcade / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-008|Cedar Walk / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-009|Canal Steps / after-school readers; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-010|River Gate / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-011|Linden Market / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-012|Maple Court / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-013|Pine Square / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-014|East Terrace / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-015|Willow Lane / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-016|Alder Hall / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-017|Elm House / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-018|West Arcade / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-019|Cedar Walk / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-020|Canal Steps / registered volunteers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-021|River Gate / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-022|Linden Market / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-023|Maple Court / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-024|Pine Square / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-025|East Terrace / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-026|Willow Lane / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-027|Alder Hall / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-028|Elm House / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-029|West Arcade / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-030|Cedar Walk / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-031|Canal Steps / walk-in readers; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-032|River Gate / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-033|Linden Market / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-034|Maple Court / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-035|Pine Square / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-036|East Terrace / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-037|Willow Lane / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-038|Alder Hall / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-039|Elm House / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-040|West Arcade / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-041|Cedar Walk / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-042|Canal Steps / reading-circle members; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-043|River Gate / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-044|Linden Market / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-045|Maple Court / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-046|Pine Square / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-047|East Terrace / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-048|Willow Lane / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-049|Alder Hall / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-050|Elm House / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-051|West Arcade / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-052|Cedar Walk / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-053|Canal Steps / new members; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-054|River Gate / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-055|Linden Market / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-056|Maple Court / returning borrowers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-057|Pine Square / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-058|East Terrace / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-059|Willow Lane / returning borrowers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-060|Alder Hall / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-061|Elm House / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        POL-062|West Arcade / returning borrowers; reserved copies may be collected during 10:00–13:30 with a reader card.
        POL-063|Cedar Walk / weekend visitors; reserved copies may be collected during 13:00–17:00 with a reader card.
        POL-064|Canal Steps / family groups; reserved copies may be collected during 09:00–12:00 with a reader card.
        """;
    private static final Map<String, String> BY_CODE = load();

    private HoldPolicy() {
    }

    public static Optional<String> lookupHoldPolicy(String code) {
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
