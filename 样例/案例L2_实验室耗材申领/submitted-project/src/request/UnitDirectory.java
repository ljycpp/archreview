package request;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Unit descriptions for reading requisition forms. */
public final class UnitDirectory {
    private static final String DIRECTORY = """
        UNT-001|Filter discs / issue by box / confirm packaging size at North Bench before entering the quantity.
        UNT-002|Label rolls / issue by box / confirm packaging size at Shared Stores before entering the quantity.
        UNT-003|Foam inserts / issue by box / confirm packaging size at West Workshop before entering the quantity.
        UNT-004|Cotton swabs / issue by box / confirm packaging size at North Bench before entering the quantity.
        UNT-005|Weigh boats / issue by box / confirm packaging size at Shared Stores before entering the quantity.
        UNT-006|Sample trays / issue by box / confirm packaging size at West Workshop before entering the quantity.
        UNT-007|Wipe packs / issue by box / confirm packaging size at North Bench before entering the quantity.
        UNT-008|Lens paper / issue by box / confirm packaging size at Shared Stores before entering the quantity.
        UNT-009|Transfer bags / issue by box / confirm packaging size at West Workshop before entering the quantity.
        UNT-010|Storage jars / issue by box / confirm packaging size at North Bench before entering the quantity.
        UNT-011|Slide sleeves / issue by box / confirm packaging size at Shared Stores before entering the quantity.
        UNT-012|Marker sets / issue by box / confirm packaging size at West Workshop before entering the quantity.
        UNT-013|Filter discs / issue by roll / confirm packaging size at North Bench before entering the quantity.
        UNT-014|Label rolls / issue by roll / confirm packaging size at Shared Stores before entering the quantity.
        UNT-015|Foam inserts / issue by roll / confirm packaging size at West Workshop before entering the quantity.
        UNT-016|Cotton swabs / issue by roll / confirm packaging size at North Bench before entering the quantity.
        UNT-017|Weigh boats / issue by roll / confirm packaging size at Shared Stores before entering the quantity.
        UNT-018|Sample trays / issue by roll / confirm packaging size at West Workshop before entering the quantity.
        UNT-019|Wipe packs / issue by roll / confirm packaging size at North Bench before entering the quantity.
        UNT-020|Lens paper / issue by roll / confirm packaging size at Shared Stores before entering the quantity.
        UNT-021|Transfer bags / issue by roll / confirm packaging size at West Workshop before entering the quantity.
        UNT-022|Storage jars / issue by roll / confirm packaging size at North Bench before entering the quantity.
        UNT-023|Slide sleeves / issue by roll / confirm packaging size at Shared Stores before entering the quantity.
        UNT-024|Marker sets / issue by roll / confirm packaging size at West Workshop before entering the quantity.
        UNT-025|Filter discs / issue by pack / confirm packaging size at North Bench before entering the quantity.
        UNT-026|Label rolls / issue by pack / confirm packaging size at Shared Stores before entering the quantity.
        UNT-027|Foam inserts / issue by pack / confirm packaging size at West Workshop before entering the quantity.
        UNT-028|Cotton swabs / issue by pack / confirm packaging size at North Bench before entering the quantity.
        UNT-029|Weigh boats / issue by pack / confirm packaging size at Shared Stores before entering the quantity.
        UNT-030|Sample trays / issue by pack / confirm packaging size at West Workshop before entering the quantity.
        UNT-031|Wipe packs / issue by pack / confirm packaging size at North Bench before entering the quantity.
        UNT-032|Lens paper / issue by pack / confirm packaging size at Shared Stores before entering the quantity.
        UNT-033|Transfer bags / issue by pack / confirm packaging size at West Workshop before entering the quantity.
        UNT-034|Storage jars / issue by pack / confirm packaging size at North Bench before entering the quantity.
        UNT-035|Slide sleeves / issue by pack / confirm packaging size at Shared Stores before entering the quantity.
        UNT-036|Marker sets / issue by pack / confirm packaging size at West Workshop before entering the quantity.
        UNT-037|Filter discs / issue by tray / confirm packaging size at North Bench before entering the quantity.
        UNT-038|Label rolls / issue by tray / confirm packaging size at Shared Stores before entering the quantity.
        UNT-039|Foam inserts / issue by tray / confirm packaging size at West Workshop before entering the quantity.
        UNT-040|Cotton swabs / issue by tray / confirm packaging size at North Bench before entering the quantity.
        UNT-041|Weigh boats / issue by tray / confirm packaging size at Shared Stores before entering the quantity.
        UNT-042|Sample trays / issue by tray / confirm packaging size at West Workshop before entering the quantity.
        UNT-043|Wipe packs / issue by tray / confirm packaging size at North Bench before entering the quantity.
        UNT-044|Lens paper / issue by tray / confirm packaging size at Shared Stores before entering the quantity.
        UNT-045|Transfer bags / issue by tray / confirm packaging size at West Workshop before entering the quantity.
        UNT-046|Storage jars / issue by tray / confirm packaging size at North Bench before entering the quantity.
        UNT-047|Slide sleeves / issue by tray / confirm packaging size at Shared Stores before entering the quantity.
        UNT-048|Marker sets / issue by tray / confirm packaging size at West Workshop before entering the quantity.
        UNT-049|Filter discs / issue by sleeve / confirm packaging size at North Bench before entering the quantity.
        UNT-050|Label rolls / issue by sleeve / confirm packaging size at Shared Stores before entering the quantity.
        UNT-051|Foam inserts / issue by sleeve / confirm packaging size at West Workshop before entering the quantity.
        UNT-052|Cotton swabs / issue by sleeve / confirm packaging size at North Bench before entering the quantity.
        UNT-053|Weigh boats / issue by sleeve / confirm packaging size at Shared Stores before entering the quantity.
        UNT-054|Sample trays / issue by sleeve / confirm packaging size at West Workshop before entering the quantity.
        UNT-055|Wipe packs / issue by sleeve / confirm packaging size at North Bench before entering the quantity.
        UNT-056|Lens paper / issue by sleeve / confirm packaging size at Shared Stores before entering the quantity.
        UNT-057|Transfer bags / issue by sleeve / confirm packaging size at West Workshop before entering the quantity.
        UNT-058|Storage jars / issue by sleeve / confirm packaging size at North Bench before entering the quantity.
        UNT-059|Slide sleeves / issue by sleeve / confirm packaging size at Shared Stores before entering the quantity.
        UNT-060|Marker sets / issue by sleeve / confirm packaging size at West Workshop before entering the quantity.
        UNT-061|Filter discs / issue by bundle / confirm packaging size at North Bench before entering the quantity.
        UNT-062|Label rolls / issue by bundle / confirm packaging size at Shared Stores before entering the quantity.
        UNT-063|Foam inserts / issue by bundle / confirm packaging size at West Workshop before entering the quantity.
        UNT-064|Cotton swabs / issue by bundle / confirm packaging size at North Bench before entering the quantity.
        UNT-065|Weigh boats / issue by bundle / confirm packaging size at Shared Stores before entering the quantity.
        UNT-066|Sample trays / issue by bundle / confirm packaging size at West Workshop before entering the quantity.
        """;
    private static final Map<String, String> BY_CODE = load();

    private UnitDirectory() {
    }

    public static Optional<String> lookupIssueUnit(String code) {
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
