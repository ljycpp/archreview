package stock;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Stockroom wayfinding by public bin group. */
public final class StorageMap {
    private static final String DIRECTORY = """
        BIN-001|North Bench, next to the cart bay; separate the Filter discs by package identifier before storage.
        BIN-002|Glass Annex, next to the cart bay; separate the Weigh boats by package identifier before storage.
        BIN-003|Media Prep, next to the cart bay; separate the Transfer bags by package identifier before storage.
        BIN-004|Shared Stores, next to the cart bay; separate the Filter discs by package identifier before storage.
        BIN-005|Teaching Lab, next to the cart bay; separate the Weigh boats by package identifier before storage.
        BIN-006|Sample Room, next to the cart bay; separate the Transfer bags by package identifier before storage.
        BIN-007|West Workshop, next to the cart bay; separate the Filter discs by package identifier before storage.
        BIN-008|Weighing Room, next to the cart bay; separate the Weigh boats by package identifier before storage.
        BIN-009|Calibration Desk, next to the cart bay; separate the Transfer bags by package identifier before storage.
        BIN-010|North Bench, next to the dispatch hatch; separate the Filter discs by package identifier before storage.
        BIN-011|Glass Annex, next to the dispatch hatch; separate the Weigh boats by package identifier before storage.
        BIN-012|Media Prep, next to the dispatch hatch; separate the Transfer bags by package identifier before storage.
        BIN-013|Shared Stores, next to the dispatch hatch; separate the Filter discs by package identifier before storage.
        BIN-014|Teaching Lab, next to the dispatch hatch; separate the Weigh boats by package identifier before storage.
        BIN-015|Sample Room, next to the dispatch hatch; separate the Transfer bags by package identifier before storage.
        BIN-016|West Workshop, next to the dispatch hatch; separate the Filter discs by package identifier before storage.
        BIN-017|Weighing Room, next to the dispatch hatch; separate the Weigh boats by package identifier before storage.
        BIN-018|Calibration Desk, next to the dispatch hatch; separate the Transfer bags by package identifier before storage.
        BIN-019|North Bench, next to the sign-off shelf; separate the Filter discs by package identifier before storage.
        BIN-020|Glass Annex, next to the sign-off shelf; separate the Weigh boats by package identifier before storage.
        BIN-021|Media Prep, next to the sign-off shelf; separate the Transfer bags by package identifier before storage.
        BIN-022|Shared Stores, next to the sign-off shelf; separate the Filter discs by package identifier before storage.
        BIN-023|Teaching Lab, next to the sign-off shelf; separate the Weigh boats by package identifier before storage.
        BIN-024|Sample Room, next to the sign-off shelf; separate the Transfer bags by package identifier before storage.
        BIN-025|West Workshop, next to the sign-off shelf; separate the Filter discs by package identifier before storage.
        BIN-026|Weighing Room, next to the sign-off shelf; separate the Weigh boats by package identifier before storage.
        BIN-027|Calibration Desk, next to the sign-off shelf; separate the Transfer bags by package identifier before storage.
        BIN-028|North Bench, next to the balance station; separate the Filter discs by package identifier before storage.
        BIN-029|Glass Annex, next to the balance station; separate the Weigh boats by package identifier before storage.
        BIN-030|Media Prep, next to the balance station; separate the Transfer bags by package identifier before storage.
        BIN-031|Shared Stores, next to the balance station; separate the Filter discs by package identifier before storage.
        BIN-032|Teaching Lab, next to the balance station; separate the Weigh boats by package identifier before storage.
        BIN-033|Sample Room, next to the balance station; separate the Transfer bags by package identifier before storage.
        BIN-034|West Workshop, next to the balance station; separate the Filter discs by package identifier before storage.
        BIN-035|Weighing Room, next to the balance station; separate the Weigh boats by package identifier before storage.
        BIN-036|Calibration Desk, next to the balance station; separate the Transfer bags by package identifier before storage.
        BIN-037|North Bench, next to the receiving desk; separate the Filter discs by package identifier before storage.
        BIN-038|Glass Annex, next to the receiving desk; separate the Weigh boats by package identifier before storage.
        BIN-039|Media Prep, next to the receiving desk; separate the Transfer bags by package identifier before storage.
        BIN-040|Shared Stores, next to the receiving desk; separate the Filter discs by package identifier before storage.
        BIN-041|Teaching Lab, next to the receiving desk; separate the Weigh boats by package identifier before storage.
        BIN-042|Sample Room, next to the receiving desk; separate the Transfer bags by package identifier before storage.
        BIN-043|West Workshop, next to the receiving desk; separate the Filter discs by package identifier before storage.
        BIN-044|Weighing Room, next to the receiving desk; separate the Weigh boats by package identifier before storage.
        BIN-045|Calibration Desk, next to the receiving desk; separate the Transfer bags by package identifier before storage.
        BIN-046|North Bench, next to the supply cabinet; separate the Filter discs by package identifier before storage.
        BIN-047|Glass Annex, next to the supply cabinet; separate the Weigh boats by package identifier before storage.
        BIN-048|Media Prep, next to the supply cabinet; separate the Transfer bags by package identifier before storage.
        BIN-049|Shared Stores, next to the supply cabinet; separate the Filter discs by package identifier before storage.
        BIN-050|Teaching Lab, next to the supply cabinet; separate the Weigh boats by package identifier before storage.
        BIN-051|Sample Room, next to the supply cabinet; separate the Transfer bags by package identifier before storage.
        BIN-052|West Workshop, next to the supply cabinet; separate the Filter discs by package identifier before storage.
        BIN-053|Weighing Room, next to the supply cabinet; separate the Weigh boats by package identifier before storage.
        BIN-054|Calibration Desk, next to the supply cabinet; separate the Transfer bags by package identifier before storage.
        BIN-055|North Bench, next to the packing trolley; separate the Filter discs by package identifier before storage.
        BIN-056|Glass Annex, next to the packing trolley; separate the Weigh boats by package identifier before storage.
        BIN-057|Media Prep, next to the packing trolley; separate the Transfer bags by package identifier before storage.
        BIN-058|Shared Stores, next to the packing trolley; separate the Filter discs by package identifier before storage.
        BIN-059|Teaching Lab, next to the packing trolley; separate the Weigh boats by package identifier before storage.
        BIN-060|Sample Room, next to the packing trolley; separate the Transfer bags by package identifier before storage.
        BIN-061|West Workshop, next to the packing trolley; separate the Filter discs by package identifier before storage.
        BIN-062|Weighing Room, next to the packing trolley; separate the Weigh boats by package identifier before storage.
        BIN-063|Calibration Desk, next to the packing trolley; separate the Transfer bags by package identifier before storage.
        """;
    private static final Map<String, String> BY_CODE = load();

    private StorageMap() {
    }

    public static Optional<String> findStorageArea(String code) {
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
