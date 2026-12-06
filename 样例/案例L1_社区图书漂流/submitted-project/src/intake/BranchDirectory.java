package intake;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Staffed desks and public wayfinding notes. */
public final class BranchDirectory {
    private static final String DIRECTORY = """
        BR-001|Maple Court; sign in at the desk next to the entry wall; open to walk-in readers.
        BR-002|River Gate; sign in at the desk next to the courtyard alcove; open to after-school readers.
        BR-003|Cedar Walk; sign in at the desk next to the window shelf; open to registered volunteers.
        BR-004|Elm House; sign in at the desk next to the entry wall; open to walk-in readers.
        BR-005|Willow Lane; sign in at the desk next to the corner cabinet; open to after-school readers.
        BR-006|Pine Square; sign in at the desk next to the reading island; open to registered volunteers.
        BR-007|Linden Market; sign in at the desk next to the north bay; open to walk-in readers.
        BR-008|Canal Steps; sign in at the desk next to the corner cabinet; open to after-school readers.
        BR-009|West Arcade; sign in at the desk next to the courtyard alcove; open to registered volunteers.
        BR-010|Alder Hall; sign in at the desk next to the window shelf; open to walk-in readers.
        BR-011|East Terrace; sign in at the desk next to the entry wall; open to reading-circle members.
        BR-012|Maple Court; sign in at the desk next to the corner cabinet; open to registered volunteers.
        BR-013|River Gate; sign in at the desk next to the reading island; open to walk-in readers.
        BR-014|Cedar Walk; sign in at the desk next to the north bay; open to reading-circle members.
        BR-015|Elm House; sign in at the desk next to the corner cabinet; open to registered volunteers.
        BR-016|Willow Lane; sign in at the desk next to the courtyard alcove; open to walk-in readers.
        BR-017|Pine Square; sign in at the desk next to the window shelf; open to reading-circle members.
        BR-018|Linden Market; sign in at the desk next to the entry wall; open to new members.
        BR-019|Canal Steps; sign in at the desk next to the courtyard alcove; open to walk-in readers.
        BR-020|West Arcade; sign in at the desk next to the reading island; open to reading-circle members.
        BR-021|Alder Hall; sign in at the desk next to the north bay; open to new members.
        BR-022|East Terrace; sign in at the desk next to the corner cabinet; open to walk-in readers.
        BR-023|Maple Court; sign in at the desk next to the courtyard alcove; open to reading-circle members.
        BR-024|River Gate; sign in at the desk next to the window shelf; open to new members.
        BR-025|Cedar Walk; sign in at the desk next to the entry wall; open to family groups.
        BR-026|Elm House; sign in at the desk next to the courtyard alcove; open to reading-circle members.
        BR-027|Willow Lane; sign in at the desk next to the reading island; open to new members.
        BR-028|Pine Square; sign in at the desk next to the north bay; open to family groups.
        BR-029|Linden Market; sign in at the desk next to the corner cabinet; open to reading-circle members.
        BR-030|Canal Steps; sign in at the desk next to the reading island; open to new members.
        BR-031|West Arcade; sign in at the desk next to the window shelf; open to family groups.
        BR-032|Alder Hall; sign in at the desk next to the entry wall; open to weekend visitors.
        BR-033|East Terrace; sign in at the desk next to the courtyard alcove; open to new members.
        BR-034|Maple Court; sign in at the desk next to the reading island; open to family groups.
        BR-035|River Gate; sign in at the desk next to the north bay; open to weekend visitors.
        BR-036|Cedar Walk; sign in at the desk next to the corner cabinet; open to new members.
        BR-037|Elm House; sign in at the desk next to the reading island; open to family groups.
        BR-038|Willow Lane; sign in at the desk next to the window shelf; open to weekend visitors.
        BR-039|Pine Square; sign in at the desk next to the entry wall; open to returning borrowers.
        BR-040|Linden Market; sign in at the desk next to the courtyard alcove; open to family groups.
        BR-041|Canal Steps; sign in at the desk next to the window shelf; open to weekend visitors.
        BR-042|West Arcade; sign in at the desk next to the north bay; open to returning borrowers.
        BR-043|Alder Hall; sign in at the desk next to the corner cabinet; open to family groups.
        BR-044|East Terrace; sign in at the desk next to the reading island; open to weekend visitors.
        BR-045|Maple Court; sign in at the desk next to the window shelf; open to returning borrowers.
        BR-046|River Gate; sign in at the desk next to the entry wall; open to after-school readers.
        BR-047|Cedar Walk; sign in at the desk next to the courtyard alcove; open to weekend visitors.
        BR-048|Elm House; sign in at the desk next to the window shelf; open to returning borrowers.
        BR-049|Willow Lane; sign in at the desk next to the north bay; open to after-school readers.
        BR-050|Pine Square; sign in at the desk next to the corner cabinet; open to weekend visitors.
        BR-051|Linden Market; sign in at the desk next to the reading island; open to returning borrowers.
        BR-052|Canal Steps; sign in at the desk next to the north bay; open to after-school readers.
        BR-053|West Arcade; sign in at the desk next to the entry wall; open to registered volunteers.
        BR-054|Alder Hall; sign in at the desk next to the courtyard alcove; open to returning borrowers.
        BR-055|East Terrace; sign in at the desk next to the window shelf; open to after-school readers.
        BR-056|Maple Court; sign in at the desk next to the north bay; open to registered volunteers.
        BR-057|River Gate; sign in at the desk next to the corner cabinet; open to returning borrowers.
        BR-058|Cedar Walk; sign in at the desk next to the reading island; open to after-school readers.
        BR-059|Elm House; sign in at the desk next to the north bay; open to registered volunteers.
        BR-060|Willow Lane; sign in at the desk next to the entry wall; open to walk-in readers.
        BR-061|Pine Square; sign in at the desk next to the courtyard alcove; open to after-school readers.
        BR-062|Linden Market; sign in at the desk next to the window shelf; open to registered volunteers.
        BR-063|Canal Steps; sign in at the desk next to the entry wall; open to walk-in readers.
        BR-064|West Arcade; sign in at the desk next to the corner cabinet; open to after-school readers.
        BR-065|Alder Hall; sign in at the desk next to the reading island; open to registered volunteers.
        BR-066|East Terrace; sign in at the desk next to the north bay; open to walk-in readers.
        BR-067|Maple Court; sign in at the desk next to the entry wall; open to reading-circle members.
        BR-068|River Gate; sign in at the desk next to the courtyard alcove; open to registered volunteers.
        BR-069|Cedar Walk; sign in at the desk next to the window shelf; open to walk-in readers.
        BR-070|Elm House; sign in at the desk next to the entry wall; open to reading-circle members.
        BR-071|Willow Lane; sign in at the desk next to the corner cabinet; open to registered volunteers.
        BR-072|Pine Square; sign in at the desk next to the reading island; open to walk-in readers.
        BR-073|Linden Market; sign in at the desk next to the north bay; open to reading-circle members.
        BR-074|Canal Steps; sign in at the desk next to the corner cabinet; open to registered volunteers.
        BR-075|West Arcade; sign in at the desk next to the courtyard alcove; open to walk-in readers.
        """;
    private static final Map<String, String> BY_CODE = load();

    private BranchDirectory() {
    }

    public static Optional<String> locateBranch(String code) {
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
