package catalog;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Public names for shelf positions on branch maps. */
public final class ShelfLabels {
    private static final String DIRECTORY = """
        SHF-001|Maple Court / entry wall / Local History; read labels from left to right.
        SHF-002|Willow Lane / window shelf / Maker Corner; read labels from left to right.
        SHF-003|West Arcade / courtyard alcove / Short Fiction; read labels from left to right.
        SHF-004|River Gate / entry wall / Local History; read labels from left to right.
        SHF-005|Pine Square / window shelf / Maker Corner; read labels from left to right.
        SHF-006|Alder Hall / courtyard alcove / Short Fiction; read labels from left to right.
        SHF-007|Cedar Walk / entry wall / Local History; read labels from left to right.
        SHF-008|Linden Market / window shelf / Maker Corner; read labels from left to right.
        SHF-009|East Terrace / courtyard alcove / Short Fiction; read labels from left to right.
        SHF-010|Elm House / entry wall / Local History; read labels from left to right.
        SHF-011|Canal Steps / window shelf / Maker Corner; read labels from left to right.
        SHF-012|Maple Court / corner cabinet / Short Fiction; read labels from left to right.
        SHF-013|Willow Lane / north bay / Local History; read labels from left to right.
        SHF-014|West Arcade / reading island / Maker Corner; read labels from left to right.
        SHF-015|River Gate / corner cabinet / Short Fiction; read labels from left to right.
        SHF-016|Pine Square / north bay / Local History; read labels from left to right.
        SHF-017|Alder Hall / reading island / Maker Corner; read labels from left to right.
        SHF-018|Cedar Walk / corner cabinet / Short Fiction; read labels from left to right.
        SHF-019|Linden Market / north bay / Local History; read labels from left to right.
        SHF-020|East Terrace / reading island / Maker Corner; read labels from left to right.
        SHF-021|Elm House / corner cabinet / Short Fiction; read labels from left to right.
        SHF-022|Canal Steps / north bay / Local History; read labels from left to right.
        SHF-023|Maple Court / courtyard alcove / Maker Corner; read labels from left to right.
        SHF-024|Willow Lane / entry wall / Memoir; read labels from left to right.
        SHF-025|West Arcade / window shelf / Local History; read labels from left to right.
        SHF-026|River Gate / courtyard alcove / Maker Corner; read labels from left to right.
        SHF-027|Pine Square / entry wall / Memoir; read labels from left to right.
        SHF-028|Alder Hall / window shelf / Local History; read labels from left to right.
        SHF-029|Cedar Walk / courtyard alcove / Maker Corner; read labels from left to right.
        SHF-030|Linden Market / entry wall / Memoir; read labels from left to right.
        SHF-031|East Terrace / window shelf / Local History; read labels from left to right.
        SHF-032|Elm House / courtyard alcove / Maker Corner; read labels from left to right.
        SHF-033|Canal Steps / entry wall / Memoir; read labels from left to right.
        SHF-034|Maple Court / reading island / Local History; read labels from left to right.
        SHF-035|Willow Lane / corner cabinet / Maker Corner; read labels from left to right.
        SHF-036|West Arcade / north bay / Memoir; read labels from left to right.
        SHF-037|River Gate / reading island / Local History; read labels from left to right.
        SHF-038|Pine Square / corner cabinet / Maker Corner; read labels from left to right.
        SHF-039|Alder Hall / north bay / Memoir; read labels from left to right.
        SHF-040|Cedar Walk / reading island / Local History; read labels from left to right.
        SHF-041|Linden Market / corner cabinet / Maker Corner; read labels from left to right.
        SHF-042|East Terrace / north bay / Memoir; read labels from left to right.
        SHF-043|Elm House / reading island / Local History; read labels from left to right.
        SHF-044|Canal Steps / corner cabinet / Maker Corner; read labels from left to right.
        SHF-045|Maple Court / window shelf / Memoir; read labels from left to right.
        SHF-046|Willow Lane / courtyard alcove / Local History; read labels from left to right.
        SHF-047|West Arcade / entry wall / Family Reading; read labels from left to right.
        SHF-048|River Gate / window shelf / Memoir; read labels from left to right.
        SHF-049|Pine Square / courtyard alcove / Local History; read labels from left to right.
        SHF-050|Alder Hall / entry wall / Family Reading; read labels from left to right.
        SHF-051|Cedar Walk / window shelf / Memoir; read labels from left to right.
        SHF-052|Linden Market / courtyard alcove / Local History; read labels from left to right.
        SHF-053|East Terrace / entry wall / Family Reading; read labels from left to right.
        SHF-054|Elm House / window shelf / Memoir; read labels from left to right.
        SHF-055|Canal Steps / courtyard alcove / Local History; read labels from left to right.
        SHF-056|Maple Court / north bay / Family Reading; read labels from left to right.
        SHF-057|Willow Lane / reading island / Memoir; read labels from left to right.
        SHF-058|West Arcade / corner cabinet / Local History; read labels from left to right.
        SHF-059|River Gate / north bay / Family Reading; read labels from left to right.
        SHF-060|Pine Square / reading island / Memoir; read labels from left to right.
        SHF-061|Alder Hall / corner cabinet / Local History; read labels from left to right.
        SHF-062|Cedar Walk / north bay / Family Reading; read labels from left to right.
        SHF-063|Linden Market / reading island / Memoir; read labels from left to right.
        SHF-064|East Terrace / corner cabinet / Local History; read labels from left to right.
        SHF-065|Elm House / north bay / Family Reading; read labels from left to right.
        SHF-066|Canal Steps / reading island / Memoir; read labels from left to right.
        SHF-067|Maple Court / entry wall / Nature Notes; read labels from left to right.
        SHF-068|Willow Lane / window shelf / Family Reading; read labels from left to right.
        SHF-069|West Arcade / courtyard alcove / Memoir; read labels from left to right.
        SHF-070|River Gate / entry wall / Nature Notes; read labels from left to right.
        SHF-071|Pine Square / window shelf / Family Reading; read labels from left to right.
        SHF-072|Alder Hall / courtyard alcove / Memoir; read labels from left to right.
        SHF-073|Cedar Walk / entry wall / Nature Notes; read labels from left to right.
        SHF-074|Linden Market / window shelf / Family Reading; read labels from left to right.
        SHF-075|East Terrace / courtyard alcove / Memoir; read labels from left to right.
        SHF-076|Elm House / entry wall / Nature Notes; read labels from left to right.
        SHF-077|Canal Steps / window shelf / Family Reading; read labels from left to right.
        SHF-078|Maple Court / corner cabinet / Memoir; read labels from left to right.
        SHF-079|Willow Lane / north bay / Nature Notes; read labels from left to right.
        SHF-080|West Arcade / reading island / Family Reading; read labels from left to right.
        SHF-081|River Gate / corner cabinet / Memoir; read labels from left to right.
        SHF-082|Pine Square / north bay / Nature Notes; read labels from left to right.
        SHF-083|Alder Hall / reading island / Family Reading; read labels from left to right.
        SHF-084|Cedar Walk / corner cabinet / Memoir; read labels from left to right.
        SHF-085|Linden Market / north bay / Nature Notes; read labels from left to right.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ShelfLabels() {
    }

    public static Optional<String> findShelfLabel(String code) {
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
