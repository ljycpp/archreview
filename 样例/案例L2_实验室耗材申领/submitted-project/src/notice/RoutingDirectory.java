package notice;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Signed notice handoff routes between rooms. */
public final class RoutingDirectory {
    private static final String DIRECTORY = """
        RTE-001|North Bench via the cart bay; keep the handoff copy for the opening round.
        RTE-002|Teaching Lab via the supply cabinet; keep the handoff copy for the second round.
        RTE-003|Calibration Desk via the sign-off shelf; keep the handoff copy for the end-of-day round.
        RTE-004|Shared Stores via the cart bay; keep the handoff copy for the opening round.
        RTE-005|Weighing Room via the supply cabinet; keep the handoff copy for the second round.
        RTE-006|Media Prep via the balance station; keep the handoff copy for the end-of-day round.
        RTE-007|West Workshop via the cart bay; keep the handoff copy for the opening round.
        RTE-008|Glass Annex via the packing trolley; keep the handoff copy for the second round.
        RTE-009|Sample Room via the balance station; keep the handoff copy for the end-of-day round.
        RTE-010|North Bench via the dispatch hatch; keep the handoff copy for the opening round.
        RTE-011|Teaching Lab via the packing trolley; keep the handoff copy for the second round.
        RTE-012|Calibration Desk via the balance station; keep the handoff copy for the end-of-day round.
        RTE-013|Shared Stores via the dispatch hatch; keep the handoff copy for the opening round.
        RTE-014|Weighing Room via the packing trolley; keep the handoff copy for the second round.
        RTE-015|Media Prep via the receiving desk; keep the handoff copy for the end-of-day round.
        RTE-016|West Workshop via the dispatch hatch; keep the handoff copy for the opening round.
        RTE-017|Glass Annex via the count table; keep the handoff copy for the second round.
        RTE-018|Sample Room via the receiving desk; keep the handoff copy for the end-of-day round.
        RTE-019|North Bench via the sign-off shelf; keep the handoff copy for the opening round.
        RTE-020|Teaching Lab via the count table; keep the handoff copy for the second round.
        RTE-021|Calibration Desk via the receiving desk; keep the handoff copy for the end-of-day round.
        RTE-022|Shared Stores via the sign-off shelf; keep the handoff copy for the opening round.
        RTE-023|Weighing Room via the count table; keep the handoff copy for the second round.
        RTE-024|Media Prep via the supply cabinet; keep the handoff copy for the end-of-day round.
        RTE-025|West Workshop via the sign-off shelf; keep the handoff copy for the opening round.
        RTE-026|Glass Annex via the cart bay; keep the handoff copy for the afternoon round.
        RTE-027|Sample Room via the supply cabinet; keep the handoff copy for the end-of-day round.
        RTE-028|North Bench via the balance station; keep the handoff copy for the opening round.
        RTE-029|Teaching Lab via the cart bay; keep the handoff copy for the afternoon round.
        RTE-030|Calibration Desk via the supply cabinet; keep the handoff copy for the end-of-day round.
        RTE-031|Shared Stores via the balance station; keep the handoff copy for the opening round.
        RTE-032|Weighing Room via the cart bay; keep the handoff copy for the afternoon round.
        RTE-033|Media Prep via the packing trolley; keep the handoff copy for the end-of-day round.
        RTE-034|West Workshop via the balance station; keep the handoff copy for the opening round.
        RTE-035|Glass Annex via the dispatch hatch; keep the handoff copy for the afternoon round.
        RTE-036|Sample Room via the packing trolley; keep the handoff copy for the end-of-day round.
        RTE-037|North Bench via the receiving desk; keep the handoff copy for the opening round.
        RTE-038|Teaching Lab via the dispatch hatch; keep the handoff copy for the afternoon round.
        RTE-039|Calibration Desk via the packing trolley; keep the handoff copy for the end-of-day round.
        RTE-040|Shared Stores via the receiving desk; keep the handoff copy for the opening round.
        RTE-041|Weighing Room via the dispatch hatch; keep the handoff copy for the afternoon round.
        RTE-042|Media Prep via the count table; keep the handoff copy for the end-of-day round.
        RTE-043|West Workshop via the receiving desk; keep the handoff copy for the opening round.
        RTE-044|Glass Annex via the sign-off shelf; keep the handoff copy for the afternoon round.
        RTE-045|Sample Room via the count table; keep the handoff copy for the end-of-day round.
        RTE-046|North Bench via the supply cabinet; keep the handoff copy for the opening round.
        RTE-047|Teaching Lab via the sign-off shelf; keep the handoff copy for the afternoon round.
        RTE-048|Calibration Desk via the count table; keep the handoff copy for the end-of-day round.
        RTE-049|Shared Stores via the supply cabinet; keep the handoff copy for the opening round.
        RTE-050|Weighing Room via the sign-off shelf; keep the handoff copy for the afternoon round.
        RTE-051|Media Prep via the cart bay; keep the handoff copy for the weekend round.
        RTE-052|West Workshop via the supply cabinet; keep the handoff copy for the opening round.
        RTE-053|Glass Annex via the balance station; keep the handoff copy for the afternoon round.
        RTE-054|Sample Room via the cart bay; keep the handoff copy for the weekend round.
        RTE-055|North Bench via the packing trolley; keep the handoff copy for the opening round.
        RTE-056|Teaching Lab via the balance station; keep the handoff copy for the afternoon round.
        RTE-057|Calibration Desk via the cart bay; keep the handoff copy for the weekend round.
        RTE-058|Shared Stores via the packing trolley; keep the handoff copy for the opening round.
        RTE-059|Weighing Room via the balance station; keep the handoff copy for the afternoon round.
        RTE-060|Media Prep via the dispatch hatch; keep the handoff copy for the weekend round.
        RTE-061|West Workshop via the packing trolley; keep the handoff copy for the opening round.
        RTE-062|Glass Annex via the receiving desk; keep the handoff copy for the afternoon round.
        RTE-063|Sample Room via the dispatch hatch; keep the handoff copy for the weekend round.
        RTE-064|North Bench via the count table; keep the handoff copy for the opening round.
        RTE-065|Teaching Lab via the receiving desk; keep the handoff copy for the afternoon round.
        RTE-066|Calibration Desk via the dispatch hatch; keep the handoff copy for the weekend round.
        RTE-067|Shared Stores via the count table; keep the handoff copy for the opening round.
        RTE-068|Weighing Room via the receiving desk; keep the handoff copy for the afternoon round.
        RTE-069|Media Prep via the sign-off shelf; keep the handoff copy for the weekend round.
        RTE-070|West Workshop via the count table; keep the handoff copy for the opening round.
        RTE-071|Glass Annex via the supply cabinet; keep the handoff copy for the afternoon round.
        RTE-072|Sample Room via the sign-off shelf; keep the handoff copy for the weekend round.
        RTE-073|North Bench via the cart bay; keep the handoff copy for the second round.
        RTE-074|Teaching Lab via the supply cabinet; keep the handoff copy for the afternoon round.
        RTE-075|Calibration Desk via the sign-off shelf; keep the handoff copy for the weekend round.
        RTE-076|Shared Stores via the cart bay; keep the handoff copy for the second round.
        RTE-077|Weighing Room via the supply cabinet; keep the handoff copy for the afternoon round.
        RTE-078|Media Prep via the balance station; keep the handoff copy for the weekend round.
        """;
    private static final Map<String, String> BY_CODE = load();

    private RoutingDirectory() {
    }

    public static Optional<String> lookupHandoffRoute(String code) {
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
