package equipment;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Handling notes for equipment on the loan shelf. */
public final class CareGuide {
    private static final String DIRECTORY = """
        CARE-001|Tripod kit: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-002|Cable case: inspect the handle; use the condition card maintained at Union Hall.
        CARE-003|Scoreboard kit: count removable parts; use the condition card maintained at Design Lab.
        CARE-004|Projector cart: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-005|Drawing board: inspect the handle; use the condition card maintained at Union Hall.
        CARE-006|Presentation remote: count removable parts; use the condition card maintained at Design Lab.
        CARE-007|Meter set: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-008|Portable timer: inspect the handle; use the condition card maintained at Union Hall.
        CARE-009|Measuring wheel: count removable parts; use the condition card maintained at Design Lab.
        CARE-010|Folding stand: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-011|Training mat: inspect the handle; use the condition card maintained at Union Hall.
        CARE-012|Tool roll: count removable parts; use the condition card maintained at Design Lab.
        CARE-013|Audio recorder: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-014|Lighting stand: inspect the handle; use the condition card maintained at Union Hall.
        CARE-015|Tripod kit: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-016|Cable case: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-017|Scoreboard kit: inspect the handle; use the condition card maintained at Union Hall.
        CARE-018|Projector cart: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-019|Drawing board: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-020|Presentation remote: inspect the handle; use the condition card maintained at Union Hall.
        CARE-021|Meter set: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-022|Portable timer: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-023|Measuring wheel: inspect the handle; use the condition card maintained at Union Hall.
        CARE-024|Folding stand: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-025|Training mat: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-026|Tool roll: inspect the handle; use the condition card maintained at Union Hall.
        CARE-027|Audio recorder: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-028|Lighting stand: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-029|Tripod kit: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-030|Cable case: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-031|Scoreboard kit: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-032|Projector cart: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-033|Drawing board: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-034|Presentation remote: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-035|Meter set: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-036|Portable timer: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-037|Measuring wheel: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-038|Folding stand: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-039|Training mat: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-040|Tool roll: inspect fasteners; use the condition card maintained at Cedar Studio.
        CARE-041|Audio recorder: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-042|Lighting stand: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-043|Tripod kit: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-044|Cable case: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-045|Scoreboard kit: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-046|Projector cart: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-047|Drawing board: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-048|Presentation remote: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-049|Meter set: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-050|Portable timer: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-051|Measuring wheel: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-052|Folding stand: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-053|Training mat: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-054|Tool roll: confirm the carry case; use the condition card maintained at Design Lab.
        CARE-055|Audio recorder: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-056|Lighting stand: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-057|Tripod kit: check the storage tag; use the condition card maintained at Design Lab.
        CARE-058|Cable case: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-059|Scoreboard kit: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-060|Projector cart: check the storage tag; use the condition card maintained at Design Lab.
        CARE-061|Drawing board: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-062|Presentation remote: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-063|Meter set: check the storage tag; use the condition card maintained at Design Lab.
        CARE-064|Portable timer: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-065|Measuring wheel: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-066|Folding stand: check the storage tag; use the condition card maintained at Design Lab.
        CARE-067|Training mat: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-068|Tool roll: compare the inventory card; use the condition card maintained at Union Hall.
        CARE-069|Audio recorder: check the storage tag; use the condition card maintained at Design Lab.
        CARE-070|Lighting stand: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-071|Tripod kit: record visible wear; use the condition card maintained at Union Hall.
        CARE-072|Cable case: check the storage tag; use the condition card maintained at Design Lab.
        CARE-073|Scoreboard kit: check cable ends; use the condition card maintained at Cedar Studio.
        CARE-074|Projector cart: record visible wear; use the condition card maintained at Union Hall.
        """;
    private static final Map<String, String> BY_CODE = load();

    private CareGuide() {
    }

    public static Optional<String> readCareCard(String code) {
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
