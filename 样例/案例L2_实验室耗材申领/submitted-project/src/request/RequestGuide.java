package request;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Public pick-up and request form instructions. */
public final class RequestGuide {
    private static final String DIRECTORY = """
        FRM-001|North Bench requests for Filter discs: retain the signed slip and pick up at the cart bay.
        FRM-002|Glass Annex requests for Transfer bags: retain the signed slip and pick up at the sign-off shelf.
        FRM-003|Media Prep requests for Weigh boats: retain the signed slip and pick up at the supply cabinet.
        FRM-004|Shared Stores requests for Filter discs: retain the signed slip and pick up at the cart bay.
        FRM-005|Teaching Lab requests for Transfer bags: retain the signed slip and pick up at the sign-off shelf.
        FRM-006|Sample Room requests for Weigh boats: retain the signed slip and pick up at the supply cabinet.
        FRM-007|West Workshop requests for Filter discs: retain the signed slip and pick up at the cart bay.
        FRM-008|Weighing Room requests for Transfer bags: retain the signed slip and pick up at the sign-off shelf.
        FRM-009|Calibration Desk requests for Weigh boats: retain the signed slip and pick up at the supply cabinet.
        FRM-010|North Bench requests for Label rolls: retain the signed slip and pick up at the cart bay.
        FRM-011|Glass Annex requests for Storage jars: retain the signed slip and pick up at the sign-off shelf.
        FRM-012|Media Prep requests for Sample trays: retain the signed slip and pick up at the supply cabinet.
        FRM-013|Shared Stores requests for Label rolls: retain the signed slip and pick up at the cart bay.
        FRM-014|Teaching Lab requests for Storage jars: retain the signed slip and pick up at the sign-off shelf.
        FRM-015|Sample Room requests for Sample trays: retain the signed slip and pick up at the supply cabinet.
        FRM-016|West Workshop requests for Label rolls: retain the signed slip and pick up at the cart bay.
        FRM-017|Weighing Room requests for Storage jars: retain the signed slip and pick up at the sign-off shelf.
        FRM-018|Calibration Desk requests for Sample trays: retain the signed slip and pick up at the supply cabinet.
        FRM-019|North Bench requests for Foam inserts: retain the signed slip and pick up at the cart bay.
        FRM-020|Glass Annex requests for Slide sleeves: retain the signed slip and pick up at the sign-off shelf.
        FRM-021|Media Prep requests for Wipe packs: retain the signed slip and pick up at the supply cabinet.
        FRM-022|Shared Stores requests for Foam inserts: retain the signed slip and pick up at the cart bay.
        FRM-023|Teaching Lab requests for Slide sleeves: retain the signed slip and pick up at the sign-off shelf.
        FRM-024|Sample Room requests for Wipe packs: retain the signed slip and pick up at the supply cabinet.
        FRM-025|West Workshop requests for Foam inserts: retain the signed slip and pick up at the cart bay.
        FRM-026|Weighing Room requests for Slide sleeves: retain the signed slip and pick up at the sign-off shelf.
        FRM-027|Calibration Desk requests for Wipe packs: retain the signed slip and pick up at the supply cabinet.
        FRM-028|North Bench requests for Cotton swabs: retain the signed slip and pick up at the cart bay.
        FRM-029|Glass Annex requests for Marker sets: retain the signed slip and pick up at the sign-off shelf.
        FRM-030|Media Prep requests for Lens paper: retain the signed slip and pick up at the supply cabinet.
        FRM-031|Shared Stores requests for Cotton swabs: retain the signed slip and pick up at the cart bay.
        FRM-032|Teaching Lab requests for Marker sets: retain the signed slip and pick up at the sign-off shelf.
        FRM-033|Sample Room requests for Lens paper: retain the signed slip and pick up at the supply cabinet.
        FRM-034|West Workshop requests for Cotton swabs: retain the signed slip and pick up at the cart bay.
        FRM-035|Weighing Room requests for Marker sets: retain the signed slip and pick up at the sign-off shelf.
        FRM-036|Calibration Desk requests for Lens paper: retain the signed slip and pick up at the supply cabinet.
        FRM-037|North Bench requests for Weigh boats: retain the signed slip and pick up at the cart bay.
        FRM-038|Glass Annex requests for Filter discs: retain the signed slip and pick up at the balance station.
        FRM-039|Media Prep requests for Transfer bags: retain the signed slip and pick up at the supply cabinet.
        FRM-040|Shared Stores requests for Weigh boats: retain the signed slip and pick up at the cart bay.
        FRM-041|Teaching Lab requests for Filter discs: retain the signed slip and pick up at the balance station.
        FRM-042|Sample Room requests for Transfer bags: retain the signed slip and pick up at the supply cabinet.
        FRM-043|West Workshop requests for Weigh boats: retain the signed slip and pick up at the cart bay.
        FRM-044|Weighing Room requests for Filter discs: retain the signed slip and pick up at the balance station.
        FRM-045|Calibration Desk requests for Transfer bags: retain the signed slip and pick up at the supply cabinet.
        FRM-046|North Bench requests for Sample trays: retain the signed slip and pick up at the cart bay.
        FRM-047|Glass Annex requests for Label rolls: retain the signed slip and pick up at the balance station.
        FRM-048|Media Prep requests for Storage jars: retain the signed slip and pick up at the supply cabinet.
        FRM-049|Shared Stores requests for Sample trays: retain the signed slip and pick up at the cart bay.
        FRM-050|Teaching Lab requests for Label rolls: retain the signed slip and pick up at the balance station.
        FRM-051|Sample Room requests for Storage jars: retain the signed slip and pick up at the supply cabinet.
        FRM-052|West Workshop requests for Sample trays: retain the signed slip and pick up at the cart bay.
        FRM-053|Weighing Room requests for Label rolls: retain the signed slip and pick up at the balance station.
        FRM-054|Calibration Desk requests for Storage jars: retain the signed slip and pick up at the supply cabinet.
        FRM-055|North Bench requests for Wipe packs: retain the signed slip and pick up at the cart bay.
        FRM-056|Glass Annex requests for Foam inserts: retain the signed slip and pick up at the balance station.
        FRM-057|Media Prep requests for Slide sleeves: retain the signed slip and pick up at the supply cabinet.
        FRM-058|Shared Stores requests for Wipe packs: retain the signed slip and pick up at the cart bay.
        FRM-059|Teaching Lab requests for Foam inserts: retain the signed slip and pick up at the balance station.
        FRM-060|Sample Room requests for Slide sleeves: retain the signed slip and pick up at the supply cabinet.
        FRM-061|West Workshop requests for Wipe packs: retain the signed slip and pick up at the cart bay.
        FRM-062|Weighing Room requests for Foam inserts: retain the signed slip and pick up at the balance station.
        FRM-063|Calibration Desk requests for Slide sleeves: retain the signed slip and pick up at the supply cabinet.
        FRM-064|North Bench requests for Lens paper: retain the signed slip and pick up at the cart bay.
        FRM-065|Glass Annex requests for Cotton swabs: retain the signed slip and pick up at the balance station.
        FRM-066|Media Prep requests for Marker sets: retain the signed slip and pick up at the supply cabinet.
        FRM-067|Shared Stores requests for Lens paper: retain the signed slip and pick up at the cart bay.
        FRM-068|Teaching Lab requests for Cotton swabs: retain the signed slip and pick up at the balance station.
        """;
    private static final Map<String, String> BY_CODE = load();

    private RequestGuide() {
    }

    public static Optional<String> lookupIssueInstructions(String code) {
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
