package handoff;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Packing checks for equipment given to borrowers. */
public final class KitInventory {
    private static final String DIRECTORY = """
        KIT-001|Tripod kit from Cedar Studio: confirm the main unit, marked case and accessories listed in the desk copy.
        KIT-002|Lighting stand from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-003|Audio recorder from Design Lab: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-004|Tool roll from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-005|Training mat from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-006|Folding stand from Design Lab: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-007|Measuring wheel from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-008|Portable timer from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-009|Meter set from Design Lab: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-010|Presentation remote from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-011|Drawing board from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-012|Projector cart from Design Lab: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-013|Scoreboard kit from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-014|Cable case from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-015|Tripod kit from Design Lab: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-016|Lighting stand from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-017|Audio recorder from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-018|Tool roll from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-019|Training mat from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-020|Folding stand from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-021|Measuring wheel from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-022|Portable timer from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-023|Meter set from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-024|Presentation remote from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-025|Drawing board from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-026|Projector cart from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-027|Scoreboard kit from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-028|Cable case from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-029|Tripod kit from Union Hall: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-030|Lighting stand from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-031|Audio recorder from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-032|Tool roll from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-033|Training mat from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-034|Folding stand from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-035|Measuring wheel from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-036|Portable timer from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-037|Meter set from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-038|Presentation remote from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-039|Drawing board from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-040|Projector cart from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-041|Scoreboard kit from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-042|Cable case from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-043|Tripod kit from Hillside Center: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-044|Lighting stand from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-045|Audio recorder from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-046|Tool roll from Orchard Annex: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-047|Training mat from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-048|Folding stand from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-049|Measuring wheel from Orchard Annex: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-050|Portable timer from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-051|Meter set from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-052|Presentation remote from Orchard Annex: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-053|Drawing board from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-054|Projector cart from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-055|Scoreboard kit from Orchard Annex: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-056|Cable case from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        KIT-057|Tripod kit from Field House: confirm the main unit, marked case and accessories listed in the checkout envelope.
        KIT-058|Lighting stand from Orchard Annex: confirm the main unit, marked case and accessories listed in the handover packet.
        KIT-059|Audio recorder from North Gym: confirm the main unit, marked case and accessories listed in the event folder.
        """;
    private static final Map<String, String> BY_CODE = load();

    private KitInventory() {
    }

    public static Optional<String> findPackingList(String code) {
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
