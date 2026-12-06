package notice;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Printed notices for stock desk handover. */
public final class NoticeTemplate {
    private static final String DIRECTORY = """
        MSG-001|North Bench: bring the request identifier for Filter discs to the cart bay; wait until called.
        MSG-002|Glass Annex: bring the request identifier for Transfer bags to the sign-off shelf; wait until called.
        MSG-003|Media Prep: bring the request identifier for Weigh boats to the supply cabinet; wait until called.
        MSG-004|Shared Stores: bring the request identifier for Filter discs to the cart bay; wait until called.
        MSG-005|Teaching Lab: bring the request identifier for Transfer bags to the sign-off shelf; wait until called.
        MSG-006|Sample Room: bring the request identifier for Weigh boats to the supply cabinet; wait until called.
        MSG-007|West Workshop: bring the request identifier for Filter discs to the cart bay; wait until called.
        MSG-008|Weighing Room: bring the request identifier for Transfer bags to the sign-off shelf; wait until called.
        MSG-009|Calibration Desk: bring the request identifier for Weigh boats to the supply cabinet; wait until called.
        MSG-010|North Bench: bring the request identifier for Label rolls to the cart bay; wait until called.
        MSG-011|Glass Annex: bring the request identifier for Storage jars to the sign-off shelf; wait until called.
        MSG-012|Media Prep: bring the request identifier for Sample trays to the supply cabinet; wait until called.
        MSG-013|Shared Stores: bring the request identifier for Label rolls to the cart bay; wait until called.
        MSG-014|Teaching Lab: bring the request identifier for Storage jars to the sign-off shelf; wait until called.
        MSG-015|Sample Room: bring the request identifier for Sample trays to the supply cabinet; wait until called.
        MSG-016|West Workshop: bring the request identifier for Label rolls to the cart bay; wait until called.
        MSG-017|Weighing Room: bring the request identifier for Storage jars to the sign-off shelf; wait until called.
        MSG-018|Calibration Desk: bring the request identifier for Sample trays to the supply cabinet; wait until called.
        MSG-019|North Bench: bring the request identifier for Foam inserts to the cart bay; wait until called.
        MSG-020|Glass Annex: bring the request identifier for Slide sleeves to the sign-off shelf; wait until called.
        MSG-021|Media Prep: bring the request identifier for Wipe packs to the supply cabinet; wait until called.
        MSG-022|Shared Stores: bring the request identifier for Foam inserts to the cart bay; wait until called.
        MSG-023|Teaching Lab: bring the request identifier for Slide sleeves to the sign-off shelf; wait until called.
        MSG-024|Sample Room: bring the request identifier for Wipe packs to the supply cabinet; wait until called.
        MSG-025|West Workshop: bring the request identifier for Foam inserts to the cart bay; wait until called.
        MSG-026|Weighing Room: bring the request identifier for Slide sleeves to the sign-off shelf; wait until called.
        MSG-027|Calibration Desk: bring the request identifier for Wipe packs to the supply cabinet; wait until called.
        MSG-028|North Bench: bring the request identifier for Cotton swabs to the cart bay; wait until called.
        MSG-029|Glass Annex: bring the request identifier for Marker sets to the sign-off shelf; wait until called.
        MSG-030|Media Prep: bring the request identifier for Lens paper to the supply cabinet; wait until called.
        MSG-031|Shared Stores: bring the request identifier for Cotton swabs to the cart bay; wait until called.
        MSG-032|Teaching Lab: bring the request identifier for Marker sets to the sign-off shelf; wait until called.
        MSG-033|Sample Room: bring the request identifier for Lens paper to the supply cabinet; wait until called.
        MSG-034|West Workshop: bring the request identifier for Cotton swabs to the cart bay; wait until called.
        MSG-035|Weighing Room: bring the request identifier for Marker sets to the sign-off shelf; wait until called.
        MSG-036|Calibration Desk: bring the request identifier for Lens paper to the supply cabinet; wait until called.
        MSG-037|North Bench: bring the request identifier for Weigh boats to the cart bay; wait until called.
        MSG-038|Glass Annex: bring the request identifier for Filter discs to the balance station; wait until called.
        MSG-039|Media Prep: bring the request identifier for Transfer bags to the supply cabinet; wait until called.
        MSG-040|Shared Stores: bring the request identifier for Weigh boats to the cart bay; wait until called.
        MSG-041|Teaching Lab: bring the request identifier for Filter discs to the balance station; wait until called.
        MSG-042|Sample Room: bring the request identifier for Transfer bags to the supply cabinet; wait until called.
        MSG-043|West Workshop: bring the request identifier for Weigh boats to the cart bay; wait until called.
        MSG-044|Weighing Room: bring the request identifier for Filter discs to the balance station; wait until called.
        MSG-045|Calibration Desk: bring the request identifier for Transfer bags to the supply cabinet; wait until called.
        MSG-046|North Bench: bring the request identifier for Sample trays to the cart bay; wait until called.
        MSG-047|Glass Annex: bring the request identifier for Label rolls to the balance station; wait until called.
        MSG-048|Media Prep: bring the request identifier for Storage jars to the supply cabinet; wait until called.
        MSG-049|Shared Stores: bring the request identifier for Sample trays to the cart bay; wait until called.
        MSG-050|Teaching Lab: bring the request identifier for Label rolls to the balance station; wait until called.
        MSG-051|Sample Room: bring the request identifier for Storage jars to the supply cabinet; wait until called.
        MSG-052|West Workshop: bring the request identifier for Sample trays to the cart bay; wait until called.
        MSG-053|Weighing Room: bring the request identifier for Label rolls to the balance station; wait until called.
        MSG-054|Calibration Desk: bring the request identifier for Storage jars to the supply cabinet; wait until called.
        MSG-055|North Bench: bring the request identifier for Wipe packs to the cart bay; wait until called.
        MSG-056|Glass Annex: bring the request identifier for Foam inserts to the balance station; wait until called.
        MSG-057|Media Prep: bring the request identifier for Slide sleeves to the supply cabinet; wait until called.
        MSG-058|Shared Stores: bring the request identifier for Wipe packs to the cart bay; wait until called.
        MSG-059|Teaching Lab: bring the request identifier for Foam inserts to the balance station; wait until called.
        MSG-060|Sample Room: bring the request identifier for Slide sleeves to the supply cabinet; wait until called.
        MSG-061|West Workshop: bring the request identifier for Wipe packs to the cart bay; wait until called.
        MSG-062|Weighing Room: bring the request identifier for Foam inserts to the balance station; wait until called.
        MSG-063|Calibration Desk: bring the request identifier for Slide sleeves to the supply cabinet; wait until called.
        MSG-064|North Bench: bring the request identifier for Lens paper to the cart bay; wait until called.
        MSG-065|Glass Annex: bring the request identifier for Cotton swabs to the balance station; wait until called.
        MSG-066|Media Prep: bring the request identifier for Marker sets to the supply cabinet; wait until called.
        """;
    private static final Map<String, String> BY_CODE = load();

    private NoticeTemplate() {
    }

    public static Optional<String> lookupTemplate(String code) {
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
