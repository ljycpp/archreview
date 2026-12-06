package equipment;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Shelf locations and inspection points. */
public final class StorageLocations {
    private static final String DIRECTORY = """
        SHL-001|Tripod kit: look near the blue counter at Cedar Studio; use the item identifier on the front tag.
        SHL-002|Projector cart: look near the setup bench at Union Hall; use the item identifier on the front tag.
        SHL-003|Meter set: look near the sign-in table at Design Lab; use the item identifier on the front tag.
        SHL-004|Folding stand: look near the blue counter at Cedar Studio; use the item identifier on the front tag.
        SHL-005|Audio recorder: look near the setup bench at Union Hall; use the item identifier on the front tag.
        SHL-006|Cable case: look near the sign-in table at Design Lab; use the item identifier on the front tag.
        SHL-007|Drawing board: look near the blue counter at Cedar Studio; use the item identifier on the front tag.
        SHL-008|Portable timer: look near the setup bench at Union Hall; use the item identifier on the front tag.
        SHL-009|Training mat: look near the sign-in table at Design Lab; use the item identifier on the front tag.
        SHL-010|Lighting stand: look near the blue counter at Cedar Studio; use the item identifier on the front tag.
        SHL-011|Scoreboard kit: look near the setup bench at Union Hall; use the item identifier on the front tag.
        SHL-012|Presentation remote: look near the sign-in table at Design Lab; use the item identifier on the front tag.
        SHL-013|Measuring wheel: look near the blue counter at Cedar Studio; use the item identifier on the front tag.
        SHL-014|Tool roll: look near the setup bench at Union Hall; use the item identifier on the front tag.
        SHL-015|Tripod kit: look near the side reception at Design Lab; use the item identifier on the front tag.
        SHL-016|Projector cart: look near the equipment cage at Cedar Studio; use the item identifier on the front tag.
        SHL-017|Meter set: look near the store room at Union Hall; use the item identifier on the front tag.
        SHL-018|Folding stand: look near the side reception at Design Lab; use the item identifier on the front tag.
        SHL-019|Audio recorder: look near the equipment cage at Cedar Studio; use the item identifier on the front tag.
        SHL-020|Cable case: look near the store room at Union Hall; use the item identifier on the front tag.
        SHL-021|Drawing board: look near the side reception at Design Lab; use the item identifier on the front tag.
        SHL-022|Portable timer: look near the equipment cage at Cedar Studio; use the item identifier on the front tag.
        SHL-023|Training mat: look near the store room at Union Hall; use the item identifier on the front tag.
        SHL-024|Lighting stand: look near the side reception at Design Lab; use the item identifier on the front tag.
        SHL-025|Scoreboard kit: look near the equipment cage at Cedar Studio; use the item identifier on the front tag.
        SHL-026|Presentation remote: look near the store room at Union Hall; use the item identifier on the front tag.
        SHL-027|Measuring wheel: look near the side reception at Design Lab; use the item identifier on the front tag.
        SHL-028|Tool roll: look near the equipment cage at Cedar Studio; use the item identifier on the front tag.
        SHL-029|Tripod kit: look near the front office at Union Hall; use the item identifier on the front tag.
        SHL-030|Projector cart: look near the pickup locker at Design Lab; use the item identifier on the front tag.
        SHL-031|Meter set: look near the returns trolley at Cedar Studio; use the item identifier on the front tag.
        SHL-032|Folding stand: look near the front office at Union Hall; use the item identifier on the front tag.
        SHL-033|Audio recorder: look near the pickup locker at Design Lab; use the item identifier on the front tag.
        SHL-034|Cable case: look near the returns trolley at Cedar Studio; use the item identifier on the front tag.
        SHL-035|Drawing board: look near the front office at Union Hall; use the item identifier on the front tag.
        SHL-036|Portable timer: look near the pickup locker at Design Lab; use the item identifier on the front tag.
        SHL-037|Training mat: look near the returns trolley at Cedar Studio; use the item identifier on the front tag.
        SHL-038|Lighting stand: look near the front office at Union Hall; use the item identifier on the front tag.
        SHL-039|Scoreboard kit: look near the pickup locker at Design Lab; use the item identifier on the front tag.
        SHL-040|Presentation remote: look near the returns trolley at Cedar Studio; use the item identifier on the front tag.
        SHL-041|Measuring wheel: look near the front office at Union Hall; use the item identifier on the front tag.
        SHL-042|Tool roll: look near the pickup locker at Design Lab; use the item identifier on the front tag.
        SHL-043|Tripod kit: look near the sign-in table at Cedar Studio; use the item identifier on the front tag.
        SHL-044|Projector cart: look near the blue counter at Arts Loft; use the item identifier on the front tag.
        SHL-045|Meter set: look near the setup bench at Design Lab; use the item identifier on the front tag.
        SHL-046|Folding stand: look near the sign-in table at Cedar Studio; use the item identifier on the front tag.
        SHL-047|Audio recorder: look near the blue counter at Arts Loft; use the item identifier on the front tag.
        SHL-048|Cable case: look near the setup bench at Design Lab; use the item identifier on the front tag.
        SHL-049|Drawing board: look near the sign-in table at Cedar Studio; use the item identifier on the front tag.
        SHL-050|Portable timer: look near the blue counter at Arts Loft; use the item identifier on the front tag.
        SHL-051|Training mat: look near the setup bench at Design Lab; use the item identifier on the front tag.
        SHL-052|Lighting stand: look near the sign-in table at Cedar Studio; use the item identifier on the front tag.
        SHL-053|Scoreboard kit: look near the blue counter at Arts Loft; use the item identifier on the front tag.
        SHL-054|Presentation remote: look near the setup bench at Design Lab; use the item identifier on the front tag.
        SHL-055|Measuring wheel: look near the sign-in table at Cedar Studio; use the item identifier on the front tag.
        SHL-056|Tool roll: look near the blue counter at Arts Loft; use the item identifier on the front tag.
        SHL-057|Tripod kit: look near the store room at Design Lab; use the item identifier on the front tag.
        SHL-058|Projector cart: look near the side reception at Cedar Studio; use the item identifier on the front tag.
        SHL-059|Meter set: look near the equipment cage at Arts Loft; use the item identifier on the front tag.
        SHL-060|Folding stand: look near the store room at Design Lab; use the item identifier on the front tag.
        SHL-061|Audio recorder: look near the side reception at Cedar Studio; use the item identifier on the front tag.
        SHL-062|Cable case: look near the equipment cage at Arts Loft; use the item identifier on the front tag.
        SHL-063|Drawing board: look near the store room at Design Lab; use the item identifier on the front tag.
        SHL-064|Portable timer: look near the side reception at Cedar Studio; use the item identifier on the front tag.
        SHL-065|Training mat: look near the equipment cage at Arts Loft; use the item identifier on the front tag.
        SHL-066|Lighting stand: look near the store room at Design Lab; use the item identifier on the front tag.
        """;
    private static final Map<String, String> BY_CODE = load();

    private StorageLocations() {
    }

    public static Optional<String> locateEquipmentShelf(String code) {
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
