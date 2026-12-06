package handoff;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Care instructions for transferring equipment at a desk. */
public final class SafetyGuide {
    private static final String DIRECTORY = """
        SAFE-001|Tripod kit: inspect fasteners at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-002|Projector cart: inspect fasteners at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-003|Meter set: inspect fasteners at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-004|Folding stand: inspect fasteners at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-005|Audio recorder: inspect fasteners at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-006|Cable case: inspect fasteners at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-007|Drawing board: inspect fasteners at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-008|Portable timer: inspect fasteners at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-009|Training mat: inspect fasteners at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-010|Lighting stand: inspect fasteners at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-011|Scoreboard kit: inspect fasteners at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-012|Presentation remote: inspect fasteners at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-013|Measuring wheel: inspect fasteners at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-014|Tool roll: inspect fasteners at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-015|Tripod kit: check cable ends at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-016|Projector cart: check cable ends at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-017|Meter set: check cable ends at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-018|Folding stand: check cable ends at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-019|Audio recorder: check cable ends at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-020|Cable case: check cable ends at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-021|Drawing board: check cable ends at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-022|Portable timer: check cable ends at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-023|Training mat: check cable ends at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-024|Lighting stand: check cable ends at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-025|Scoreboard kit: check cable ends at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-026|Presentation remote: check cable ends at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-027|Measuring wheel: check cable ends at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-028|Tool roll: check cable ends at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-029|Tripod kit: count removable parts at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-030|Projector cart: count removable parts at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-031|Meter set: count removable parts at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-032|Folding stand: count removable parts at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-033|Audio recorder: count removable parts at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-034|Cable case: count removable parts at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-035|Drawing board: count removable parts at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-036|Portable timer: count removable parts at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-037|Training mat: count removable parts at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-038|Lighting stand: count removable parts at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-039|Scoreboard kit: count removable parts at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-040|Presentation remote: count removable parts at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-041|Measuring wheel: count removable parts at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-042|Tool roll: count removable parts at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-043|Tripod kit: confirm the carry case at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-044|Projector cart: confirm the carry case at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-045|Meter set: confirm the carry case at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-046|Folding stand: confirm the carry case at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-047|Audio recorder: confirm the carry case at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-048|Cable case: confirm the carry case at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-049|Drawing board: confirm the carry case at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-050|Portable timer: confirm the carry case at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-051|Training mat: confirm the carry case at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-052|Lighting stand: confirm the carry case at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-053|Scoreboard kit: confirm the carry case at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-054|Presentation remote: confirm the carry case at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-055|Measuring wheel: confirm the carry case at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-056|Tool roll: confirm the carry case at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-057|Tripod kit: check the storage tag at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-058|Projector cart: check the storage tag at the blue counter and ask the desk attendant to confirm before pickup.
        SAFE-059|Meter set: check the storage tag at the sign-in table and ask the desk attendant to confirm before pickup.
        SAFE-060|Folding stand: check the storage tag at the setup bench and ask the desk attendant to confirm before pickup.
        SAFE-061|Audio recorder: check the storage tag at the blue counter and ask the desk attendant to confirm before pickup.
        """;
    private static final Map<String, String> BY_CODE = load();

    private SafetyGuide() {
    }

    public static Optional<String> findHandlingNote(String code) {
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
