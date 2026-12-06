package notice;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Display and handoff locations for printed notices. */
public final class DeliveryChannel {
    private static final String DIRECTORY = """
        DLV-001|desk card at Maple Court; the distribution copy is kept next to the entry wall.
        DLV-002|branch board at Maple Court; the distribution copy is kept next to the window shelf.
        DLV-003|pickup slip at Willow Lane; the distribution copy is kept next to the courtyard alcove.
        DLV-004|volunteer folder at Willow Lane; the distribution copy is kept next to the entry wall.
        DLV-005|return receipt at West Arcade; the distribution copy is kept next to the window shelf.
        DLV-006|desk card at River Gate; the distribution copy is kept next to the courtyard alcove.
        DLV-007|branch board at River Gate; the distribution copy is kept next to the entry wall.
        DLV-008|pickup slip at Pine Square; the distribution copy is kept next to the window shelf.
        DLV-009|volunteer folder at Pine Square; the distribution copy is kept next to the courtyard alcove.
        DLV-010|return receipt at Alder Hall; the distribution copy is kept next to the entry wall.
        DLV-011|desk card at Cedar Walk; the distribution copy is kept next to the window shelf.
        DLV-012|branch board at Cedar Walk; the distribution copy is kept next to the courtyard alcove.
        DLV-013|pickup slip at Linden Market; the distribution copy is kept next to the entry wall.
        DLV-014|volunteer folder at Linden Market; the distribution copy is kept next to the window shelf.
        DLV-015|return receipt at East Terrace; the distribution copy is kept next to the courtyard alcove.
        DLV-016|desk card at Elm House; the distribution copy is kept next to the entry wall.
        DLV-017|branch board at Elm House; the distribution copy is kept next to the window shelf.
        DLV-018|pickup slip at Canal Steps; the distribution copy is kept next to the courtyard alcove.
        DLV-019|volunteer folder at Canal Steps; the distribution copy is kept next to the entry wall.
        DLV-020|return receipt at Maple Court; the distribution copy is kept next to the reading island.
        DLV-021|desk card at Willow Lane; the distribution copy is kept next to the corner cabinet.
        DLV-022|branch board at Willow Lane; the distribution copy is kept next to the north bay.
        DLV-023|pickup slip at West Arcade; the distribution copy is kept next to the reading island.
        DLV-024|volunteer folder at West Arcade; the distribution copy is kept next to the corner cabinet.
        DLV-025|return receipt at River Gate; the distribution copy is kept next to the north bay.
        DLV-026|desk card at Pine Square; the distribution copy is kept next to the reading island.
        DLV-027|branch board at Pine Square; the distribution copy is kept next to the corner cabinet.
        DLV-028|pickup slip at Alder Hall; the distribution copy is kept next to the north bay.
        DLV-029|volunteer folder at Alder Hall; the distribution copy is kept next to the reading island.
        DLV-030|return receipt at Cedar Walk; the distribution copy is kept next to the corner cabinet.
        DLV-031|desk card at Linden Market; the distribution copy is kept next to the north bay.
        DLV-032|branch board at Linden Market; the distribution copy is kept next to the reading island.
        DLV-033|pickup slip at East Terrace; the distribution copy is kept next to the corner cabinet.
        DLV-034|volunteer folder at East Terrace; the distribution copy is kept next to the north bay.
        DLV-035|return receipt at Elm House; the distribution copy is kept next to the reading island.
        DLV-036|desk card at Canal Steps; the distribution copy is kept next to the corner cabinet.
        DLV-037|branch board at Canal Steps; the distribution copy is kept next to the north bay.
        DLV-038|pickup slip at Maple Court; the distribution copy is kept next to the courtyard alcove.
        DLV-039|volunteer folder at Maple Court; the distribution copy is kept next to the entry wall.
        DLV-040|return receipt at Willow Lane; the distribution copy is kept next to the window shelf.
        DLV-041|desk card at West Arcade; the distribution copy is kept next to the courtyard alcove.
        DLV-042|branch board at West Arcade; the distribution copy is kept next to the entry wall.
        DLV-043|pickup slip at River Gate; the distribution copy is kept next to the window shelf.
        DLV-044|volunteer folder at River Gate; the distribution copy is kept next to the courtyard alcove.
        DLV-045|return receipt at Pine Square; the distribution copy is kept next to the entry wall.
        DLV-046|desk card at Alder Hall; the distribution copy is kept next to the window shelf.
        DLV-047|branch board at Alder Hall; the distribution copy is kept next to the courtyard alcove.
        DLV-048|pickup slip at Cedar Walk; the distribution copy is kept next to the entry wall.
        DLV-049|volunteer folder at Cedar Walk; the distribution copy is kept next to the window shelf.
        DLV-050|return receipt at Linden Market; the distribution copy is kept next to the courtyard alcove.
        DLV-051|desk card at East Terrace; the distribution copy is kept next to the entry wall.
        DLV-052|branch board at East Terrace; the distribution copy is kept next to the window shelf.
        DLV-053|pickup slip at Elm House; the distribution copy is kept next to the courtyard alcove.
        DLV-054|volunteer folder at Elm House; the distribution copy is kept next to the entry wall.
        DLV-055|return receipt at Canal Steps; the distribution copy is kept next to the window shelf.
        DLV-056|desk card at Maple Court; the distribution copy is kept next to the corner cabinet.
        DLV-057|branch board at Maple Court; the distribution copy is kept next to the north bay.
        DLV-058|pickup slip at Willow Lane; the distribution copy is kept next to the reading island.
        DLV-059|volunteer folder at Willow Lane; the distribution copy is kept next to the corner cabinet.
        DLV-060|return receipt at West Arcade; the distribution copy is kept next to the north bay.
        DLV-061|desk card at River Gate; the distribution copy is kept next to the reading island.
        DLV-062|branch board at River Gate; the distribution copy is kept next to the corner cabinet.
        DLV-063|pickup slip at Pine Square; the distribution copy is kept next to the north bay.
        DLV-064|volunteer folder at Pine Square; the distribution copy is kept next to the reading island.
        DLV-065|return receipt at Alder Hall; the distribution copy is kept next to the corner cabinet.
        DLV-066|desk card at Cedar Walk; the distribution copy is kept next to the north bay.
        DLV-067|branch board at Cedar Walk; the distribution copy is kept next to the reading island.
        DLV-068|pickup slip at Linden Market; the distribution copy is kept next to the corner cabinet.
        DLV-069|volunteer folder at Linden Market; the distribution copy is kept next to the north bay.
        DLV-070|return receipt at East Terrace; the distribution copy is kept next to the reading island.
        DLV-071|desk card at Elm House; the distribution copy is kept next to the corner cabinet.
        DLV-072|branch board at Elm House; the distribution copy is kept next to the north bay.
        DLV-073|pickup slip at Canal Steps; the distribution copy is kept next to the reading island.
        DLV-074|volunteer folder at Canal Steps; the distribution copy is kept next to the corner cabinet.
        DLV-075|return receipt at Maple Court; the distribution copy is kept next to the window shelf.
        """;
    private static final Map<String, String> BY_CODE = load();

    private DeliveryChannel() {
    }

    public static Optional<String> lookupDeliveryMethod(String code) {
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
